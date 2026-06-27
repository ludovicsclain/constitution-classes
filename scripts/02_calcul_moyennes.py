from __future__ import annotations

import csv
import re
import sys
from pathlib import Path
from statistics import mean

import pandas as pd
from unidecode import unidecode

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib.io_csv import ensure_dir, read_csv_semicolon, write_csv_semicolon
from scripts.lib.manifest_imports import entrees_manifest
from scripts.lib.normalisation import (
    cle_eleve,
    cle_simple,
    extraire_nom_prenom_depuis_nom_complet,
    texte,
)


DATA_RESULTATS = ROOT / "data" / "pronote" / "resultats"
DIRECTIVES = ROOT / "data" / "directives"
BUILD = ROOT / "build"
LOGS = ROOT / "logs"

FICHIER_CLASSES_COMPILEES = BUILD / "01_classes_compilees.csv"
FICHIER_MATIERES_BASE = DIRECTIVES / "matieres_base.csv"


def lire_csv_brut(path: Path) -> list[list[str]]:
    """Lit un CSV ProNote avec plusieurs encodages possibles."""
    encodings = ("utf-8-sig", "utf-8", "cp1252", "latin1")
    last_error: Exception | None = None

    for enc in encodings:
        try:
            with open(path, newline="", encoding=enc) as f:
                return list(csv.reader(f, delimiter=";"))
        except Exception as exc:
            last_error = exc

    raise RuntimeError(f"Impossible de lire {path}") from last_error


def lister_fichiers_resultats(folder: Path) -> list[Path]:
    """
    Liste récursivement les CSV de résultats ProNote.

    Ignore :
    - les fichiers cachés macOS ;
    - les exports de classe ;
    - les CSV générés par le pipeline.
    """
    if not folder.exists():
        return []

    fichiers: list[Path] = []
    for p in folder.rglob("*.csv"):
        nom = p.name
        nom_ascii = unidecode(nom).lower()

        if nom.startswith("."):
            continue
        if "resultats" not in nom_ascii:
            continue
        if "classe" in nom_ascii:
            continue

        fichiers.append(p)

    return sorted(fichiers)


def inferer_ancienne_classe(path: Path, ancienne_classe_manifest: str = "") -> str:
    """
    Extrait l'ancienne classe.

    Priorité :
    1. manifest_imports.csv si renseigné ;
    2. ancien comportement par nom de fichier.
    """
    if texte(ancienne_classe_manifest):
        return texte(ancienne_classe_manifest)

    stem = path.stem
    partie = stem.split("_")[0]
    partie = re.sub(r"^\d{4}-\d{2}\s+", "", partie)
    return partie.strip()


def inferer_periode(path: Path, periode_manifest: str = "") -> str:
    """
    Extrait S1, S2, T1, T2, T3, etc.

    Priorité :
    1. manifest_imports.csv si renseigné ;
    2. ancien comportement par nom de fichier.
    """
    if texte(periode_manifest):
        return texte(periode_manifest)

    nom = unidecode(path.stem).upper()
    match = re.search(r"RESULTATS[_\s-]+([A-Z]\d+)", nom)
    if match:
        return match.group(1)

    match = re.search(r"[_\s-]([ST]\d+)$", nom)
    if match:
        return match.group(1)

    return "PERIODE"


def nombre_ou_none(value: object) -> float | None:
    """
    Convertit une note ProNote en float.

    Ignore les valeurs non numériques : Abs, N.Not, -, vide, etc.
    """
    s = texte(value)
    if not s:
        return None

    s = s.replace(",", ".")
    s = s.replace(" ", "")

    try:
        return float(s)
    except ValueError:
        return None


def moyenne_valeurs(values: list[float | None]) -> float | None:
    nums = [v for v in values if v is not None]
    if not nums:
        return None
    return round(mean(nums), 2)


def charger_codes_matieres_base() -> set[str]:
    """
    Charge les codes de matières à inclure dans la moyenne de base.

    Le fichier attendu est :
    data/directives/matieres_base.csv
    """
    if not FICHIER_MATIERES_BASE.exists():
        return {"FRANC", "MATHS", "AGL1", "ANG1", "ANGL", "ESP1", "ALL1", "HI-GE", "PH-CH", "SVT"}

    df = read_csv_semicolon(FICHIER_MATIERES_BASE)
    codes: set[str] = set()

    for _, row in df.iterrows():
        code = cle_simple(row.get("Code matière", ""))
        inclure = cle_simple(row.get("Inclure", ""))
        if code and inclure in {"OUI", "O", "YES", "Y", "1", "TRUE", "VRAI"}:
            codes.add(code)

    return codes


