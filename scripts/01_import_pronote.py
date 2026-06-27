from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib.io_csv import (
    ensure_dir,
    list_csv_files,
    normalize_column_names,
    read_csv_semicolon,
    write_csv_semicolon,
)
from scripts.lib.manifest_imports import entrees_manifest
from scripts.lib.normalisation import (
    cle_eleve,
    extraire_nom_prenom_depuis_nom_complet,
    joindre_liste,
    normaliser_nom_complet,
    texte,
)


DATA_CLASSES = ROOT / "data" / "pronote" / "classes"
BUILD = ROOT / "build"
LOGS = ROOT / "logs"

PROJECT_COL = "Projet d'accompagnement"

STANDARD_COLUMNS = [
    "Élèves",
    "Encouragement/Valorisation",
    "Né(e) le",
    "Sexe",
    "Adresse E-mail",
    "Entrée",
    "Sortie",
    PROJECT_COL,
    "Classe de rattachement",
    "Tuteur",
    "Cnx Ele.",
    "Cnx Resp.",
    "Option 1",
    "Option 2",
    "Option 3",
    "Régime",
]

OUTPUT_COLUMNS = [
    "Clé élève",
    "Nom",
    "Prénom",
    "Nom complet",
    "Ancienne classe",
    "Fichier source",
    *STANDARD_COLUMNS,
    "Options ProNote",
]


def inferer_ancienne_classe(csv_file: Path, ancienne_classe_manifest: str = "") -> str:
    """
    Extrait l'ancienne classe.

    Priorité :
    1. manifest_imports.csv si renseigné ;
    2. ancien comportement par nom de fichier.
    """
    if texte(ancienne_classe_manifest):
        return texte(ancienne_classe_manifest)

    stem = csv_file.stem
    partie = stem.split("_")[0]
    partie = re.sub(r"^\d{4}-\d{2}\s+", "", partie)
    return partie.strip()


