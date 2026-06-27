from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib.io_csv import ensure_dir, read_csv_semicolon, write_csv_semicolon
from scripts.lib.normalisation import cle_eleve, cle_simple, joindre_liste, split_liste, texte


BUILD = ROOT / "build"
DIRECTIVES = ROOT / "data" / "directives"
LOGS = ROOT / "logs"

FICHIER_VIVIER = BUILD / "03_eleves_a_repartir.csv"
FICHIER_CLASSES = DIRECTIVES / "classes_cibles.csv"
FICHIER_OPTIONS = DIRECTIVES / "options_par_classe.csv"
FICHIER_SEPARER = DIRECTIVES / "eleves_a_separer.csv"
FICHIER_REGROUPER = DIRECTIVES / "eleves_a_regrouper.csv"
FICHIER_ULIS = DIRECTIVES / "ulis_notifies.csv"


def nombre(value: object) -> float | None:
    s = texte(value).replace(",", ".")
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def entier(value: object, default: int = 0) -> int:
    n = nombre(value)
    if n is None:
        return default
    return int(n)


def sexe_code(value: object) -> str:
    k = cle_simple(value)
    if k.startswith("F"):
        return "F"
    if k.startswith("M"):
        return "M"
    return ""


def est_feminin(value: object) -> bool:
    return sexe_code(value) == "F"


def est_masculin(value: object) -> bool:
    return sexe_code(value) == "M"


def compter_suivi(row: pd.Series, mot: str) -> bool:
    zone = " | ".join([
        texte(row.get("Projet d'accompagnement", "")),
        texte(row.get("Commentaire vivier", "")),
        texte(row.get("Commentaire", "")),
        texte(row.get("Options 5e", "")),
    ])
    return mot in cle_simple(zone)


# DETTE TECHNIQUE — Les fonctions items_options(), detecter_options(), charger_classes() et
# charger_options() sont dupliquées depuis 04_repartition.py. Cette duplication est intentionnelle
# dans le palier stable actuel. À centraliser dans scripts/lib/ lors d'une campagne de refactoring
# ultérieure (voir ROADMAP : "Centralisation options / compatibilités").
# Note : charger_classes() ici est identique à la version de 04_repartition.py ; la divergence
# sur effectif_max == 0 signalée initialement n'est pas présente dans la version stabilisée.
def items_options(row: pd.Series) -> list[str]:
    valeurs = [
        row.get("Options détectées", ""),
        row.get("Options 5e", ""),
        row.get("Options ProNote", ""),
        row.get("Option 1", ""),
        row.get("Option 2", ""),
        row.get("Option 3", ""),
    ]

    items: list[str] = []
    for valeur in valeurs:
        s = texte(valeur)
        if not s:
            continue
        for item in re.split(r"[|;/,]+", s):
            item = texte(item)
            if item:
                items.append(item)
    return items


def detecter_options(row: pd.Series) -> list[str]:
    options: list[str] = []

    for item in items_options(row):
        k = cle_simple(item)

        if "FOOTBALL" in k:
            options.append("FOOTBALL")

        if ("ALLEMAND" in k or "ALLD" in k) and ("LV1" in k or "BILANGUE" in k):
            options.append("LV1 ALLEMAND")

        if ("ESPAGNOL" in k or "ESP" in k) and ("LV1" in k or "BILANGUE" in k):
            options.append("LV1 ESPAGNOL")

        if ("ALLEMAND" in k or "ALLD" in k) and "LV2" in k:
            options.append("LV2 ALLEMAND")

        if ("ESPAGNOL" in k or "ESP" in k) and "LV2" in k:
            options.append("LV2 ESPAGNOL")

        if "LLC" in k and "ANGLAIS" in k:
            options.append("LLC ANGLAIS")

        if "LLC" in k and ("ESPAGNOL" in k or "ESP" in k):
            options.append("LLC ESPAGNOL")

        if "LLC" in k and "CREOLE" in k:
            options.append("LLC CREOLE")

        if "LATIN" in k or k == "LCA" or k.startswith("LCA"):
            options.append("LCA LATIN")

    return list(dict.fromkeys(options))


