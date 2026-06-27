from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from scripts.lib.io_csv import read_csv_semicolon
from scripts.lib.normalisation import cle_simple, joindre_liste, split_liste, texte


ROOT = Path(__file__).resolve().parents[2]
DIRECTIVES = ROOT / "data" / "directives"

FICHIER_MAPPING = DIRECTIVES / "mapping_options.csv"
FICHIER_OPTIONS_PAR_CLASSE = DIRECTIVES / "options_par_classe.csv"


def charger_options_canoniques() -> set[str]:
    """
    Options déclarées dans options_par_classe.csv.

    Ce sont les options réellement contraignantes pour la répartition.
    """
    if not FICHIER_OPTIONS_PAR_CLASSE.exists():
        return set()

    df = read_csv_semicolon(FICHIER_OPTIONS_PAR_CLASSE)

    if "Option" not in df.columns:
        return set()

    return {
        texte(value)
        for value in df["Option"].tolist()
        if texte(value)
    }


def charger_mapping_options() -> dict[str, list[str]]:
    """
    Lit mapping_options.csv.

    Format attendu :
    Libellé source;Option canonique;Actif;Commentaire

    L'option canonique peut être composite :
    BILANGUE ESPAGNOL + LLC ESPAGNOL
    → LV1 ESPAGNOL|LLC ESPAGNOL
    """
    mapping: dict[str, list[str]] = {}

    if not FICHIER_MAPPING.exists():
        return mapping

    df = read_csv_semicolon(FICHIER_MAPPING)

    for col in ["Libellé source", "Option canonique", "Actif"]:
        if col not in df.columns:
            df[col] = ""

    for _, row in df.iterrows():
        source = texte(row.get("Libellé source", ""))
        canonique = texte(row.get("Option canonique", ""))
        actif = cle_simple(row.get("Actif", "oui"))

        if not source or not canonique:
            continue

        if actif in {"NON", "N", "NO", "FALSE", "FAUX", "0"}:
            continue

        options = [
            texte(option)
            for option in split_liste(canonique)
            if texte(option)
        ]

        if options:
            mapping[cle_simple(source)] = options

    return mapping


def fragments_options(raw: object) -> list[str]:
    """
    Découpe une cellule d'options en fragments.

    On découpe sur |, ;, virgule, slash et +.
    """
    s = texte(raw)
    if not s:
        return []

    morceaux = re.split(r"[|,;/+\n\r]+", s)

    return [
        texte(morceau)
        for morceau in morceaux
        if texte(morceau)
    ]


def contient_motif_option(key: str, langue: str, niveau: str) -> bool:
    """
    Détection stricte de formes adjacentes :
    - LV2 ESPAGNOL
    - ESPAGNOL LV2

    Cela évite :
    ESPAGNOL LV1 + ANGLAIS LV2
    qui ne doit pas produire LV2 ESPAGNOL.
    """
    return bool(
        re.search(rf"(^|[^A-Z0-9]){niveau}([^A-Z0-9])*{langue}([^A-Z0-9]|$)", key)
        or re.search(rf"(^|[^A-Z0-9]){langue}([^A-Z0-9])*{niveau}([^A-Z0-9]|$)", key)
    )


def contient_bilangue(key: str, langue: str) -> bool:
    return bool(
        re.search(rf"(^|[^A-Z0-9])BILANGUE([^A-Z0-9])*{langue}([^A-Z0-9]|$)", key)
        or re.search(rf"(^|[^A-Z0-9]){langue}([^A-Z0-9])*BILANGUE([^A-Z0-9]|$)", key)
    )


def ajouter_si_connue(resultat: set[str], option: str, options_canoniques: set[str]) -> None:
    option = texte(option)

    if not option:
        return

    if not options_canoniques or option in options_canoniques:
        resultat.add(option)


