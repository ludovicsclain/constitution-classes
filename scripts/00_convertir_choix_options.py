from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib.io_csv import ensure_dir, read_csv_semicolon, write_csv_semicolon
from scripts.lib.normalisation import (
    cle_eleve,
    cle_simple,
    extraire_nom_prenom_depuis_nom_complet,
    joindre_liste,
    split_liste,
    texte,
)


DATA_IMPORTS = ROOT / "data" / "imports"
DIRECTIVES = ROOT / "data" / "directives"
BUILD = ROOT / "build"
LOGS = ROOT / "logs"

FICHIER_SOURCE = DATA_IMPORTS / "choix_options_source.csv"
FICHIER_MAPPING = DIRECTIVES / "mapping_options.csv"
FICHIER_SORTIE = DIRECTIVES / "choix_options_cible.csv"


COLONNES_SORTIE = [
    "Niveau cible",
    "Nom",
    "Prénom",
    "Options cible",
    "Classe imposée",
    "Classes interdites",
    "Commentaire",
]

COLONNES_STANDARD_SOURCE = {
    "NOM",
    "PRENOM",
    "PRENOM",
    "CLASSE",
    "ELEVE",
    "ELEVES",
    "NOMPRENOM",
    "NOMCOMPLET",
    "NIVEAUCIBLE",
    "CLASSEIMPOSEE",
    "CLASSEDEMANDEE",
    "CLASSESINTERDITES",
    "COMMENTAIRE",
    "OBSERVATION",
    "OBSERVATIONS",
    "OPTIONS",
    "OPTION",
    "OPTIONSCIBLE",
    "CHOIX",
}


def valeur_selectionnee(value: object) -> bool:
    """
    Interprète une cellule de choix.

    Sont considérés comme sélectionnés :
    - x, X
    - oui
    - 1
    - tout texte non vide, sauf non, 0, faux.
    """
    s = texte(value)
    if not s:
        return False

    k = cle_simple(s)
    if k in {"NON", "N", "NO", "FALSE", "FAUX", "0", "-"}:
        return False

    return True


def trouver_colonne(df: pd.DataFrame, candidats: list[str]) -> str | None:
    index = {cle_simple(col): col for col in df.columns}
    for candidat in candidats:
        key = cle_simple(candidat)
        if key in index:
            return index[key]
    return None


def charger_mapping() -> dict[str, str]:
    if not FICHIER_MAPPING.exists():
        raise SystemExit(f"Fichier de mapping introuvable : {FICHIER_MAPPING}")

    df = read_csv_semicolon(FICHIER_MAPPING)

    for col in ["Libellé source", "Option canonique", "Actif"]:
        if col not in df.columns:
            df[col] = ""

    mapping: dict[str, str] = {}

    for _, row in df.iterrows():
        source = texte(row.get("Libellé source", ""))
        option = texte(row.get("Option canonique", ""))
        actif = cle_simple(row.get("Actif", "oui"))

        if not source or not option:
            continue

        if actif in {"NON", "N", "NO", "FALSE", "FAUX", "0"}:
            continue

        mapping[cle_simple(source)] = option

    return mapping


def extraire_nom_prenom(row: pd.Series, df: pd.DataFrame) -> tuple[str, str]:
    col_nom = trouver_colonne(df, ["Nom"])
    col_prenom = trouver_colonne(df, ["Prénom", "Prenom"])

    if col_nom and col_prenom:
        return texte(row.get(col_nom, "")), texte(row.get(col_prenom, ""))

    col_eleve = trouver_colonne(df, ["Élèves", "Eleves", "Élève", "Eleve", "Nom complet", "Nom Prénom", "Nom Prenom"])
    if col_eleve:
        return extraire_nom_prenom_depuis_nom_complet(row.get(col_eleve, ""))

    return "", ""


def extraire_champ(row: pd.Series, df: pd.DataFrame, candidats: list[str]) -> str:
    col = trouver_colonne(df, candidats)
    if not col:
        return ""
    return texte(row.get(col, ""))


def options_depuis_colonnes(row: pd.Series, mapping: dict[str, str]) -> list[str]:
    options: list[str] = []

    for col, value in row.items():
        key_col = cle_simple(col)
        if key_col not in mapping:
            continue

        if valeur_selectionnee(value):
            options.append(mapping[key_col])

    return options