def charger_classes() -> tuple[list[str], dict[str, dict[str, int]]]:
    df = read_csv_semicolon(FICHIER_CLASSES)

    classes: list[str] = []
    params: dict[str, dict[str, int]] = {}

    for _, row in df.iterrows():
        classe = texte(row.get("Classe", ""))
        if not classe:
            continue

        classes.append(classe)
        params[classe] = {
            "effectif_cible": entier(row.get("Effectif cible", 0), 0),
            "effectif_max": entier(row.get("Effectif max", 0), 0),
            "filles_min": entier(row.get("Filles min", 0), 0),
            "filles_max": entier(row.get("Filles max", 999), 999),
            "garcons_min": entier(row.get("Garçons min", 0), 0),
            "garcons_max": entier(row.get("Garçons max", 999), 999),
        }

        if params[classe]["effectif_max"] == 0:
            params[classe]["effectif_max"] = params[classe]["effectif_cible"]

    return classes, params


def charger_options(classes: list[str]) -> dict[str, list[str]]:
    df = read_csv_semicolon(FICHIER_OPTIONS)
    compat: dict[str, list[str]] = {}

    for _, row in df.iterrows():
        option = texte(row.get("Option", ""))
        if not option:
            continue

        compatibles = [c for c in split_liste(row.get("Classes compatibles", "")) if c in classes]
        if not compatibles:
            compatibles = classes.copy()

        compat[cle_simple(option)] = compatibles

    return compat


def trouver_colonne_classe(df: pd.DataFrame) -> str:
    for col in ["Classe proposée", "Nouvelle classe", "Classe"]:
        if col in df.columns:
            return col
    raise ValueError("Aucune colonne de classe trouvée. Colonnes attendues : Classe proposée, Nouvelle classe ou Classe.")


def assurer_cle_eleve(df: pd.DataFrame) -> pd.DataFrame:
    copy = df.copy()

    if "Clé élève" not in copy.columns:
        copy["Clé élève"] = ""

    if "Nom" not in copy.columns:
        copy["Nom"] = ""
    if "Prénom" not in copy.columns:
        copy["Prénom"] = ""

    mask_vide = copy["Clé élève"].map(texte) == ""
    copy.loc[mask_vide, "Clé élève"] = copy.loc[mask_vide].apply(
        lambda row: cle_eleve(row.get("Nom", ""), row.get("Prénom", "")),
        axis=1,
    )

    if "Nom complet" not in copy.columns:
        copy["Nom complet"] = copy.apply(
            lambda row: f"{texte(row.get('Nom', ''))} {texte(row.get('Prénom', ''))}".strip(),
            axis=1,
        )

    return copy


def ajouter_probleme(
    problemes: list[dict[str, object]],
    gravite: str,
    type_: str,
    row: pd.Series | None = None,
    classe: str = "",
    detail: str = "",
) -> None:
    problemes.append({
        "Gravité": gravite,
        "Type": type_,
        "Clé élève": "" if row is None else row.get("Clé élève", ""),
        "Élève": "" if row is None else row.get("Nom complet", ""),
        "Classe": classe,
        "Détail": detail,
    })


def charger_paires(path: Path, type_contrainte: str) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame(columns=[
            "Clé 1", "Clé 2", "Nom 1", "Prénom 1", "Nom 2", "Prénom 2",
            "Contrainte", "Commentaire", "Type"
        ])

    df = read_csv_semicolon(path)

    for col in ["Nom 1", "Prénom 1", "Nom 2", "Prénom 2", "Contrainte", "Commentaire"]:
        if col not in df.columns:
            df[col] = ""

    df["Clé 1"] = df.apply(lambda row: cle_eleve(row["Nom 1"], row["Prénom 1"]), axis=1)
    df["Clé 2"] = df.apply(lambda row: cle_eleve(row["Nom 2"], row["Prénom 2"]), axis=1)
    df["Type"] = type_contrainte

    return df


