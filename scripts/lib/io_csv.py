from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd


CSV_SEPARATOR = ";"
DEFAULT_ENCODING = "utf-8-sig"
ENCODINGS_TO_TRY = ("utf-8-sig", "utf-8", "cp1252", "latin1")


def ensure_dir(path: str | Path) -> Path:
    """Crée un dossier si nécessaire et retourne son Path."""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def list_csv_files(folder: str | Path) -> list[Path]:
    """
    Retourne les fichiers CSV d'un dossier, triés par nom.

    Ignore les fichiers cachés macOS de type ._fichier.csv et plus généralement
    les fichiers dont le nom commence par un point.
    """
    p = Path(folder)
    if not p.exists():
        return []
    return sorted([
        f for f in p.iterdir()
        if f.is_file()
        and f.suffix.lower() == ".csv"
        and not f.name.startswith(".")
    ])


def read_csv_semicolon(path: str | Path, dtype: str = "string") -> pd.DataFrame:
    """
    Lit un CSV au séparateur ; avec plusieurs tentatives d'encodage.

    Les exports ProNote sont souvent en UTF-8 avec BOM ou en Windows-1252.
    """
    path = Path(path)
    last_error: Exception | None = None

    for encoding in ENCODINGS_TO_TRY:
        try:
            df = pd.read_csv(
                path,
                sep=CSV_SEPARATOR,
                encoding=encoding,
                dtype=dtype,
                keep_default_na=False,
                na_values=[],
            )
            df.columns = [str(c).strip().replace("\ufeff", "") for c in df.columns]
            return df
        except Exception as exc:
            last_error = exc

    raise RuntimeError(f"Impossible de lire le CSV : {path}") from last_error


def write_csv_semicolon(df: pd.DataFrame, path: str | Path) -> Path:
    """Écrit un DataFrame en CSV ; encodé UTF-8 avec BOM, compatible Numbers/Excel."""
    path = Path(path)
    ensure_dir(path.parent)
    df.to_csv(path, sep=CSV_SEPARATOR, index=False, encoding=DEFAULT_ENCODING)
    return path


def read_many_csv(folder: str | Path) -> dict[Path, pd.DataFrame]:
    """Lit tous les CSV d'un dossier et retourne {chemin: DataFrame}."""
    files = list_csv_files(folder)
    return {file: read_csv_semicolon(file) for file in files}


def empty_csv(path: str | Path, columns: Iterable[str]) -> Path:
    """Crée un CSV vide avec les colonnes indiquées."""
    df = pd.DataFrame(columns=list(columns))
    return write_csv_semicolon(df, path)


def require_columns(df: pd.DataFrame, required: Iterable[str], source: str = "") -> None:
    """Vérifie qu'un DataFrame contient les colonnes requises."""
    missing = [col for col in required if col not in df.columns]
    if missing:
        suffix = f" dans {source}" if source else ""
        raise ValueError(f"Colonnes manquantes{suffix} : {missing}")


def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Nettoie légèrement les noms de colonnes sans les renommer fonctionnellement."""
    copy = df.copy()
    copy.columns = [
        str(c)
        .strip()
        .replace("\ufeff", "")
        .replace("\n", " ")
        .replace("\r", " ")
        for c in copy.columns
    ]
    return copy
