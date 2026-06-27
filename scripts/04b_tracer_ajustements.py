from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib.io_csv import ensure_dir, read_csv_semicolon, write_csv_semicolon
from scripts.lib.normalisation import cle_simple, texte


BUILD = ROOT / "build"
LOGS = ROOT / "logs"
IMPORTS = ROOT / "data" / "imports"
DIRECTIVES = ROOT / "data" / "directives"

FICHIER_REPARTITION = BUILD / "04_repartition_brouillon.csv"
FICHIER_CLASSES = DIRECTIVES / "classes_cibles.csv"
FICHIER_AJUSTEMENTS = IMPORTS / "ajustements_manuels.csv"

SORTIE_AUTO_INITIALE = BUILD / "04b_repartition_automatique_initiale.csv"
SORTIE_APPLIQUEE = BUILD / "04b_repartition_apres_ajustements.csv"
SORTIE_DIFF = BUILD / "04b_diff_ajustements_manuels.csv"
SORTIE_CONTROLE = BUILD / "04b_controle_ajustements_manuels.csv"
RAPPORT = LOGS / "04b_rapport_ajustements_manuels.md"


COLONNES_AJUSTEMENTS = [
    "Nom",
    "Prénom",
    "Nom complet",
    "Classe automatique attendue",
    "Classe demandée",
    "Motif",
    "Auteur",
    "Actif",
    "Commentaire",
]


COLONNES_CLASSES_CANDIDATES = [
    "Classe proposée",
    "Classe attribuée",
    "Classe affectée",
    "Classe cible",
    "Classe finale",
    "Nouvelle classe",
    "Classe",
]


def est_actif(value: object) -> bool:
    key = cle_simple(value)

    if not key:
        return True

    return key not in {"NON", "N", "NO", "FALSE", "FAUX", "0"}


def garantir_fichier_ajustements() -> None:
    ensure_dir(IMPORTS)

    if FICHIER_AJUSTEMENTS.exists():
        return

    df = pd.DataFrame(columns=COLONNES_AJUSTEMENTS)
    write_csv_semicolon(df, FICHIER_AJUSTEMENTS)


def lire_classes_connues() -> set[str]:
    if not FICHIER_CLASSES.exists():
        return set()

    df = read_csv_semicolon(FICHIER_CLASSES)

    if "Classe" not in df.columns:
        return set()

    return {
        texte(value)
        for value in df["Classe"].tolist()
        if texte(value)
    }


def trouver_colonne_classe(df: pd.DataFrame) -> str:
    for col in COLONNES_CLASSES_CANDIDATES:
        if col in df.columns:
            return col

    raise SystemExit(
        "Impossible d'identifier la colonne de classe dans build/04_repartition_brouillon.csv.\n"
        f"Colonnes testées : {', '.join(COLONNES_CLASSES_CANDIDATES)}"
    )


def valeur_nom_complet(row: pd.Series) -> str:
    nom_complet = texte(row.get("Nom complet", ""))

    if nom_complet:
        return nom_complet

    nom = texte(row.get("Nom", ""))
    prenom = texte(row.get("Prénom", row.get("Prenom", "")))

    if nom or prenom:
        return f"{nom} {prenom}".strip()

    eleve = texte(row.get("Élève", row.get("Eleve", "")))

    return eleve


def cle_ligne(row: pd.Series) -> str:
    nom = texte(row.get("Nom", ""))
    prenom = texte(row.get("Prénom", row.get("Prenom", "")))
    nom_complet = texte(row.get("Nom complet", ""))

    if nom or prenom:
        return f"{cle_simple(nom)}|{cle_simple(prenom)}"

    if nom_complet:
        return cle_simple(nom_complet)

    return cle_simple(valeur_nom_complet(row))


def ajouter_colonnes_trace(df: pd.DataFrame) -> pd.DataFrame:
    for col in [
        "Classe automatique initiale",
        "Ajustement manuel",
        "Motif ajustement",
        "Auteur ajustement",
        "Commentaire ajustement",
    ]:
        if col not in df.columns:
            df[col] = ""

    return df