def charger_ulis() -> pd.DataFrame:
    if not FICHIER_ULIS.exists():
        return pd.DataFrame(columns=["Clé élève", "Nom", "Prénom", "Classe préconisée", "Dispositif", "Commentaire"])

    df = read_csv_semicolon(FICHIER_ULIS)

    for col in ["Nom", "Prénom", "Classe préconisée", "Dispositif", "Commentaire"]:
        if col not in df.columns:
            df[col] = ""

    df["Clé élève"] = df.apply(lambda row: cle_eleve(row["Nom"], row["Prénom"]), axis=1)
    return df


def construire_controle_classes(repartition: pd.DataFrame, classe_col: str, classes: list[str], params: dict[str, dict[str, int]]) -> pd.DataFrame:
    lignes: list[dict[str, object]] = []

    for classe in classes:
        dfc = repartition[repartition[classe_col] == classe]

        moy = pd.to_numeric(dfc.get("Moyenne AN", ""), errors="coerce")
        moy_base = pd.to_numeric(dfc.get("Moy. de base AN", ""), errors="coerce")

        filles = int(dfc["Sexe"].map(est_feminin).sum()) if "Sexe" in dfc.columns else 0
        garcons = int(dfc["Sexe"].map(est_masculin).sum()) if "Sexe" in dfc.columns else 0
        non_renseigne = int(len(dfc) - filles - garcons)

        lignes.append({
            "Classe": classe,
            "Effectif": len(dfc),
            "Effectif cible": params[classe]["effectif_cible"],
            "Effectif max": params[classe]["effectif_max"],
            "Filles": filles,
            "Filles min": params[classe]["filles_min"],
            "Filles max": params[classe]["filles_max"],
            "Garçons": garcons,
            "Garçons min": params[classe]["garcons_min"],
            "Garçons max": params[classe]["garcons_max"],
            "Sexe non renseigné": non_renseigne,
            "Moyenne AN": round(float(moy.mean()), 2) if moy.notna().any() else "",
            "Moy. de base AN": round(float(moy_base.mean()), 2) if moy_base.notna().any() else "",
            "PAP": int(dfc.apply(lambda r: compter_suivi(r, "PAP"), axis=1).sum()) if not dfc.empty else 0,
            "PAI": int(dfc.apply(lambda r: compter_suivi(r, "PAI"), axis=1).sum()) if not dfc.empty else 0,
            "PPRE": int(dfc.apply(lambda r: compter_suivi(r, "PPRE"), axis=1).sum()) if not dfc.empty else 0,
            "ULIS": int(dfc.apply(lambda r: compter_suivi(r, "ULIS"), axis=1).sum()) if not dfc.empty else 0,
        })

    return pd.DataFrame(lignes)


def construire_controle_options(repartition: pd.DataFrame, classe_col: str, classes: list[str]) -> pd.DataFrame:
    detected = repartition.apply(detecter_options, axis=1)
    options = sorted({opt for opts in detected for opt in opts})

    lignes: list[dict[str, object]] = []

    for option in options:
        row = {"Option": option}
        total = 0

        for classe in classes:
            dfc = repartition[repartition[classe_col] == classe]
            count = int(dfc.apply(lambda r: option in detecter_options(r), axis=1).sum()) if not dfc.empty else 0
            row[classe] = count
            total += count

        row["Total"] = total
        lignes.append(row)

    return pd.DataFrame(lignes)


