from __future__ import annotations

from pathlib import Path

import pandas as pd

from scripts.lib.io_csv import read_csv_semicolon
from scripts.lib.normalisation import cle_simple, texte


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
IMPORTS = DATA / "imports"
PRONOTE_CLASSES = DATA / "pronote" / "classes"
PRONOTE_RESULTATS = DATA / "pronote" / "resultats"

FICHIER_MANIFEST = IMPORTS / "manifest_imports.csv"

COLONNES = [
    "Type",
    "Fichier",
    "Classe source",
    "Période",
    "Actif",
    "Commentaire",
]


def type_normalise(value: object) -> str:
    key = cle_simple(value)

    if key in {"CLASSE", "CLASSES", "LISTE", "LISTES"}:
        return "classe"

    if key in {"RESULTAT", "RESULTATS", "MOYENNES", "NOTES"}:
        return "resultats"

    return key.lower()


def est_actif(value: object) -> bool:
    key = cle_simple(value)

    if not key:
        return True

    return key not in {"NON", "N", "NO", "FALSE", "FAUX", "0"}


def lire_manifest() -> pd.DataFrame:
    colonnes = ["Type", "Fichier", "Classe source", "Période", "Actif", "Commentaire"]
    colonnes_sortie = colonnes + ["Type normalisé"]

    path = ROOT / "data" / "imports" / "manifest_imports.csv"

    if not path.exists():
        return pd.DataFrame(columns=colonnes_sortie)

    if path.stat().st_size == 0:
        return pd.DataFrame(columns=colonnes_sortie)

    try:
        df = read_csv_semicolon(path)
    except Exception:
        return pd.DataFrame(columns=colonnes_sortie)

    if df is None:
        return pd.DataFrame(columns=colonnes_sortie)

    df.columns = [texte(col) for col in df.columns]

    for col in colonnes:
        if col not in df.columns:
            df[col] = ""

    df = df[colonnes].copy()

    if df.empty:
        return pd.DataFrame(columns=colonnes_sortie)

    df["Type normalisé"] = df["Type"].map(type_normalise)

    df = df[df["Fichier"].map(texte) != ""].copy()

    if df.empty:
        return pd.DataFrame(columns=colonnes_sortie)

    df = df[df["Actif"].map(est_actif)].copy()

    if df.empty:
        return pd.DataFrame(columns=colonnes_sortie)

    return df[colonnes_sortie].reset_index(drop=True)


def dossier_par_type(type_import: str) -> Path:
    type_import = type_normalise(type_import)

    if type_import == "classe":
        return PRONOTE_CLASSES

    if type_import == "resultats":
        return PRONOTE_RESULTATS

    return DATA


def resoudre_chemin(fichier: str, type_import: str) -> Path:
    fichier = texte(fichier)
    path = Path(fichier)

    if path.is_absolute():
        return path

    candidats = [
        ROOT / path,
        dossier_par_type(type_import) / path,
    ]

    for candidat in candidats:
        if candidat.exists():
            return candidat

    # On retourne le chemin attendu le plus probable pour produire une erreur explicite.
    return dossier_par_type(type_import) / path


def entrees_manifest(type_import: str) -> list[dict[str, object]]:
    """
    Retourne les entrées actives du manifeste pour un type donné.

    Si le manifeste est absent ou vide pour ce type, retourne [].
    Les scripts peuvent alors utiliser leur ancien comportement.
    """
    type_import = type_normalise(type_import)
    df = lire_manifest()

    if df.empty:
        return []

    df = df[df["Type normalisé"] == type_import].copy()

    if df.empty:
        return []

    entrees: list[dict[str, object]] = []

    for _, row in df.iterrows():
        fichier = texte(row["Fichier"])
        classe_source = texte(row["Classe source"])
        periode = texte(row["Période"])

        path = resoudre_chemin(fichier, type_import)

        if not path.exists():
            raise SystemExit(
                f"Fichier déclaré dans manifest_imports.csv introuvable : {fichier}\n"
                f"Chemin testé : {path}"
            )

        if type_import == "classe" and not classe_source:
            raise SystemExit(
                f"Classe source manquante dans manifest_imports.csv pour : {fichier}"
            )

        if type_import == "resultats":
            if not classe_source:
                raise SystemExit(
                    f"Classe source manquante dans manifest_imports.csv pour : {fichier}"
                )
            if not periode:
                raise SystemExit(
                    f"Période manquante dans manifest_imports.csv pour : {fichier}"
                )

        entrees.append({
            "path": path,
            "fichier": fichier,
            "classe_source": classe_source,
            "periode": periode,
            "commentaire": texte(row["Commentaire"]),
        })

    return entrees