def lire_ajustements_actifs() -> pd.DataFrame:
    garantir_fichier_ajustements()

    df = read_csv_semicolon(FICHIER_AJUSTEMENTS)

    for col in COLONNES_AJUSTEMENTS:
        if col not in df.columns:
            df[col] = ""

    df = df[COLONNES_AJUSTEMENTS].copy()

    # Cas normal : fichier présent mais vide, avec seulement l'en-tête.
    if df.empty:
        return pd.DataFrame(columns=COLONNES_AJUSTEMENTS)

    masque_actif = df["Actif"].map(est_actif).astype(bool)
    df = df.loc[masque_actif, COLONNES_AJUSTEMENTS].copy()

    if df.empty:
        return pd.DataFrame(columns=COLONNES_AJUSTEMENTS)

    masque_classe = df["Classe demandée"].map(texte) != ""
    df = df.loc[masque_classe, COLONNES_AJUSTEMENTS].copy()

    return df.reset_index(drop=True)


def produire_rapport(
    controles: pd.DataFrame,
    diff: pd.DataFrame,
    nb_lignes_repartition: int,
    nb_ajustements: int,
    nb_erreurs: int,
    nb_alertes: int,
    mode: str,
) -> str:
    lignes: list[str] = []

    lignes.append("# Rapport des ajustements manuels")
    lignes.append("")
    lignes.append(f"- Mode : {mode}")
    lignes.append(f"- Élèves dans la répartition : {nb_lignes_repartition}")
    lignes.append(f"- Ajustements actifs demandés : {nb_ajustements}")
    lignes.append(f"- Ajustements appliqués : {len(diff)}")
    lignes.append(f"- Erreurs : {nb_erreurs}")
    lignes.append(f"- Alertes : {nb_alertes}")
    lignes.append("")

    if nb_ajustements == 0:
        lignes.append("Aucun ajustement manuel actif. La répartition automatique est conservée.")
        lignes.append("")

    if not controles.empty:
        lignes.append("## Contrôle des ajustements")
        lignes.append("")
        for _, row in controles.iterrows():
            lignes.append(
                f"- [{row['Gravité']}] {row['Élève']} : {row['Détail']}"
                + (f" | Suggestion : {row['Suggestion']}" if texte(row.get("Suggestion", "")) else "")
            )
        lignes.append("")

    if not diff.empty:
        lignes.append("## Ajustements appliqués")
        lignes.append("")
        for _, row in diff.iterrows():
            lignes.append(
                f"- {row['Élève']} : {row['Classe automatique initiale']} → {row['Classe demandée']}"
                + (f" | Motif : {row['Motif']}" if texte(row.get("Motif", "")) else "")
            )
        lignes.append("")

    lignes.append("## Principe")
    lignes.append("")
    lignes.append(
        "Cette étape applique les modifications déclarées dans "
        "`data/imports/ajustements_manuels.csv`, sauvegarde la version automatique initiale, "
        "génère un diff, puis transmet la version ajustée aux contrôles finaux."
    )
    lignes.append("")

    return "\n".join(lignes)