def controler(repartition_path: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, str]:
    if not repartition_path.exists():
        raise SystemExit(f"Fichier de répartition introuvable : {repartition_path}")

    if not FICHIER_VIVIER.exists():
        raise SystemExit("Fichier build/03_eleves_a_repartir.csv introuvable.")

    classes, params = charger_classes()
    compat_options = charger_options(classes)

    vivier = assurer_cle_eleve(read_csv_semicolon(FICHIER_VIVIER))
    repartition = assurer_cle_eleve(read_csv_semicolon(repartition_path))
    classe_col = trouver_colonne_classe(repartition)

    problemes: list[dict[str, object]] = []

    cles_vivier = set(vivier["Clé élève"].astype(str))
    cles_repartition = set(repartition["Clé élève"].astype(str))

    # Doublons dans la répartition.
    doublons = repartition[repartition.duplicated(subset=["Clé élève"], keep=False)]
    for _, row in doublons.iterrows():
        ajouter_probleme(
            problemes,
            "ERREUR",
            "Doublon",
            row,
            classe=texte(row.get(classe_col, "")),
            detail="Élève présent plusieurs fois dans la répartition.",
        )

    # Élèves manquants / inconnus.
    for key in sorted(cles_vivier - cles_repartition):
        row = vivier[vivier["Clé élève"].astype(str) == key].iloc[0]
        ajouter_probleme(
            problemes,
            "ERREUR",
            "Élève du vivier non placé",
            row,
            detail="Élève attendu dans le vivier mais absent de la répartition.",
        )

    for key in sorted(cles_repartition - cles_vivier):
        row = repartition[repartition["Clé élève"].astype(str) == key].iloc[0]
        ajouter_probleme(
            problemes,
            "ALERTE",
            "Élève hors vivier",
            row,
            classe=texte(row.get(classe_col, "")),
            detail="Élève placé mais absent du vivier de référence.",
        )

    # Classes inconnues.
    for _, row in repartition.iterrows():
        classe = texte(row.get(classe_col, ""))
        if classe not in classes:
            ajouter_probleme(
                problemes,
                "ERREUR",
                "Classe inconnue",
                row,
                classe=classe,
                detail=f"Classe non déclarée dans classes_cibles.csv : {classe}",
            )

    # Effectifs et sexes.
    controle_classes = construire_controle_classes(repartition, classe_col, classes, params)

    for _, row in controle_classes.iterrows():
        classe = row["Classe"]
        effectif = int(row["Effectif"])
        cible = int(row["Effectif cible"])
        max_ = int(row["Effectif max"])
        filles = int(row["Filles"])
        garcons = int(row["Garçons"])

        if effectif > max_:
            ajouter_probleme(problemes, "ERREUR", "Effectif maximum dépassé", None, classe, f"{effectif} > {max_}")

        if effectif != cible:
            ajouter_probleme(problemes, "ALERTE", "Effectif différent de la cible", None, classe, f"{effectif} au lieu de {cible}")

        if filles < int(row["Filles min"]) or filles > int(row["Filles max"]):
            ajouter_probleme(problemes, "ALERTE", "Équilibre filles hors cible", None, classe, f"{filles} filles")

        if garcons < int(row["Garçons min"]) or garcons > int(row["Garçons max"]):
            ajouter_probleme(problemes, "ALERTE", "Équilibre garçons hors cible", None, classe, f"{garcons} garçons")

    # Compatibilités options, classes imposées et interdites.
    for _, row in repartition.iterrows():
        classe = texte(row.get(classe_col, ""))

        if classe not in classes:
            continue

        for option in detecter_options(row):
            key = cle_simple(option)
            if key in compat_options and classe not in compat_options[key]:
                ajouter_probleme(
                    problemes,
                    "ERREUR",
                    "Option incompatible",
                    row,
                    classe,
                    f"{option} incompatible avec {classe}. Classes compatibles : {joindre_liste(compat_options[key])}",
                )

        classe_imposee = texte(row.get("Classe imposée", ""))
        if classe_imposee and classe != classe_imposee:
            ajouter_probleme(
                problemes,
                "ERREUR",
                "Classe imposée non respectée",
                row,
                classe,
                f"Classe imposée : {classe_imposee}",
            )

        interdites = [c for c in split_liste(row.get("Classes interdites", "")) if c]
        if classe in interdites:
            ajouter_probleme(
                problemes,
                "ERREUR",
                "Classe interdite utilisée",
                row,
                classe,
                f"Classes interdites : {joindre_liste(interdites)}",
            )

    # Élèves à séparer.
    paires_separer = charger_paires(FICHIER_SEPARER, "séparer")
    classe_par_cle = {
        str(row["Clé élève"]): texte(row.get(classe_col, ""))
        for _, row in repartition.iterrows()
    }

    for _, row in paires_separer.iterrows():
        c1 = str(row["Clé 1"])
        c2 = str(row["Clé 2"])
        if not c1 or not c2:
            continue

        if c1 in classe_par_cle and c2 in classe_par_cle and classe_par_cle[c1] == classe_par_cle[c2]:
            ajouter_probleme(
                problemes,
                "ERREUR",
                "Élèves à séparer dans la même classe",
                None,
                classe_par_cle[c1],
                f"{row['Nom 1']} {row['Prénom 1']} / {row['Nom 2']} {row['Prénom 2']}",
            )

    # Élèves à regrouper.
    paires_regrouper = charger_paires(FICHIER_REGROUPER, "regrouper")

    for _, row in paires_regrouper.iterrows():
        c1 = str(row["Clé 1"])
        c2 = str(row["Clé 2"])
        if not c1 or not c2:
            continue

        if c1 in classe_par_cle and c2 in classe_par_cle and classe_par_cle[c1] != classe_par_cle[c2]:
            ajouter_probleme(
                problemes,
                "ALERTE",
                "Élèves à regrouper séparés",
                None,
                "",
                f"{row['Nom 1']} {row['Prénom 1']} en {classe_par_cle[c1]} / {row['Nom 2']} {row['Prénom 2']} en {classe_par_cle[c2]}",
            )

    # ULIS / notifiés.
    ulis = charger_ulis()
    for _, row in ulis.iterrows():
        key = str(row["Clé élève"])
        classe_preconisee = texte(row.get("Classe préconisée", ""))

        if not key or not classe_preconisee:
            continue

        if key in classe_par_cle and classe_par_cle[key] != classe_preconisee:
            ajouter_probleme(
                problemes,
                "ALERTE",
                "Préconisation ULIS/notifié non respectée",
                None,
                classe_par_cle[key],
                f"{row['Nom']} {row['Prénom']} : préconisé {classe_preconisee}",
            )

    controle_options = construire_controle_options(repartition, classe_col, classes)

    problemes_df = pd.DataFrame(problemes)
    if problemes_df.empty:
        problemes_df = pd.DataFrame(columns=["Gravité", "Type", "Clé élève", "Élève", "Classe", "Détail"])

    nb_erreurs = int((problemes_df["Gravité"] == "ERREUR").sum())
    nb_alertes = int((problemes_df["Gravité"] == "ALERTE").sum())

    controle_general = pd.DataFrame([
        {"Indicateur": "Fichier contrôlé", "Valeur": str(repartition_path)},
        {"Indicateur": "Élèves dans le vivier", "Valeur": len(vivier)},
        {"Indicateur": "Élèves dans la répartition", "Valeur": len(repartition)},
        {"Indicateur": "Élèves distincts dans la répartition", "Valeur": repartition["Clé élève"].nunique()},
        {"Indicateur": "Erreurs", "Valeur": nb_erreurs},
        {"Indicateur": "Alertes", "Valeur": nb_alertes},
        {"Indicateur": "Classes déclarées", "Valeur": len(classes)},
    ])

    rapport = produire_rapport(controle_general, controle_classes, controle_options, problemes_df)

    return controle_general, controle_classes, controle_options, problemes_df, rapport


