from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib.io_csv import ensure_dir, read_csv_semicolon, write_csv_semicolon
from scripts.lib.normalisation import cle_simple, texte


BUILD = ROOT / "build"
SORTIES = ROOT / "sorties"
SORTIES_CLASSES = SORTIES / "classes"

FICHIER_REPARTITION = BUILD / "04_repartition_brouillon.csv"
FICHIER_CONTROLE_GENERAL = BUILD / "05_controle_general.csv"
FICHIER_CONTROLE_CLASSES = BUILD / "05_controle_classes.csv"
FICHIER_CONTROLE_OPTIONS = BUILD / "05_controle_options.csv"
FICHIER_ERREURS_ALERTES = BUILD / "05_erreurs_alertes.csv"
RAPPORT_CONTROLE = ROOT / "logs" / "05_rapport_controle.md"


COLONNES_EXPORT_CLASSE = [
    "Rang dans classe",
    "Classe proposée",
    "Nom",
    "Prénom",
    "Nom complet",
    "Sexe",
    "Né(e) le",
    "Ancienne classe",
    "Moyenne AN",
    "Moy. de base AN",
    "Projet d'accompagnement",
    "Options ProNote",
    "Options 5e",
    "Options détectées",
    "Classe imposée",
    "Commentaire vivier",
]


def nom_fichier_classe(classe: str) -> str:
    """
    Transforme '5 CASSIOPEE' en '5_CASSIOPEE.csv'.
    """
    s = texte(classe)
    s = re.sub(r"\s+", "_", s)
    s = re.sub(r"[^A-Za-z0-9À-ÖØ-öø-ÿ_-]+", "", s)
    return f"{s}.csv"


def verifier_absence_erreurs() -> tuple[int, int]:
    if not FICHIER_ERREURS_ALERTES.exists():
        return 0, 0

    df = read_csv_semicolon(FICHIER_ERREURS_ALERTES)

    if df.empty or "Gravité" not in df.columns:
        return 0, 0

    erreurs = int((df["Gravité"].map(cle_simple) == "ERREUR").sum())
    alertes = int((df["Gravité"].map(cle_simple) == "ALERTE").sum())
    return erreurs, alertes


def colonnes_disponibles(df: pd.DataFrame, colonnes: list[str]) -> list[str]:
    return [col for col in colonnes if col in df.columns]


def produire_manifest(
    repartition: pd.DataFrame,
    fichiers_classes: list[Path],
    erreurs: int,
    alertes: int,
) -> str:
    lignes: list[str] = []

    lignes.append("# Export final")
    lignes.append("")
    lignes.append(f"Élèves exportés : {len(repartition)}")
    lignes.append(f"Classes exportées : {repartition['Classe proposée'].nunique()}")
    lignes.append(f"Erreurs au dernier contrôle : {erreurs}")
    lignes.append(f"Alertes au dernier contrôle : {alertes}")
    lignes.append("")

    lignes.append("## Fichiers par classe")
    lignes.append("")
    for f in fichiers_classes:
        lignes.append(f"- {f.relative_to(ROOT)}")

    lignes.append("")
    lignes.append("## Fichiers de contrôle copiés")
    lignes.append("")
    lignes.append("- sorties/controle_general.csv")
    lignes.append("- sorties/controle_classes.csv")
    lignes.append("- sorties/controle_options.csv")
    lignes.append("- sorties/erreurs_alertes.csv")
    lignes.append("- sorties/rapport_controle.md")
    lignes.append("")

    return "\n".join(lignes)


def copier_si_existe(source: Path, destination: Path) -> None:
    if source.exists():
        ensure_dir(destination.parent)
        shutil.copy2(source, destination)


def main() -> None:
    ensure_dir(SORTIES)
    ensure_dir(SORTIES_CLASSES)

    if not FICHIER_REPARTITION.exists():
        raise SystemExit("Fichier build/04_repartition_brouillon.csv introuvable. Lancez d'abord scripts/04_repartition.py.")

    erreurs, alertes = verifier_absence_erreurs()

    if erreurs > 0:
        raise SystemExit(
            f"Export interrompu : {erreurs} erreur(s) détectée(s) au contrôle final. "
            "Corrigez la répartition ou les directives, puis relancez scripts/05_controles.py."
        )

    repartition = read_csv_semicolon(FICHIER_REPARTITION)

    if "Classe proposée" not in repartition.columns:
        raise SystemExit("Colonne 'Classe proposée' introuvable dans la répartition.")

    if "Rang dans classe" not in repartition.columns:
        repartition = repartition.sort_values(["Classe proposée", "Nom", "Prénom"]).copy()
        repartition["Rang dans classe"] = repartition.groupby("Classe proposée").cumcount() + 1

    repartition = repartition.sort_values(["Classe proposée", "Rang dans classe", "Nom", "Prénom"]).reset_index(drop=True)

    write_csv_semicolon(repartition, SORTIES / "repartition_complete.csv")

    fichiers_classes: list[Path] = []

    colonnes = colonnes_disponibles(repartition, COLONNES_EXPORT_CLASSE)

    for classe, dfc in repartition.groupby("Classe proposée", sort=True):
        df_export = dfc[colonnes].copy()
        path = SORTIES_CLASSES / nom_fichier_classe(str(classe))
        write_csv_semicolon(df_export, path)
        fichiers_classes.append(path)

    copier_si_existe(FICHIER_CONTROLE_GENERAL, SORTIES / "controle_general.csv")
    copier_si_existe(FICHIER_CONTROLE_CLASSES, SORTIES / "controle_classes.csv")
    copier_si_existe(FICHIER_CONTROLE_OPTIONS, SORTIES / "controle_options.csv")
    copier_si_existe(FICHIER_ERREURS_ALERTES, SORTIES / "erreurs_alertes.csv")
    copier_si_existe(RAPPORT_CONTROLE, SORTIES / "rapport_controle.md")

    manifest = produire_manifest(repartition, fichiers_classes, erreurs, alertes)
    (SORTIES / "manifest.md").write_text(manifest, encoding="utf-8")

    print("OK - Export final terminé.")
    print(f"Élèves exportés : {len(repartition)}")
    print(f"Classes exportées : {repartition['Classe proposée'].nunique()}")
    print(f"Erreurs : {erreurs}")
    print(f"Alertes : {alertes}")
    print("")
    print("Fichiers principaux :")
    print(f"- {SORTIES / 'repartition_complete.csv'}")
    print(f"- {SORTIES_CLASSES}")
    print(f"- {SORTIES / 'manifest.md'}")


if __name__ == "__main__":
    main()