def options_depuis_cellules_textuelles(row: pd.Series, df: pd.DataFrame, mapping: dict[str, str]) -> tuple[list[str], list[str]]:
    """
    Gère les fichiers où une colonne contient une liste textuelle d'options,
    par exemple :
    Options = "LV2 ESPAGNOL|LLC ANGLAIS"

    Retourne :
    - options reconnues
    - fragments non reconnus
    """
    options: list[str] = []
    non_reconnus: list[str] = []

    for col_name in ["Options", "Option", "Options cible", "Choix"]:
        col = trouver_colonne(df, [col_name])
        if not col:
            continue

        value = texte(row.get(col, ""))
        if not value:
            continue

        fragments = re.split(r"[|;/,]+", value)

        for fragment in fragments:
            fragment = texte(fragment)
            if not fragment:
                continue

            key = cle_simple(fragment)
            if key in mapping:
                options.append(mapping[key])
            else:
                non_reconnus.append(fragment)

    return options, non_reconnus


def colonnes_non_reconnues(df: pd.DataFrame, mapping: dict[str, str]) -> pd.DataFrame:
    lignes: list[dict[str, object]] = []

    for col in df.columns:
        key = cle_simple(col)

        if key in mapping:
            continue

        if key in COLONNES_STANDARD_SOURCE:
            continue

        nb_non_vides = int(df[col].map(lambda v: texte(v) != "").sum())

        if nb_non_vides > 0:
            exemples = [
                texte(v)
                for v in df[col].tolist()
                if texte(v) != ""
            ][:5]

            lignes.append({
                "Colonne source": col,
                "Cellules non vides": nb_non_vides,
                "Exemples": joindre_liste(exemples, sep=" | "),
                "Action recommandée": "Ajouter cette colonne au mapping si elle correspond à une option.",
            })

    return pd.DataFrame(lignes)


def convertir() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, str]:
    if not FICHIER_SOURCE.exists():
        raise SystemExit(f"Fichier source introuvable : {FICHIER_SOURCE}")

    mapping = charger_mapping()
    source = read_csv_semicolon(FICHIER_SOURCE)

    if source.empty:
        sortie = pd.DataFrame(columns=COLONNES_SORTIE)
        colonnes_inconnues = colonnes_non_reconnues(source, mapping)
        lignes_sans_option = pd.DataFrame(columns=["Nom", "Prénom", "Classe", "Commentaire"])
        fragments_non_reconnus = pd.DataFrame(columns=["Nom", "Prénom", "Fragment non reconnu", "Colonne"])
        rapport = produire_rapport(source, sortie, colonnes_inconnues, lignes_sans_option, fragments_non_reconnus)
        return sortie, colonnes_inconnues, lignes_sans_option, fragments_non_reconnus, rapport

    lignes_sortie: list[dict[str, object]] = []
    lignes_sans_option: list[dict[str, object]] = []
    fragments_non_reconnus: list[dict[str, object]] = []

    for _, row in source.iterrows():
        nom, prenom = extraire_nom_prenom(row, source)

        if not nom and not prenom:
            continue

        niveau_cible = extraire_champ(row, source, ["Niveau cible"])
        classe = extraire_champ(row, source, ["Classe"])
        classe_imposee = extraire_champ(row, source, ["Classe imposée", "Classe demandée"])
        classes_interdites = extraire_champ(row, source, ["Classes interdites"])
        commentaire = extraire_champ(row, source, ["Commentaire", "Observation", "Observations"])

        options = []
        options.extend(options_depuis_colonnes(row, mapping))

        options_txt, fragments = options_depuis_cellules_textuelles(row, source, mapping)
        options.extend(options_txt)

        options = list(dict.fromkeys([texte(opt) for opt in options if texte(opt)]))

        for fragment in fragments:
            fragments_non_reconnus.append({
                "Nom": nom,
                "Prénom": prenom,
                "Fragment non reconnu": fragment,
                "Colonne": "Options / Choix",
            })

        if not options:
            lignes_sans_option.append({
                "Nom": nom,
                "Prénom": prenom,
                "Classe": classe,
                "Commentaire": commentaire,
            })

        lignes_sortie.append({
            "Niveau cible": niveau_cible,
            "Nom": nom,
            "Prénom": prenom,
            "Options cible": joindre_liste(options),
            "Classe imposée": classe_imposee,
            "Classes interdites": classes_interdites,
            "Commentaire": commentaire,
        })

    sortie = pd.DataFrame(lignes_sortie, columns=COLONNES_SORTIE)

    # Déduplication : si un élève est présent deux fois, la dernière ligne l'emporte.
    if not sortie.empty:
        sortie["Clé élève"] = sortie.apply(lambda row: cle_eleve(row["Nom"], row["Prénom"]), axis=1)
        sortie = sortie.drop_duplicates(subset=["Clé élève"], keep="last")
        sortie = sortie.drop(columns=["Clé élève"])
        sortie = sortie.sort_values(["Nom", "Prénom"]).reset_index(drop=True)

    colonnes_inconnues = colonnes_non_reconnues(source, mapping)

    lignes_sans_option_df = pd.DataFrame(lignes_sans_option)
    if lignes_sans_option_df.empty:
        lignes_sans_option_df = pd.DataFrame(columns=["Nom", "Prénom", "Classe", "Commentaire"])

    fragments_non_reconnus_df = pd.DataFrame(fragments_non_reconnus)
    if fragments_non_reconnus_df.empty:
        fragments_non_reconnus_df = pd.DataFrame(columns=["Nom", "Prénom", "Fragment non reconnu", "Colonne"])

    rapport = produire_rapport(
        source=source,
        sortie=sortie,
        colonnes_inconnues=colonnes_inconnues,
        lignes_sans_option=lignes_sans_option_df,
        fragments_non_reconnus=fragments_non_reconnus_df,
    )

    return sortie, colonnes_inconnues, lignes_sans_option_df, fragments_non_reconnus_df, rapport


