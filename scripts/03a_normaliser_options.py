from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib.io_csv import ensure_dir, read_csv_semicolon, write_csv_semicolon
from scripts.lib.normalisation import texte
from scripts.lib.options_normalisation import (
    charger_mapping_options,
    charger_options_canoniques,
    joindre_options,
    normaliser_options_texte,
)


BUILD = ROOT / "build"
LOGS = ROOT / "logs"

FICHIER_VIVIER = BUILD / "03_eleves_a_repartir.csv"

SORTIE_NORMALISATION = BUILD / "03a_options_normalisation.csv"
SORTIE_INCONNUS = BUILD / "03a_options_non_reconnues.csv"
RAPPORT = LOGS / "03a_rapport_normalisation_options.md"


COLONNES_OPTIONS_PRIORITAIRES = [
    "Options 5e",
    "Options cible",
    "Options ProNote",
    "Options détectées",
]


def nom_complet(row: pd.Series) -> str:
    if "Nom complet" in row.index and texte(row.get("Nom complet", "")):
        return texte(row.get("Nom complet", ""))

    nom = texte(row.get("Nom", ""))
    prenom = texte(row.get("Prénom", row.get("Prenom", "")))

    return f"{nom} {prenom}".strip()


def valeur_options_source(row: pd.Series) -> str:
    """
    Source principale des options après 03_prepare_vivier.py.

    En pratique, Options 5e est déjà le champ utilisé par la répartition.
    """
    for col in COLONNES_OPTIONS_PRIORITAIRES:
        if col in row.index and texte(row.get(col, "")):
            return texte(row.get(col, ""))

    return ""


def main() -> None:
    ensure_dir(BUILD)
    ensure_dir(LOGS)

    if not FICHIER_VIVIER.exists():
        raise SystemExit(
            f"Fichier introuvable : {FICHIER_VIVIER}\n"
            "Lancez d'abord : python scripts/03_prepare_vivier.py"
        )

    vivier = read_csv_semicolon(FICHIER_VIVIER)
    mapping = charger_mapping_options()
    options_canoniques = charger_options_canoniques()

    if "Options 5e" not in vivier.columns:
        vivier["Options 5e"] = ""

    lignes_normalisation: list[dict[str, object]] = []
    lignes_inconnues: list[dict[str, object]] = []

    compteur_options = Counter()
    nb_eleves_avec_options = 0
    nb_eleves_modifies = 0

    for idx, row in vivier.iterrows():
        source = valeur_options_source(row)
        normalisees, inconnues = normaliser_options_texte(
            source,
            mapping=mapping,
            options_canoniques=options_canoniques,
        )

        avant = texte(row.get("Options 5e", ""))
        apres = joindre_options(normalisees)

        if apres:
            nb_eleves_avec_options += 1

        if avant != apres:
            nb_eleves_modifies += 1

        for option in normalisees:
            compteur_options[option] += 1

        vivier.at[idx, "Options source avant normalisation"] = source
        vivier.at[idx, "Options normalisées"] = apres
        vivier.at[idx, "Options 5e"] = apres

        eleve = nom_complet(row)

        lignes_normalisation.append({
            "Élève": eleve,
            "Ancienne classe": texte(row.get("Ancienne classe", "")),
            "Options source": source,
            "Options normalisées": apres,
            "Options modifiées": "oui" if avant != apres else "non",
        })

        for fragment in inconnues:
            lignes_inconnues.append({
                "Élève": eleve,
                "Ancienne classe": texte(row.get("Ancienne classe", "")),
                "Fragment non reconnu": fragment,
                "Options source": source,
                "Suggestion": "Ajouter un libellé dans data/directives/mapping_options.csv si ce fragment correspond à une option utile.",
            })

    normalisation_df = pd.DataFrame(lignes_normalisation)
    inconnus_df = pd.DataFrame(lignes_inconnues)

    if inconnus_df.empty:
        inconnus_df = pd.DataFrame(columns=[
            "Élève",
            "Ancienne classe",
            "Fragment non reconnu",
            "Options source",
            "Suggestion",
        ])

    # Réécriture du vivier : c'est volontaire.
    # Les étapes 03b et 04 utiliseront désormais Options 5e normalisé.
    write_csv_semicolon(vivier, FICHIER_VIVIER)
    write_csv_semicolon(normalisation_df, SORTIE_NORMALISATION)
    write_csv_semicolon(inconnus_df, SORTIE_INCONNUS)

    lignes_rapport = []
    lignes_rapport.append("# Rapport normalisation des options")
    lignes_rapport.append("")
    lignes_rapport.append(f"- Élèves dans le vivier : {len(vivier)}")
    lignes_rapport.append(f"- Élèves avec au moins une option normalisée : {nb_eleves_avec_options}")
    lignes_rapport.append(f"- Élèves dont le champ Options 5e a été modifié : {nb_eleves_modifies}")
    lignes_rapport.append(f"- Fragments non reconnus : {len(inconnus_df)}")
    lignes_rapport.append("")

    lignes_rapport.append("## Options normalisées détectées")
    lignes_rapport.append("")
    if compteur_options:
        for option, count in sorted(compteur_options.items()):
            lignes_rapport.append(f"- {option} : {count}")
    else:
        lignes_rapport.append("Aucune option normalisée détectée.")
    lignes_rapport.append("")

    if not inconnus_df.empty:
        lignes_rapport.append("## Fragments non reconnus")
        lignes_rapport.append("")
        for _, row in inconnus_df.head(100).iterrows():
            lignes_rapport.append(
                f"- {row['Élève']} | {row['Fragment non reconnu']} | source : {row['Options source']}"
            )
        lignes_rapport.append("")

    lignes_rapport.append("## Principe")
    lignes_rapport.append("")
    lignes_rapport.append(
        "Cette étape applique data/directives/mapping_options.csv aux options issues de ProNote "
        "ou des choix d'options cible. Elle réécrit le champ Options 5e avec des options canoniques "
        "avant le précontrôle et la répartition."
    )
    lignes_rapport.append("")

    RAPPORT.write_text("\n".join(lignes_rapport), encoding="utf-8")

    print("OK - Normalisation des options terminée.")
    print(f"Élèves traités : {len(vivier)}")
    print(f"Élèves avec options normalisées : {nb_eleves_avec_options}")
    print(f"Élèves modifiés : {nb_eleves_modifies}")
    print(f"Fragments non reconnus : {len(inconnus_df)}")
    print("")
    print("Fichiers générés :")
    print(f"- {FICHIER_VIVIER}")
    print(f"- {SORTIE_NORMALISATION}")
    print(f"- {SORTIE_INCONNUS}")
    print(f"- {RAPPORT}")


if __name__ == "__main__":
    main()