def harmoniser_colonne_projet(df: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    """
    Les exports ProNote ont parfois une colonne vide entre Sortie et Classe de rattachement.
    Pandas la lit sous forme 'Unnamed: 7'. Elle contient souvent PPRE, PAP, etc.
    On la renomme en Projet d'accompagnement.

    Si elle n'existe pas, on la crée vide au bon emplacement.
    """
    df = df.copy()
    unnamed_cols = [
        col for col in df.columns
        if str(col).startswith("Unnamed") or str(col).strip() == ""
    ]

    if PROJECT_COL in df.columns:
        return df, "présente"

    if unnamed_cols:
        df = df.rename(columns={unnamed_cols[0]: PROJECT_COL})
        return df, f"renommée depuis {unnamed_cols[0]}"

    if "Sortie" in df.columns:
        idx = list(df.columns).index("Sortie") + 1
        df.insert(idx, PROJECT_COL, "")
    else:
        df[PROJECT_COL] = ""

    return df, "ajoutée vide"


def importer_fichier(csv_file: Path, ancienne_classe_manifest: str = "") -> tuple[pd.DataFrame, dict[str, object]]:
    df_original = read_csv_semicolon(csv_file)
    df_original = normalize_column_names(df_original)

    colonnes_originales = list(df_original.columns)
    nb_colonnes_originales = len(colonnes_originales)

    df, statut_projet = harmoniser_colonne_projet(df_original)

    for col in STANDARD_COLUMNS:
        if col not in df.columns:
            df[col] = ""

    df = df[[col for col in STANDARD_COLUMNS if col in df.columns]].copy()

    # Supprime les lignes totalement vides ou sans élève.
    df["Élèves"] = df["Élèves"].map(normaliser_nom_complet)
    df = df[df["Élèves"].map(texte) != ""].copy()

    ancienne_classe = inferer_ancienne_classe(csv_file, ancienne_classe_manifest)
    df.insert(0, "Fichier source", csv_file.name)
    df.insert(0, "Ancienne classe", ancienne_classe)

    # Extraction robuste NOM / Prénom depuis la cellule ProNote "Élèves".
    # On évite df.apply(... pd.Series(...)), dont le comportement varie selon les versions de pandas.
    paires_nom_prenom = [
        extraire_nom_prenom_depuis_nom_complet(value)
        for value in df["Élèves"].tolist()
    ]

    noms_prenoms = pd.DataFrame(
        paires_nom_prenom,
        columns=["Nom extrait", "Prénom extrait"],
        index=df.index,
    )

    df.insert(0, "Prénom", noms_prenoms["Prénom extrait"].fillna(""))
    df.insert(0, "Nom", noms_prenoms["Nom extrait"].fillna(""))
    df.insert(0, "Nom complet", df["Élèves"])
    df.insert(0, "Clé élève", df.apply(lambda row: cle_eleve(row["Nom"], row["Prénom"]), axis=1))

    df["Options ProNote"] = df.apply(
        lambda row: joindre_liste([row.get("Option 1", ""), row.get("Option 2", ""), row.get("Option 3", "")]),
        axis=1,
    )

    for col in OUTPUT_COLUMNS:
        if col not in df.columns:
            df[col] = ""

    df = df[OUTPUT_COLUMNS].copy()

    colonnes_manquantes_avant_harmonisation = [
        col for col in STANDARD_COLUMNS
        if col not in colonnes_originales and not (col == PROJECT_COL and statut_projet.startswith("renommée"))
    ]

    controle = {
        "Fichier": csv_file.name,
        "Ancienne classe": ancienne_classe,
        "Lignes élèves": len(df),
        "Colonnes originales": nb_colonnes_originales,
        "Statut colonne projet": statut_projet,
        "Colonnes manquantes avant harmonisation": " | ".join(colonnes_manquantes_avant_harmonisation),
    }

    return df, controle


def produire_rapport(compilation: pd.DataFrame, controles: pd.DataFrame, doublons: pd.DataFrame, sortis: pd.DataFrame) -> str:
    lignes: list[str] = []

    lignes.append("# Rapport import ProNote - listes de classes")
    lignes.append("")
    lignes.append(f"Fichiers importés : {len(controles)}")
    lignes.append(f"Lignes élèves compilées : {len(compilation)}")
    lignes.append(f"Élèves distincts selon clé NOM+PRÉNOM : {compilation['Clé élève'].nunique()}")
    lignes.append(f"Doublons détectés selon clé NOM+PRÉNOM : {len(doublons)} lignes concernées")
    lignes.append(f"Élèves avec une date ou information en colonne Sortie : {len(sortis)}")
    lignes.append("")

    lignes.append("## Effectifs par ancienne classe")
    lignes.append("")
    effectifs = compilation.groupby("Ancienne classe", dropna=False).size().reset_index(name="Effectif")
    for _, row in effectifs.iterrows():
        lignes.append(f"- {row['Ancienne classe']} : {row['Effectif']}")

    lignes.append("")
    lignes.append("## Contrôle des fichiers")
    lignes.append("")
    for _, row in controles.iterrows():
        lignes.append(
            f"- {row['Fichier']} : {row['Lignes élèves']} lignes, "
            f"{row['Colonnes originales']} colonnes originales, "
            f"colonne projet {row['Statut colonne projet']}"
        )

    if not doublons.empty:
        lignes.append("")
        lignes.append("## Doublons à vérifier")
        lignes.append("")
        for _, row in doublons.iterrows():
            lignes.append(
                f"- {row['Nom complet']} | {row['Ancienne classe']} | "
                f"né(e) le {row['Né(e) le']} | sortie : {row['Sortie']}"
            )

    if not sortis.empty:
        lignes.append("")
        lignes.append("## Élèves avec information de sortie")
        lignes.append("")
        for _, row in sortis.iterrows():
            lignes.append(
                f"- {row['Nom complet']} | {row['Ancienne classe']} | sortie : {row['Sortie']}"
            )

    lignes.append("")
    return "\n".join(lignes)


def main() -> None:
    ensure_dir(BUILD)
    ensure_dir(LOGS)

    entrees_classes = entrees_manifest("classe")

    if entrees_classes:
        sources = [
            (entree["path"], entree["classe_source"])
            for entree in entrees_classes
        ]
    else:
        csv_files = list_csv_files(DATA_CLASSES)
        if not csv_files:
            raise SystemExit(
                f"Aucun CSV trouvé dans {DATA_CLASSES}. "
                "Déposez les exports ProNote *_Classe.csv dans ce dossier "
                "ou renseignez data/imports/manifest_imports.csv."
            )
        sources = [(csv_file, "") for csv_file in csv_files]

    frames: list[pd.DataFrame] = []
    controles: list[dict[str, object]] = []

    for csv_file, classe_source in sources:
        df, controle = importer_fichier(csv_file, classe_source)
        frames.append(df)
        controles.append(controle)

    compilation = pd.concat(frames, ignore_index=True)
    controles_df = pd.DataFrame(controles)

    doublons = compilation[
        compilation.duplicated(subset=["Clé élève"], keep=False)
    ].sort_values(["Clé élève", "Ancienne classe", "Nom complet"])

    sortis = compilation[
        compilation["Sortie"].map(texte) != ""
    ].sort_values(["Ancienne classe", "Nom complet"])

    write_csv_semicolon(compilation, BUILD / "01_classes_compilees.csv")
    write_csv_semicolon(controles_df, BUILD / "01_controle_import.csv")
    write_csv_semicolon(doublons, BUILD / "01_doublons_eleves.csv")
    write_csv_semicolon(sortis, BUILD / "01_eleves_avec_sortie.csv")

    rapport = produire_rapport(compilation, controles_df, doublons, sortis)
    (LOGS / "01_rapport_import.md").write_text(rapport, encoding="utf-8")

    print("OK - Import ProNote terminé.")
    print(f"Fichiers importés : {len(sources)}")
    print(f"Lignes élèves compilées : {len(compilation)}")
    print(f"Élèves distincts : {compilation['Clé élève'].nunique()}")
    print(f"Doublons détectés : {len(doublons)} lignes concernées")
    print(f"Élèves avec information de sortie : {len(sortis)}")
    print("")
    print("Fichiers générés :")
    print(f"- {BUILD / '01_classes_compilees.csv'}")
    print(f"- {BUILD / '01_controle_import.csv'}")
    print(f"- {BUILD / '01_doublons_eleves.csv'}")
    print(f"- {BUILD / '01_eleves_avec_sortie.csv'}")
    print(f"- {LOGS / '01_rapport_import.md'}")


if __name__ == "__main__":
    main()