def trouver_index_moyenne_generale(h0: list[str]) -> int | None:
    for idx, value in enumerate(h0):
        if texte(value).lower() == "moyenne":
            return idx
    return None


def trouver_index_moyenne_base_explicite(h0: list[str], h1: list[str]) -> int | None:
    """
    Certains exports peuvent contenir une colonne explicite MOY sous MOYENNE DE BASE.
    Dans ce cas, on l'utilise. Sinon, on calculera la moyenne de base.
    """
    for idx, (a, b) in enumerate(zip(h0, h1)):
        a_key = cle_simple(a)
        b_key = cle_simple(b)
        if "MOYENNEDEBASE" in a_key and b_key in {"MOY", "MOYENNE"}:
            return idx

    for idx, b in enumerate(h1):
        if cle_simple(b) == "MOY":
            return idx

    return None


def colonnes_matieres_base(h1: list[str], codes_base: set[str]) -> dict[str, list[int]]:
    """
    Regroupe les colonnes par code matière.

    Exemple :
    FRANC peut apparaître sur plusieurs colonnes ; on calcule d'abord
    une moyenne par matière, puis une moyenne des matières retenues.
    """
    cols: dict[str, list[int]] = {}

    for idx, value in enumerate(h1):
        code = cle_simple(value)
        if not code:
            continue
        if code in codes_base:
            cols.setdefault(code, []).append(idx)

    return cols


def calculer_moyenne_base_depuis_matieres(row: list[str], cols_base: dict[str, list[int]]) -> float | None:
    moyennes_par_matiere: list[float] = []

    for _, indexes in cols_base.items():
        valeurs: list[float | None] = []
        for idx in indexes:
            if idx < len(row):
                valeurs.append(nombre_ou_none(row[idx]))
        moy = moyenne_valeurs(valeurs)
        if moy is not None:
            moyennes_par_matiere.append(moy)

    if not moyennes_par_matiere:
        return None

    return round(mean(moyennes_par_matiere), 2)


def parser_fichier_resultats(path: Path, codes_base: set[str], ancienne_classe_manifest: str = "", periode_manifest: str = "") -> tuple[list[dict[str, object]], dict[str, object]]:
    rows = lire_csv_brut(path)

    if len(rows) < 4:
        return [], {
            "Fichier": str(path.relative_to(ROOT)),
            "Ancienne classe": inferer_ancienne_classe(path, ancienne_classe_manifest),
            "Période": inferer_periode(path, periode_manifest),
            "Statut": "ignoré - moins de 4 lignes",
            "Lignes résultats": 0,
        }

    h0, h1, h2 = rows[0], rows[1], rows[2]
    idx_moyenne = trouver_index_moyenne_generale(h0)
    idx_base_explicite = trouver_index_moyenne_base_explicite(h0, h1)
    cols_base = colonnes_matieres_base(h1, codes_base)

    if idx_moyenne is None:
        return [], {
            "Fichier": str(path.relative_to(ROOT)),
            "Ancienne classe": inferer_ancienne_classe(path, ancienne_classe_manifest),
            "Période": inferer_periode(path, periode_manifest),
            "Statut": "ignoré - colonne Moyenne introuvable",
            "Lignes résultats": 0,
        }

    ancienne_classe = inferer_ancienne_classe(path, ancienne_classe_manifest)
    periode = inferer_periode(path, periode_manifest)

    resultats: list[dict[str, object]] = []

    for row in rows[3:]:
        if not row:
            continue

        nom_complet = texte(row[0] if len(row) > 0 else "")
        if not nom_complet:
            continue

        nom_key = cle_simple(nom_complet)
        if nom_key.startswith("MOYENNE"):
            continue

        nom, prenom = extraire_nom_prenom_depuis_nom_complet(nom_complet)
        key = cle_eleve(nom, prenom)

        moyenne = nombre_ou_none(row[idx_moyenne]) if idx_moyenne < len(row) else None

        if idx_base_explicite is not None and idx_base_explicite < len(row):
            moyenne_base = nombre_ou_none(row[idx_base_explicite])
            source_base = "colonne explicite"
        else:
            moyenne_base = calculer_moyenne_base_depuis_matieres(row, cols_base)
            source_base = "calcul matières"

        resultats.append({
            "Clé élève": key,
            "Nom": nom,
            "Prénom": prenom,
            "Nom complet résultats": nom_complet,
            "Ancienne classe résultats": ancienne_classe,
            "Période": periode,
            "Fichier résultats": path.name,
            "Moyenne période": moyenne if moyenne is not None else "",
            "Moyenne de base période": moyenne_base if moyenne_base is not None else "",
            "Source moyenne de base": source_base,
        })

    controle = {
        "Fichier": str(path.relative_to(ROOT)),
        "Ancienne classe": ancienne_classe,
        "Période": periode,
        "Statut": "OK",
        "Lignes résultats": len(resultats),
        "Colonne moyenne générale": idx_moyenne,
        "Colonne moyenne de base explicite": "" if idx_base_explicite is None else idx_base_explicite,
        "Matières base utilisées": "|".join(sorted(cols_base.keys())),
    }

    return resultats, controle


