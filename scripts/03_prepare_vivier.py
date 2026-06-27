from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib.io_csv import ensure_dir, read_csv_semicolon, write_csv_semicolon
from scripts.lib.normalisation import cle_eleve, cle_simple, joindre_liste, texte


BUILD = ROOT / "build"
DIRECTIVES = ROOT / "data" / "directives"
LOGS = ROOT / "logs"

FICHIER_SOURCE = BUILD / "02_classes_avec_moyennes.csv"
FICHIER_ENTRANTS_SORTANTS = DIRECTIVES / "entrants_sortants.csv"
FICHIER_CHOIX_OPTIONS_CIBLE = DIRECTIVES / "choix_options_cible.csv"
FICHIER_CONTRAINTES_ELEVES = DIRECTIVES / "contraintes_eleves.csv"


STATUTS_SORTANTS = {
    "SORTANT",
    "SORTIE",
    "SORTI",
    "EXCLU",
    "NONRETENU",
    "NONPLACE",
    "NONPLACE",
    "QUITTE",
}

STATUTS_ENTRANTS = {
    "ENTRANT",
    "ENTREE",
    "NOUVEAU",
    "NOUVELLE",
}


def lire_entrants_sortants() -> pd.DataFrame:
    if not FICHIER_ENTRANTS_SORTANTS.exists():
        return pd.DataFrame(columns=[
            "Nom", "Prénom", "Statut", "Sexe", "Date de naissance",
            "Classe demandée", "Options 5e", "Commentaire", "Clé élève",
            "Statut normalisé",
        ])

    df = read_csv_semicolon(FICHIER_ENTRANTS_SORTANTS)

    for col in [
        "Nom", "Prénom", "Statut", "Sexe", "Date de naissance",
        "Classe demandée", "Options 5e", "Commentaire",
    ]:
        if col not in df.columns:
            df[col] = ""

    df["Clé élève"] = df.apply(lambda row: cle_eleve(row["Nom"], row["Prénom"]), axis=1)
    df["Statut normalisé"] = df["Statut"].map(cle_simple)

    return df


def lire_choix_options_cible() -> pd.DataFrame:
    """
    Lit les choix d'options du niveau cible.

    Fichier attendu :
    data/directives/choix_options_cible.csv

    Colonnes :
    - Niveau cible : informatif pour l'instant
    - Nom
    - Prénom
    - Options cible : liste séparée par |
    - Classe imposée
    - Classes interdites : liste séparée par |
    - Commentaire
    """
    if not FICHIER_CHOIX_OPTIONS_CIBLE.exists():
        return pd.DataFrame(columns=[
            "Niveau cible", "Nom", "Prénom", "Options cible",
            "Classe imposée", "Classes interdites", "Commentaire",
            "Clé élève",
        ])

    df = read_csv_semicolon(FICHIER_CHOIX_OPTIONS_CIBLE)

    for col in [
        "Niveau cible", "Nom", "Prénom", "Options cible",
        "Classe imposée", "Classes interdites", "Commentaire",
    ]:
        if col not in df.columns:
            df[col] = ""

    df["Clé élève"] = df.apply(lambda row: cle_eleve(row["Nom"], row["Prénom"]), axis=1)

    # On ignore les lignes sans nom/prénom.
    df = df[df["Clé élève"].map(texte) != ""].copy()

    # En cas de doublon dans le fichier de choix, la dernière ligne l'emporte.
    df = df.drop_duplicates(subset=["Clé élève"], keep="last").reset_index(drop=True)

    return df