def produire_rapport(
    controle_general: pd.DataFrame,
    controle_classes: pd.DataFrame,
    controle_options: pd.DataFrame,
    problemes: pd.DataFrame,
) -> str:
    lignes: list[str] = []

    lignes.append("# Rapport de contrôle final")
    lignes.append("")

    for _, row in controle_general.iterrows():
        lignes.append(f"- {row['Indicateur']} : {row['Valeur']}")

    lignes.append("")
    lignes.append("## Contrôle par classe")
    lignes.append("")
    for _, row in controle_classes.iterrows():
        lignes.append(
            f"- {row['Classe']} : {row['Effectif']} élèves, "
            f"{row['Filles']} F / {row['Garçons']} M / {row['Sexe non renseigné']} NR, "
            f"moy. base {row['Moy. de base AN']}, "
            f"PAP {row['PAP']}, PAI {row['PAI']}, PPRE {row['PPRE']}, ULIS {row['ULIS']}"
        )

    lignes.append("")
    lignes.append("## Contrôle des options")
    lignes.append("")
    if controle_options.empty:
        lignes.append("Aucune option détectée.")
    else:
        for _, row in controle_options.iterrows():
            details = []
            for col in controle_options.columns:
                if col not in {"Option", "Total"}:
                    details.append(f"{col}={row[col]}")
            lignes.append(f"- {row['Option']} : total {row['Total']} | " + ", ".join(details))

    lignes.append("")
    lignes.append("## Erreurs et alertes")
    lignes.append("")
    if problemes.empty:
        lignes.append("Aucune erreur ni alerte.")
    else:
        for _, row in problemes.sort_values(["Gravité", "Type", "Classe", "Élève"]).iterrows():
            lignes.append(
                f"- [{row['Gravité']}] {row['Type']} | "
                f"{row['Élève']} | {row['Classe']} | {row['Détail']}"
            )

    lignes.append("")
    return "\n".join(lignes)