def agreger_annuel(resultats_df: pd.DataFrame) -> pd.DataFrame:
    if resultats_df.empty:
        return pd.DataFrame(columns=[
            "Clé élève",
            "Moyenne AN",
            "Moy. de base AN",
            "Périodes avec moyenne",
            "Périodes avec moyenne de base",
        ])

    df = resultats_df.copy()

    df["Moyenne période num"] = pd.to_numeric(df["Moyenne période"], errors="coerce")
    df["Moyenne de base période num"] = pd.to_numeric(df["Moyenne de base période"], errors="coerce")

    grouped = df.groupby("Clé élève", dropna=False)

    annuel = grouped.agg(
        **{
            "Nom complet résultats": ("Nom complet résultats", "first"),
            "Ancienne classe résultats": ("Ancienne classe résultats", "first"),
            "Moyenne AN": ("Moyenne période num", "mean"),
            "Moy. de base AN": ("Moyenne de base période num", "mean"),
            "Périodes avec moyenne": ("Moyenne période num", lambda s: int(s.notna().sum())),
            "Périodes avec moyenne de base": ("Moyenne de base période num", lambda s: int(s.notna().sum())),
            "Périodes résultats": ("Période", lambda s: "|".join(sorted(set(map(str, s))))),
        }
    ).reset_index()

    annuel["Moyenne AN"] = annuel["Moyenne AN"].round(2)
    annuel["Moy. de base AN"] = annuel["Moy. de base AN"].round(2)

    annuel["Moyenne AN"] = annuel["Moyenne AN"].where(annuel["Moyenne AN"].notna(), "")
    annuel["Moy. de base AN"] = annuel["Moy. de base AN"].where(annuel["Moy. de base AN"].notna(), "")

    return annuel


def produire_rapport(
    fichiers: list[Path],
    controles_df: pd.DataFrame,
    resultats_df: pd.DataFrame,
    annuel_df: pd.DataFrame,
    classes_avec_moyennes: pd.DataFrame,
    resultats_non_rapproches: pd.DataFrame,
    classes_sans_moyenne: pd.DataFrame,
    codes_base: set[str],
) -> str:
    lignes: list[str] = []

    lignes.append("# Rapport calcul des moyennes")
    lignes.append("")
    lignes.append(f"Fichiers de résultats détectés : {len(fichiers)}")
    lignes.append(f"Lignes de résultats période : {len(resultats_df)}")
    lignes.append(f"Élèves distincts avec au moins un résultat : {annuel_df['Clé élève'].nunique() if not annuel_df.empty else 0}")
    lignes.append(f"Lignes élèves dans la compilation enrichie : {len(classes_avec_moyennes)}")
    lignes.append(f"Lignes de résultats non rapprochées avec la compilation : {len(resultats_non_rapproches)}")
    lignes.append(f"Lignes de la compilation sans moyenne annuelle : {len(classes_sans_moyenne)}")
    lignes.append("")
    lignes.append(f"Matières utilisées pour la moyenne de base calculée : {', '.join(sorted(codes_base))}")
    lignes.append("")

    lignes.append("## Fichiers traités")
    lignes.append("")
    for _, row in controles_df.iterrows():
        lignes.append(
            f"- {row['Fichier']} : {row['Statut']}, "
            f"{row['Lignes résultats']} lignes, période {row['Période']}, "
            f"matières base : {row.get('Matières base utilisées', '')}"
        )

    if not resultats_non_rapproches.empty:
        lignes.append("")
        lignes.append("## Résultats non rapprochés")
        lignes.append("")
        for _, row in resultats_non_rapproches.head(50).iterrows():
            lignes.append(
                f"- {row['Nom complet résultats']} | {row['Ancienne classe résultats']} | {row['Période']}"
            )

    if not classes_sans_moyenne.empty:
        lignes.append("")
        lignes.append("## Élèves de la compilation sans moyenne annuelle")
        lignes.append("")
        for _, row in classes_sans_moyenne.head(80).iterrows():
            lignes.append(
                f"- {row['Nom complet']} | {row['Ancienne classe']} | sortie : {row.get('Sortie', '')}"
            )

    lignes.append("")
    return "\n".join(lignes)