def marquer_exclusions(base: pd.DataFrame, directives: pd.DataFrame) -> pd.DataFrame:
    df = base.copy()

    df["Exclu du vivier"] = False
    df["Motif exclusion"] = ""

    sortants = set(
        directives.loc[
            directives["Statut normalisé"].map(lambda s: s in STATUTS_SORTANTS),
            "Clé élève",
        ].astype(str)
    )

    # 1. Exclusion par directive explicite.
    mask_directive_sortant = df["Clé élève"].astype(str).isin(sortants)
    df.loc[mask_directive_sortant, "Exclu du vivier"] = True
    df.loc[mask_directive_sortant, "Motif exclusion"] = "directive sortant"

    # 2. Gestion des lignes avec une information de sortie ProNote.
    # Si un élève existe en doublon avec une ligne active, seule la ligne sortie est exclue.
    # Si un élève n'a qu'une ligne et qu'elle est sortie, il est exclu.
    for key, group in df.groupby("Clé élève", dropna=False):
        sortie_non_vide = group["Sortie"].map(texte) != ""
        actif_existe = (group["Sortie"].map(texte) == "").any()

        if sortie_non_vide.any():
            indexes_sortie = group.loc[sortie_non_vide].index

            for idx in indexes_sortie:
                if df.at[idx, "Motif exclusion"]:
                    df.at[idx, "Motif exclusion"] += " | ligne sortie ProNote"
                else:
                    df.at[idx, "Motif exclusion"] = "ligne sortie ProNote"

                df.at[idx, "Exclu du vivier"] = True

            # Si toutes les lignes sont sorties et aucune directive ne précise autre chose,
            # l'élève sera bien exclu.
            if not actif_existe:
                for idx in group.index:
                    df.at[idx, "Exclu du vivier"] = True
                    if "ligne sortie ProNote" not in df.at[idx, "Motif exclusion"]:
                        df.at[idx, "Motif exclusion"] = joindre_liste([
                            df.at[idx, "Motif exclusion"],
                            "ligne sortie ProNote",
                        ])

    return df