def produire_rapport(
    source: pd.DataFrame,
    sortie: pd.DataFrame,
    colonnes_inconnues: pd.DataFrame,
    lignes_sans_option: pd.DataFrame,
    fragments_non_reconnus: pd.DataFrame,
) -> str:
    lignes: list[str] = []

    lignes.append("# Rapport conversion choix d'options")
    lignes.append("")
    lignes.append(f"Lignes source : {len(source)}")
    lignes.append(f"Lignes converties : {len(sortie)}")
    lignes.append(f"Colonnes non reconnues avec contenu : {len(colonnes_inconnues)}")
    lignes.append(f"Lignes converties sans option : {len(lignes_sans_option)}")
    lignes.append(f"Fragments textuels non reconnus : {len(fragments_non_reconnus)}")
    lignes.append("")

    if not colonnes_inconnues.empty:
        lignes.append("## Colonnes non reconnues")
        lignes.append("")
        for _, row in colonnes_inconnues.iterrows():
            lignes.append(
                f"- {row['Colonne source']} : {row['Cellules non vides']} cellules non vides | exemples : {row['Exemples']}"
            )
        lignes.append("")

    if not fragments_non_reconnus.empty:
        lignes.append("## Fragments textuels non reconnus")
        lignes.append("")
        for _, row in fragments_non_reconnus.head(80).iterrows():
            lignes.append(
                f"- {row['Nom']} {row['Prénom']} : {row['Fragment non reconnu']} dans {row['Colonne']}"
            )
        lignes.append("")

    if not lignes_sans_option.empty:
        lignes.append("## Lignes sans option détectée")
        lignes.append("")
        for _, row in lignes_sans_option.head(80).iterrows():
            lignes.append(
                f"- {row['Nom']} {row['Prénom']} | classe source : {row.get('Classe', '')}"
            )
        lignes.append("")

    lignes.append("## Principe")
    lignes.append("")
    lignes.append(
        "Le script ne devine pas les options inconnues. Toute colonne ou valeur non reconnue doit être ajoutée au fichier "
        "data/directives/mapping_options.csv si elle correspond réellement à une option."
    )
    lignes.append("")

    return "\n".join(lignes)


def main() -> None:
    ensure_dir(BUILD)
    ensure_dir(LOGS)
    ensure_dir(DIRECTIVES)

    sortie, colonnes_inconnues, lignes_sans_option, fragments_non_reconnus, rapport = convertir()

    write_csv_semicolon(sortie, FICHIER_SORTIE)
    write_csv_semicolon(colonnes_inconnues, BUILD / "00_choix_options_colonnes_non_reconnues.csv")
    write_csv_semicolon(lignes_sans_option, BUILD / "00_choix_options_lignes_sans_option.csv")
    write_csv_semicolon(fragments_non_reconnus, BUILD / "00_choix_options_fragments_non_reconnus.csv")
    (LOGS / "00_rapport_conversion_choix_options.md").write_text(rapport, encoding="utf-8")

    print("OK - Conversion des choix d'options terminée.")
    print(f"Lignes converties : {len(sortie)}")
    print(f"Colonnes non reconnues avec contenu : {len(colonnes_inconnues)}")
    print(f"Lignes sans option détectée : {len(lignes_sans_option)}")
    print(f"Fragments textuels non reconnus : {len(fragments_non_reconnus)}")
    print("")
    print("Fichiers générés :")
    print(f"- {FICHIER_SORTIE}")
    print(f"- {BUILD / '00_choix_options_colonnes_non_reconnues.csv'}")
    print(f"- {BUILD / '00_choix_options_lignes_sans_option.csv'}")
    print(f"- {BUILD / '00_choix_options_fragments_non_reconnus.csv'}")
    print(f"- {LOGS / '00_rapport_conversion_choix_options.md'}")


if __name__ == "__main__":
    main()