def main() -> None:
    ensure_dir(BUILD)
    ensure_dir(LOGS)
    garantir_fichier_ajustements()

    if not FICHIER_REPARTITION.exists():
        raise SystemExit(
            f"Fichier introuvable : {FICHIER_REPARTITION}\n"
            "Lancez d'abord : python scripts/04_repartition.py"
        )

    repartition = read_csv_semicolon(FICHIER_REPARTITION).fillna("")
    classe_col = trouver_colonne_classe(repartition)

    # Sauvegarde systématique de la répartition automatique avant tout ajustement.
    write_csv_semicolon(repartition, SORTIE_AUTO_INITIALE)

    repartition = ajouter_colonnes_trace(repartition)
    classes_connues = lire_classes_connues()
    ajustements = lire_ajustements_actifs()

    controles: list[dict[str, object]] = []
    diff: list[dict[str, object]] = []

    def ajouter_controle(
        gravite: str,
        eleve: str,
        detail: str,
        suggestion: str = "",
    ) -> None:
        controles.append({
            "Gravité": gravite,
            "Élève": eleve,
            "Détail": detail,
            "Suggestion": suggestion,
        })

    index_par_cle: dict[str, list[int]] = {}

    for idx, row in repartition.iterrows():
        key = cle_ligne(row)
        if key:
            index_par_cle.setdefault(key, []).append(idx)

    # Premier passage : validation. Si erreur, on n'applique rien.
    validations: list[dict[str, object]] = []

    for _, adj in ajustements.iterrows():
        key = cle_ligne(adj)
        eleve = valeur_nom_complet(adj)
        cible = texte(adj.get("Classe demandée", ""))
        attendue = texte(adj.get("Classe automatique attendue", ""))

        if not key:
            ajouter_controle(
                "ERREUR",
                eleve or "[élève non renseigné]",
                "Impossible de construire une clé élève. Renseigner Nom+Prénom ou Nom complet.",
            )
            continue

        indices = index_par_cle.get(key, [])

        if len(indices) == 0:
            ajouter_controle(
                "ERREUR",
                eleve,
                "Élève introuvable dans la répartition automatique.",
                "Vérifier l'orthographe du nom/prénom ou utiliser la colonne Nom complet.",
            )
            continue

        if len(indices) > 1:
            ajouter_controle(
                "ERREUR",
                eleve,
                "Plusieurs lignes correspondent à cet élève dans la répartition.",
                "Ajouter une clé plus précise ou corriger les doublons.",
            )
            continue

        if classes_connues and cible not in classes_connues:
            ajouter_controle(
                "ERREUR",
                eleve,
                f"Classe demandée inconnue : {cible}.",
                "Corriger la classe demandée ou data/directives/classes_cibles.csv.",
            )
            continue

        idx = indices[0]
        classe_auto = texte(repartition.at[idx, classe_col])

        if attendue and attendue != classe_auto:
            ajouter_controle(
                "ERREUR",
                eleve,
                f"Classe automatique attendue différente : attendu {attendue}, actuel {classe_auto}.",
                "Mettre à jour l'ajustement manuel avant de l'appliquer.",
            )
            continue

        motif = texte(adj.get("Motif", ""))
        if not motif:
            ajouter_controle(
                "ALERTE",
                eleve,
                "Ajustement sans motif renseigné.",
                "Renseigner la colonne Motif pour conserver la justification.",
            )

        validations.append({
            "idx": idx,
            "eleve": eleve,
            "classe_auto": classe_auto,
            "classe_cible": cible,
            "motif": motif,
            "auteur": texte(adj.get("Auteur", "")),
            "commentaire": texte(adj.get("Commentaire", "")),
        })

    controles_df = pd.DataFrame(controles)
    if controles_df.empty:
        controles_df = pd.DataFrame(columns=["Gravité", "Élève", "Détail", "Suggestion"])

    nb_erreurs = int((controles_df["Gravité"] == "ERREUR").sum()) if not controles_df.empty else 0
    nb_alertes = int((controles_df["Gravité"] == "ALERTE").sum()) if not controles_df.empty else 0

    if nb_erreurs > 0:
        diff_df = pd.DataFrame(columns=[
            "Élève",
            "Classe automatique initiale",
            "Classe demandée",
            "Motif",
            "Auteur",
            "Commentaire",
        ])

        write_csv_semicolon(diff_df, SORTIE_DIFF)
        write_csv_semicolon(controles_df, SORTIE_CONTROLE)

        rapport = produire_rapport(
            controles=controles_df,
            diff=diff_df,
            nb_lignes_repartition=len(repartition),
            nb_ajustements=len(ajustements),
            nb_erreurs=nb_erreurs,
            nb_alertes=nb_alertes,
            mode="bloqué",
        )
        RAPPORT.write_text(rapport, encoding="utf-8")

        print("ERREUR - Ajustements manuels non appliqués.")
        print(f"Erreurs : {nb_erreurs}")
        print(f"Alertes : {nb_alertes}")
        print("")
        print("Fichiers générés :")
        print(f"- {SORTIE_AUTO_INITIALE}")
        print(f"- {SORTIE_DIFF}")
        print(f"- {SORTIE_CONTROLE}")
        print(f"- {RAPPORT}")

        raise SystemExit("Ajustements manuels bloquants : corrigez data/imports/ajustements_manuels.csv.")

    # Deuxième passage : application.
    for item in validations:
        idx = int(item["idx"])
        classe_auto = texte(item["classe_auto"])
        classe_cible = texte(item["classe_cible"])

        if classe_auto == classe_cible:
            ajouter_controle(
                "ALERTE",
                texte(item["eleve"]),
                f"Ajustement sans changement réel : l'élève est déjà en {classe_cible}.",
            )
            continue

        repartition.at[idx, "Classe automatique initiale"] = classe_auto
        repartition.at[idx, classe_col] = classe_cible
        repartition.at[idx, "Ajustement manuel"] = "oui"
        repartition.at[idx, "Motif ajustement"] = texte(item["motif"])
        repartition.at[idx, "Auteur ajustement"] = texte(item["auteur"])
        repartition.at[idx, "Commentaire ajustement"] = texte(item["commentaire"])

        diff.append({
            "Élève": texte(item["eleve"]),
            "Classe automatique initiale": classe_auto,
            "Classe demandée": classe_cible,
            "Motif": texte(item["motif"]),
            "Auteur": texte(item["auteur"]),
            "Commentaire": texte(item["commentaire"]),
        })

    controles_df = pd.DataFrame(controles)
    if controles_df.empty:
        controles_df = pd.DataFrame(columns=["Gravité", "Élève", "Détail", "Suggestion"])

    diff_df = pd.DataFrame(diff)
    if diff_df.empty:
        diff_df = pd.DataFrame(columns=[
            "Élève",
            "Classe automatique initiale",
            "Classe demandée",
            "Motif",
            "Auteur",
            "Commentaire",
        ])

    nb_erreurs = int((controles_df["Gravité"] == "ERREUR").sum()) if not controles_df.empty else 0
    nb_alertes = int((controles_df["Gravité"] == "ALERTE").sum()) if not controles_df.empty else 0

    write_csv_semicolon(repartition, SORTIE_APPLIQUEE)
    write_csv_semicolon(diff_df, SORTIE_DIFF)
    write_csv_semicolon(controles_df, SORTIE_CONTROLE)

    # Transmission aux étapes 05 et 06.
    write_csv_semicolon(repartition, FICHIER_REPARTITION)

    rapport = produire_rapport(
        controles=controles_df,
        diff=diff_df,
        nb_lignes_repartition=len(repartition),
        nb_ajustements=len(ajustements),
        nb_erreurs=nb_erreurs,
        nb_alertes=nb_alertes,
        mode="appliqué" if len(diff_df) else "aucun ajustement",
    )
    RAPPORT.write_text(rapport, encoding="utf-8")

    print("OK - Traçabilité des ajustements manuels terminée.")
    print(f"Ajustements actifs : {len(ajustements)}")
    print(f"Ajustements appliqués : {len(diff_df)}")
    print(f"Erreurs : {nb_erreurs}")
    print(f"Alertes : {nb_alertes}")
    print("")
    print("Fichiers générés :")
    print(f"- {SORTIE_AUTO_INITIALE}")
    print(f"- {SORTIE_APPLIQUEE}")
    print(f"- {SORTIE_DIFF}")
    print(f"- {SORTIE_CONTROLE}")
    print(f"- {RAPPORT}")


if __name__ == "__main__":
    main()