def main() -> None:
    parser = argparse.ArgumentParser(description="Contrôle une répartition de classes.")
    parser.add_argument(
        "repartition",
        nargs="?",
        default=str(BUILD / "04_repartition_brouillon.csv"),
        help="CSV de répartition à contrôler. Défaut : build/04_repartition_brouillon.csv",
    )
    args = parser.parse_args()

    ensure_dir(BUILD)
    ensure_dir(LOGS)

    repartition_path = Path(args.repartition)
    if not repartition_path.is_absolute():
        repartition_path = ROOT / repartition_path

    controle_general, controle_classes, controle_options, problemes, rapport = controler(repartition_path)

    write_csv_semicolon(controle_general, BUILD / "05_controle_general.csv")
    write_csv_semicolon(controle_classes, BUILD / "05_controle_classes.csv")
    write_csv_semicolon(controle_options, BUILD / "05_controle_options.csv")
    write_csv_semicolon(problemes, BUILD / "05_erreurs_alertes.csv")
    (LOGS / "05_rapport_controle.md").write_text(rapport, encoding="utf-8")

    nb_erreurs = int(controle_general.loc[controle_general["Indicateur"] == "Erreurs", "Valeur"].iloc[0])
    nb_alertes = int(controle_general.loc[controle_general["Indicateur"] == "Alertes", "Valeur"].iloc[0])

    print("OK - Contrôle terminé.")
    print(f"Erreurs : {nb_erreurs}")
    print(f"Alertes : {nb_alertes}")
    print("")
    print("Fichiers générés :")
    print(f"- {BUILD / '05_controle_general.csv'}")
    print(f"- {BUILD / '05_controle_classes.csv'}")
    print(f"- {BUILD / '05_controle_options.csv'}")
    print(f"- {BUILD / '05_erreurs_alertes.csv'}")
    print(f"- {LOGS / '05_rapport_controle.md'}")


if __name__ == "__main__":
    main()