def normaliser_fragment(
    fragment: object,
    mapping: dict[str, list[str]],
    options_canoniques: set[str],
) -> tuple[set[str], list[str]]:
    """
    Normalise un fragment court.

    Retourne :
    - options reconnues ;
    - fragments non reconnus.
    """
    fragment_txt = texte(fragment)
    key = cle_simple(fragment_txt)

    if not key:
        return set(), []

    resultat: set[str] = set()
    options_par_cle = {
        cle_simple(option): option
        for option in options_canoniques
    }

    if key in mapping:
        for option in mapping[key]:
            ajouter_si_connue(resultat, option, options_canoniques)
        return resultat, []

    if key in options_par_cle:
        ajouter_si_connue(resultat, options_par_cle[key], options_canoniques)
        return resultat, []

    # Règles strictes de secours.
    if "FOOTBALL" in key or key == "FOOT" or "SECTIONSPORTIVEFOOT" in key:
        ajouter_si_connue(resultat, "FOOTBALL", options_canoniques)

    if (
        contient_motif_option(key, "ESPAGNOL", "LV1")
        or contient_motif_option(key, "ESP", "LV1")
        or contient_bilangue(key, "ESPAGNOL")
        or contient_bilangue(key, "ESP")
    ):
        ajouter_si_connue(resultat, "LV1 ESPAGNOL", options_canoniques)

    if (
        contient_motif_option(key, "ALLEMAND", "LV1")
        or contient_motif_option(key, "ALLD", "LV1")
        or contient_bilangue(key, "ALLEMAND")
        or contient_bilangue(key, "ALLD")
    ):
        ajouter_si_connue(resultat, "LV1 ALLEMAND", options_canoniques)

    if contient_motif_option(key, "ESPAGNOL", "LV2") or contient_motif_option(key, "ESP", "LV2"):
        ajouter_si_connue(resultat, "LV2 ESPAGNOL", options_canoniques)

    if contient_motif_option(key, "ALLEMAND", "LV2") or contient_motif_option(key, "ALLD", "LV2"):
        ajouter_si_connue(resultat, "LV2 ALLEMAND", options_canoniques)

    if "LV2NS" in key or "LV2NONSUIVIE" in key or key in {"NONSUIVIE", "NS"}:
        ajouter_si_connue(resultat, "LV2 NS", options_canoniques)

    if ("LLC" in key or "LCR" in key) and ("ANGLAIS" in key or "ANG" in key or "AGL" in key):
        ajouter_si_connue(resultat, "LLC ANGLAIS", options_canoniques)

    if ("LLC" in key or "LCR" in key) and ("ESPAGNOL" in key or "ESP" in key):
        ajouter_si_connue(resultat, "LLC ESPAGNOL", options_canoniques)

    if ("LLC" in key or "LCR" in key) and ("CREOLE" in key or "CREOL" in key):
        ajouter_si_connue(resultat, "LLC CREOLE", options_canoniques)

    if "LCA" in key or "LATIN" in key:
        ajouter_si_connue(resultat, "LCA LATIN", options_canoniques)

    if resultat:
        return resultat, []

    return set(), [fragment_txt]


def normaliser_options_texte(
    raw: object,
    mapping: dict[str, list[str]] | None = None,
    options_canoniques: set[str] | None = None,
) -> tuple[list[str], list[str]]:
    """
    Normalise une cellule complète d'options.

    On teste d'abord la cellule entière pour les mappings composites,
    puis on découpe en fragments.
    """
    raw_txt = texte(raw)

    if not raw_txt:
        return [], []

    mapping = mapping if mapping is not None else charger_mapping_options()
    options_canoniques = options_canoniques if options_canoniques is not None else charger_options_canoniques()

    key_raw = cle_simple(raw_txt)
    resultat: set[str] = set()
    inconnus: list[str] = []

    if key_raw in mapping:
        for option in mapping[key_raw]:
            ajouter_si_connue(resultat, option, options_canoniques)
        return sorted(resultat), []

    for fragment in fragments_options(raw_txt):
        options_fragment, inconnus_fragment = normaliser_fragment(
            fragment,
            mapping=mapping,
            options_canoniques=options_canoniques,
        )
        resultat.update(options_fragment)
        inconnus.extend(inconnus_fragment)

    return sorted(resultat), inconnus


def joindre_options(options: list[str] | set[str] | tuple[str, ...]) -> str:
    return joindre_liste(sorted({texte(option) for option in options if texte(option)}))