def main() -> None:
    ensure_dir(BUILD)
    ensure_dir(LOGS)

    if not FICHIER_CLASSES_COMPILEES.exists():
        raise SystemExit("Fichier build/01_classes_compilees.csv introuvable. Lancez d'abord scripts/01_import_pronote.py.")

    entrees_resultats = entrees_manifest("resultats")

    if entrees_resultats:
        sources = [
            (entree["path"], entree["classe_source"], entree["periode"])
            for entree in entrees_resultats
        ]
    else:
        fichiers_detectes = lister_fichiers_resultats(DATA_RESULTATS)
        if not fichiers_detectes:
            raise SystemExit(
                f"Aucun CSV de résultats trouvé dans {DATA_RESULTATS}. "
                "Déposez les exports ProNote *_Résultats_*.csv dans ce dossier "
                "ou renseignez data/imports/manifest_imports.csv."
            )
        sources = [(fichier, "", "") for fichier in fichiers_detectes]

    fichiers = [source[0] for source in sources]

    codes_base = charger_codes_matieres_base()

    all_resultats: list[dict[str, object]] = []
    controles: list[dict[str, object]] = []

    for fichier, classe_source, periode in sources:
        resultats, controle = parser_fichier_resultats(
            fichier,
            codes_base,
            ancienne_classe_manifest=classe_source,
            periode_manifest=periode,
        )
        all_resultats.extend(resultats)
        controles.append(controle)

    resultats_df = pd.DataFrame(all_resultats)
    controles_df = pd.DataFrame(controles)

    annuel_df = agreger_annuel(resultats_df)

    classes_df = read_csv_semicolon(FICHIER_CLASSES_COMPILEES)

    classes_avec_moyennes = classes_df.merge(
        annuel_df[
            [
                "Clé élève",
                "Moyenne AN",
                "Moy. de base AN",
                "Périodes avec moyenne",
                "Périodes avec moyenne de base",
                "Périodes résultats",
            ]
        ],
        on="Clé élève",
        how="left",
    )

    cles_compilation = set(classes_df["Clé élève"].astype(str))
    if not resultats_df.empty:
        resultats_non_rapproches = resultats_df[
            ~resultats_df["Clé élève"].astype(str).isin(cles_compilation)
        ].copy()
    else:
        resultats_non_rapproches = pd.DataFrame()

    classes_sans_moyenne = classes_avec_moyennes[
        classes_avec_moyennes["Moyenne AN"].isna()
        | (classes_avec_moyennes["Moyenne AN"].astype(str) == "")
    ].copy()

    write_csv_semicolon(resultats_df, BUILD / "02_resultats_par_periode.csv")
    write_csv_semicolon(controles_df, BUILD / "02_controle_resultats.csv")
    write_csv_semicolon(annuel_df, BUILD / "02_moyennes_annuelles.csv")
    write_csv_semicolon(classes_avec_moyennes, BUILD / "02_classes_avec_moyennes.csv")
    write_csv_semicolon(resultats_non_rapproches, BUILD / "02_resultats_non_rapproches.csv")
    write_csv_semicolon(classes_sans_moyenne, BUILD / "02_classes_sans_moyenne.csv")

    rapport = produire_rapport(
        fichiers=fichiers,
        controles_df=controles_df,
        resultats_df=resultats_df,
        annuel_df=annuel_df,
        classes_avec_moyennes=classes_avec_moyennes,
        resultats_non_rapproches=resultats_non_rapproches,
        classes_sans_moyenne=classes_sans_moyenne,
        codes_base=codes_base,
    )
    (LOGS / "02_rapport_moyennes.md").write_text(rapport, encoding="utf-8")

    print("OK - Calcul des moyennes terminé.")
    print(f"Fichiers de résultats détectés : {len(fichiers)}")
    print(f"Lignes de résultats période : {len(resultats_df)}")
    print(f"Élèves distincts avec au moins un résultat : {annuel_df['Clé élève'].nunique() if not annuel_df.empty else 0}")
    print(f"Lignes de compilation enrichie : {len(classes_avec_moyennes)}")
    print(f"Résultats non rapprochés : {len(resultats_non_rapproches)}")
    print(f"Élèves de la compilation sans moyenne annuelle : {len(classes_sans_moyenne)}")
    print("")
    print("Fichiers générés :")
    print(f"- {BUILD / '02_resultats_par_periode.csv'}")
    print(f"- {BUILD / '02_controle_resultats.csv'}")
    print(f"- {BUILD / '02_moyennes_annuelles.csv'}")
    print(f"- {BUILD / '02_classes_avec_moyennes.csv'}")
    print(f"- {BUILD / '02_resultats_non_rapproches.csv'}")
    print(f"- {BUILD / '02_classes_sans_moyenne.csv'}")
    print(f"- {LOGS / '02_rapport_moyennes.md'}")


if __name__ == "__main__":
    main()