def dedoublonner_actifs(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Conserve une seule ligne active par clé élève.

    Priorité :
    - ligne non exclue ;
    - ligne sans Sortie ;
    - ligne ayant une moyenne annuelle ;
    - première ligne restante.
    """
    actifs = df[df["Exclu du vivier"] == False].copy()
    exclus = df[df["Exclu du vivier"] == True].copy()

    gardes: list[pd.Series] = []
    doublons_actifs: list[pd.Series] = []

    for key, group in actifs.groupby("Clé élève", dropna=False):
        group = group.copy()

        group["_score_garde"] = 0
        group.loc[group["Sortie"].map(texte) == "", "_score_garde"] += 10

        if "Moyenne AN" in group.columns:
            group.loc[group["Moyenne AN"].map(texte) != "", "_score_garde"] += 5

        group = group.sort_values(
            by=["_score_garde", "Ancienne classe", "Nom complet"],
            ascending=[False, True, True],
        )

        garde = group.iloc[0].drop(labels=["_score_garde"])
        gardes.append(garde)

        if len(group) > 1:
            for _, row in group.iloc[1:].iterrows():
                row = row.drop(labels=["_score_garde"])
                row["Exclu du vivier"] = True
                row["Motif exclusion"] = joindre_liste([
                    row.get("Motif exclusion", ""),
                    "doublon actif non retenu",
                ])
                doublons_actifs.append(row)

    vivier = pd.DataFrame(gardes).reset_index(drop=True) if gardes else pd.DataFrame()
    doublons_df = pd.DataFrame(doublons_actifs).reset_index(drop=True) if doublons_actifs else pd.DataFrame()

    if not doublons_df.empty:
        exclus = pd.concat([exclus, doublons_df], ignore_index=True)

    return vivier, exclus


def construire_entrants(directives: pd.DataFrame, colonnes_reference: list[str], cles_deja_presentes: set[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    entrants_rows: list[dict[str, object]] = []
    entrants_ignores: list[dict[str, object]] = []

    entrants = directives[
        directives["Statut normalisé"].map(lambda s: s in STATUTS_ENTRANTS)
    ].copy()

    for _, row in entrants.iterrows():
        key = str(row["Clé élève"])

        if key in cles_deja_presentes:
            entrants_ignores.append({
                "Clé élève": key,
                "Nom": row.get("Nom", ""),
                "Prénom": row.get("Prénom", ""),
                "Motif": "entrant déjà présent dans le vivier",
            })
            continue

        new_row = {col: "" for col in colonnes_reference}

        nom = texte(row.get("Nom", ""))
        prenom = texte(row.get("Prénom", ""))
        nom_complet = f"{nom} {prenom}".strip()

        new_row.update({
            "Clé élève": key,
            "Nom": nom,
            "Prénom": prenom,
            "Nom complet": nom_complet,
            "Élèves": nom_complet,
            "Ancienne classe": "ENTRANT HORS PRONOTE",
            "Fichier source": "data/directives/entrants_sortants.csv",
            "Sexe": texte(row.get("Sexe", "")),
            "Né(e) le": texte(row.get("Date de naissance", "")),
            "Options ProNote": "",
            "Options 5e": texte(row.get("Options 5e", "")),
            "Classe imposée": texte(row.get("Classe demandée", "")),
            "Commentaire vivier": texte(row.get("Commentaire", "")),
            "Exclu du vivier": False,
            "Motif exclusion": "",
        })

        entrants_rows.append(new_row)

    entrants_df = pd.DataFrame(entrants_rows)
    ignores_df = pd.DataFrame(entrants_ignores)

    return entrants_df, ignores_df


def ajouter_colonnes_utiles(df: pd.DataFrame) -> pd.DataFrame:
    copy = df.copy()

    for col in [
        "Options 5e",
        "Classe imposée",
        "Classes interdites",
        "Commentaire vivier",
        "Exclu du vivier",
        "Motif exclusion",
    ]:
        if col not in copy.columns:
            copy[col] = ""

    # Par défaut, les options 5e reprennent les options ProNote.
    # Les scripts suivants pourront remplacer cette colonne à partir d'un fichier de choix 5e.
    mask_options_vides = copy["Options 5e"].map(texte) == ""
    if "Options ProNote" in copy.columns:
        copy.loc[mask_options_vides, "Options 5e"] = copy.loc[mask_options_vides, "Options ProNote"]

    return copy


def appliquer_choix_options_cible(vivier: pd.DataFrame, choix: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Applique les choix d'options cible au vivier.

    Priorité :
    - Options cible remplace Options 5e si renseigné.
    - Classe imposée remplace Classe imposée si renseigné.
    - Classes interdites remplace Classes interdites si renseigné.
    - Commentaire est ajouté à Commentaire vivier.
    """
    df = vivier.copy()

    if choix.empty:
        return df, pd.DataFrame(columns=[
            "Clé élève", "Nom", "Prénom", "Options cible",
            "Classe imposée", "Classes interdites", "Commentaire",
            "Motif",
        ])

    for col in ["Options 5e", "Classe imposée", "Classes interdites", "Commentaire vivier"]:
        if col not in df.columns:
            df[col] = ""

    choix_index = choix.set_index("Clé élève", drop=False)
    cles_vivier = set(df["Clé élève"].astype(str))

    non_rapproches: list[dict[str, object]] = []

    for _, choix_row in choix.iterrows():
        key = str(choix_row["Clé élève"])

        if key not in cles_vivier:
            rec = choix_row.to_dict()
            rec["Motif"] = "élève absent du vivier"
            non_rapproches.append(rec)
            continue

        mask = df["Clé élève"].astype(str) == key

        options = texte(choix_row.get("Options cible", ""))
        classe_imposee = texte(choix_row.get("Classe imposée", ""))
        classes_interdites = texte(choix_row.get("Classes interdites", ""))
        commentaire = texte(choix_row.get("Commentaire", ""))

        if options:
            df.loc[mask, "Options 5e"] = options

        if classe_imposee:
            df.loc[mask, "Classe imposée"] = classe_imposee

        if classes_interdites:
            df.loc[mask, "Classes interdites"] = classes_interdites

        if commentaire:
            df.loc[mask, "Commentaire vivier"] = df.loc[mask, "Commentaire vivier"].map(
                lambda existing: joindre_liste([existing, commentaire], sep=" | ")
            )

    non_rapproches_df = pd.DataFrame(non_rapproches)
    if non_rapproches_df.empty:
        non_rapproches_df = pd.DataFrame(columns=[
            "Clé élève", "Nom", "Prénom", "Options cible",
            "Classe imposée", "Classes interdites", "Commentaire",
            "Motif",
        ])

    return df, non_rapproches_df



def lire_contraintes_eleves() -> pd.DataFrame:
    """
    Lit les contraintes nominatives élèves.

    Fichier attendu :
    data/directives/contraintes_eleves.csv

    Colonnes :
    - Nom
    - Prénom
    - Classe imposée
    - Classes interdites
    - Priorité
    - Commentaire
    """
    if not FICHIER_CONTRAINTES_ELEVES.exists():
        return pd.DataFrame(columns=[
            "Nom", "Prénom", "Classe imposée",
            "Classes interdites", "Priorité", "Commentaire", "Clé élève",
        ])

    df = read_csv_semicolon(FICHIER_CONTRAINTES_ELEVES)

    for col in [
        "Nom", "Prénom", "Classe imposée",
        "Classes interdites", "Priorité", "Commentaire",
    ]:
        if col not in df.columns:
            df[col] = ""

    df["Clé élève"] = df.apply(lambda row: cle_eleve(row["Nom"], row["Prénom"]), axis=1)

    # On ignore les lignes sans nom/prénom.
    df = df[df["Clé élève"].map(texte) != ""].copy()

    # En cas de doublon, la dernière ligne l'emporte.
    df = df.drop_duplicates(subset=["Clé élève"], keep="last").reset_index(drop=True)

    return df


def appliquer_contraintes_eleves(vivier: pd.DataFrame, contraintes: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Applique les contraintes nominatives au vivier.

    Priorité :
    - Classe imposée remplace Classe imposée si renseignée.
    - Classes interdites complète Classes interdites si renseignée.
    - Commentaire est ajouté à Commentaire vivier.
    """
    df = vivier.copy()

    colonnes_non_rapproches = [
        "Clé élève", "Nom", "Prénom",
        "Classe imposée", "Classes interdites", "Priorité", "Commentaire", "Motif",
    ]

    if contraintes.empty:
        return df, pd.DataFrame(columns=colonnes_non_rapproches)

    for col in ["Classe imposée", "Classes interdites", "Commentaire vivier"]:
        if col not in df.columns:
            df[col] = ""

    cles_vivier = set(df["Clé élève"].astype(str))
    non_rapproches: list[dict[str, object]] = []

    for _, row in contraintes.iterrows():
        key = str(row["Clé élève"])

        if key not in cles_vivier:
            rec = row.to_dict()
            rec["Motif"] = "élève absent du vivier"
            non_rapproches.append(rec)
            continue

        mask = df["Clé élève"].astype(str) == key

        classe_imposee = texte(row.get("Classe imposée", ""))
        classes_interdites = texte(row.get("Classes interdites", ""))
        commentaire = texte(row.get("Commentaire", ""))

        if classe_imposee:
            df.loc[mask, "Classe imposée"] = classe_imposee

        if classes_interdites:
            df.loc[mask, "Classes interdites"] = df.loc[mask, "Classes interdites"].map(
                lambda existing: joindre_liste([existing, classes_interdites], sep="|")
            )

        if commentaire:
            df.loc[mask, "Commentaire vivier"] = df.loc[mask, "Commentaire vivier"].map(
                lambda existing: joindre_liste([existing, commentaire], sep=" | ")
            )

    non_rapproches_df = pd.DataFrame(non_rapproches)
    if non_rapproches_df.empty:
        non_rapproches_df = pd.DataFrame(columns=colonnes_non_rapproches)

    return df, non_rapproches_df


def produire_controle(vivier: pd.DataFrame, exclus: pd.DataFrame, entrants_ignores: pd.DataFrame) -> pd.DataFrame:
    lignes = [
        {"Indicateur": "Élèves à répartir", "Valeur": len(vivier)},
        {"Indicateur": "Élèves exclus du vivier", "Valeur": len(exclus)},
        {"Indicateur": "Entrants ignorés car déjà présents", "Valeur": len(entrants_ignores)},
        {"Indicateur": "Élèves distincts à répartir", "Valeur": vivier["Clé élève"].nunique() if not vivier.empty else 0},
        {"Indicateur": "Doublons restants dans le vivier", "Valeur": int(vivier.duplicated(subset=["Clé élève"], keep=False).sum()) if not vivier.empty else 0},
    ]

    if "Sexe" in vivier.columns and not vivier.empty:
        for sexe, count in vivier.groupby("Sexe", dropna=False).size().items():
            lignes.append({"Indicateur": f"Sexe {sexe}", "Valeur": int(count)})

    return pd.DataFrame(lignes)


def produire_rapport(vivier: pd.DataFrame, exclus: pd.DataFrame, controle: pd.DataFrame, entrants_ignores: pd.DataFrame) -> str:
    lignes: list[str] = []

    lignes.append("# Rapport préparation du vivier")
    lignes.append("")
    for _, row in controle.iterrows():
        lignes.append(f"- {row['Indicateur']} : {row['Valeur']}")

    lignes.append("")
    lignes.append("## Effectifs par origine")
    lignes.append("")
    if not vivier.empty and "Ancienne classe" in vivier.columns:
        for ancienne_classe, count in vivier.groupby("Ancienne classe", dropna=False).size().sort_index().items():
            lignes.append(f"- {ancienne_classe} : {count}")

    lignes.append("")
    lignes.append("## Élèves exclus")
    lignes.append("")
    if exclus.empty:
        lignes.append("Aucun élève exclu.")
    else:
        for _, row in exclus.sort_values(["Motif exclusion", "Nom complet"]).iterrows():
            lignes.append(
                f"- {row.get('Nom complet', '')} | {row.get('Ancienne classe', '')} | "
                f"{row.get('Motif exclusion', '')}"
            )

    if not entrants_ignores.empty:
        lignes.append("")
        lignes.append("## Entrants ignorés")
        lignes.append("")
        for _, row in entrants_ignores.iterrows():
            lignes.append(f"- {row['Nom']} {row['Prénom']} | {row['Motif']}")

    lignes.append("")
    return "\n".join(lignes)


def main() -> None:
    ensure_dir(BUILD)
    ensure_dir(LOGS)

    if not FICHIER_SOURCE.exists():
        raise SystemExit("Fichier build/02_classes_avec_moyennes.csv introuvable. Lancez d'abord scripts/02_calcul_moyennes.py.")

    base = read_csv_semicolon(FICHIER_SOURCE)
    directives = lire_entrants_sortants()

    base = ajouter_colonnes_utiles(base)
    marque = marquer_exclusions(base, directives)
    vivier, exclus = dedoublonner_actifs(marque)

    entrants_df, entrants_ignores = construire_entrants(
        directives=directives,
        colonnes_reference=list(vivier.columns),
        cles_deja_presentes=set(vivier["Clé élève"].astype(str)) if not vivier.empty else set(),
    )

    if not entrants_df.empty:
        vivier = pd.concat([vivier, entrants_df], ignore_index=True)

    vivier = ajouter_colonnes_utiles(vivier)

    choix_options = lire_choix_options_cible()
    vivier, choix_options_non_rapproches = appliquer_choix_options_cible(vivier, choix_options)

    contraintes_eleves = lire_contraintes_eleves()
    vivier, contraintes_eleves_non_rapproches = appliquer_contraintes_eleves(vivier, contraintes_eleves)

    # Tri final lisible.
    sort_cols = [col for col in ["Classe imposée", "Ancienne classe", "Nom", "Prénom"] if col in vivier.columns]
    if sort_cols:
        vivier = vivier.sort_values(sort_cols).reset_index(drop=True)

    controle = produire_controle(vivier, exclus, entrants_ignores)

    write_csv_semicolon(vivier, BUILD / "03_eleves_a_repartir.csv")
    write_csv_semicolon(exclus, BUILD / "03_eleves_exclus.csv")
    write_csv_semicolon(controle, BUILD / "03_controle_vivier.csv")
    write_csv_semicolon(entrants_ignores, BUILD / "03_entrants_ignores.csv")
    write_csv_semicolon(choix_options_non_rapproches, BUILD / "03_choix_options_non_rapproches.csv")
    write_csv_semicolon(contraintes_eleves_non_rapproches, BUILD / "03_contraintes_eleves_non_rapproches.csv")

    rapport = produire_rapport(vivier, exclus, controle, entrants_ignores)
    (LOGS / "03_rapport_vivier.md").write_text(rapport, encoding="utf-8")

    print("OK - Préparation du vivier terminée.")
    print(f"Élèves à répartir : {len(vivier)}")
    print(f"Élèves distincts à répartir : {vivier['Clé élève'].nunique() if not vivier.empty else 0}")
    print(f"Élèves exclus : {len(exclus)}")
    print(f"Doublons restants : {int(vivier.duplicated(subset=['Clé élève'], keep=False).sum()) if not vivier.empty else 0}")
    print("")
    print("Fichiers générés :")
    print(f"- {BUILD / '03_eleves_a_repartir.csv'}")
    print(f"- {BUILD / '03_eleves_exclus.csv'}")
    print(f"- {BUILD / '03_controle_vivier.csv'}")
    print(f"- {BUILD / '03_entrants_ignores.csv'}")
    print(f"- {BUILD / '03_choix_options_non_rapproches.csv'}")
    print(f"- {BUILD / '03_contraintes_eleves_non_rapproches.csv'}")
    print(f"- {LOGS / '03_rapport_vivier.md'}")


if __name__ == "__main__":
    main()
