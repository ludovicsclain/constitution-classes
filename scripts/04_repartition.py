from __future__ import annotations

import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib.io_csv import ensure_dir, read_csv_semicolon, write_csv_semicolon
from scripts.lib.normalisation import cle_simple, joindre_liste, split_liste, texte


BUILD = ROOT / "build"
DIRECTIVES = ROOT / "data" / "directives"
LOGS = ROOT / "logs"

FICHIER_VIVIER = BUILD / "03_eleves_a_repartir.csv"
FICHIER_CLASSES = DIRECTIVES / "classes_cibles.csv"
FICHIER_OPTIONS = DIRECTIVES / "options_par_classe.csv"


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
    if n is None or math.isnan(n):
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


# DETTE TECHNIQUE — Les fonctions items_options(), detecter_options(), charger_classes() et
# charger_options() sont dupliquées à l'identique dans 05_controles.py. Cette duplication est
# intentionnelle dans le palier stable actuel pour éviter un refactoring risqué sur des scripts
# critiques. À centraliser dans scripts/lib/ lors d'une campagne de refactoring ultérieure
# (voir ROADMAP : "Centralisation options / compatibilités").
def items_options(row: pd.Series) -> list[str]:
    valeurs = [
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
    """
    Détecte des options canoniques à partir des libellés ProNote.

    Important : on analyse les items séparément pour éviter les faux positifs
    dus à des concaténations du type 'ANGLAIS LV2|ALLEMAND LV1'.
    """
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

    # Déduplication stable.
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

        liste_classes = split_liste(row.get("Classes compatibles", ""))
        liste_classes = [c for c in liste_classes if c in classes]

        if not liste_classes:
            liste_classes = classes.copy()

        compat[cle_simple(option)] = liste_classes

    return compat


def classes_compatibles(row: pd.Series, classes: list[str], compat_options: dict[str, list[str]]) -> tuple[list[str], list[str], list[str]]:
    options = detecter_options(row)

    possibles = set(classes)
    motifs: list[str] = []

    for option in options:
        key = cle_simple(option)
        if key in compat_options:
            possibles &= set(compat_options[key])
            motifs.append(f"option {option}")

    classe_imposee = texte(row.get("Classe imposée", ""))
    if classe_imposee:
        possibles &= {classe_imposee}
        motifs.append(f"classe imposée {classe_imposee}")

    interdites = [c for c in split_liste(row.get("Classes interdites", "")) if c in classes]
    if interdites:
        possibles -= set(interdites)
        motifs.append(f"classes interdites {joindre_liste(interdites)}")

    return sorted(possibles, key=lambda c: classes.index(c)), options, motifs


def compter_suivi(row: pd.Series, mot: str) -> bool:
    zone = " | ".join([
        texte(row.get("Projet d'accompagnement", "")),
        texte(row.get("Commentaire vivier", "")),
        texte(row.get("Options 5e", "")),
    ])
    return mot in cle_simple(zone)


def choisir_classe(
    row: pd.Series,
    compatibles: list[str],
    classes: list[str],
    params: dict[str, dict[str, int]],
    affectations: dict[str, list[pd.Series]],
    sommes_base: dict[str, float],
    nb_base: dict[str, int],
    global_base: float | None,
    option_counts: dict[str, dict[str, int]],
    ancienne_counts: dict[str, dict[str, int]],
) -> tuple[str | None, float, str]:
    meilleure_classe: str | None = None
    meilleur_score: float | None = None
    meilleur_detail = ""

    sexe = sexe_code(row.get("Sexe", ""))
    moyenne_base = nombre(row.get("Moy. de base AN", ""))
    ancienne = texte(row.get("Ancienne classe", ""))
    options = detecter_options(row)

    for classe in compatibles:
        effectif = len(affectations[classe])
        if effectif >= params[classe]["effectif_max"]:
            continue

        score = 0.0
        details: list[str] = []

        # Priorité : atteindre les effectifs cibles sans les dépasser trop tôt.
        cible = params[classe]["effectif_cible"]
        if effectif >= cible:
            score += 100.0 + 20.0 * (effectif - cible + 1)
            details.append("au-dessus cible")
        else:
            score += effectif * 1.5

        # Équilibre filles / garçons.
        filles = sum(1 for r in affectations[classe] if est_feminin(r.get("Sexe", "")))
        garcons = sum(1 for r in affectations[classe] if est_masculin(r.get("Sexe", "")))

        if sexe == "F" and filles >= params[classe]["filles_max"]:
            score += 35.0
            details.append("filles max")
        if sexe == "M" and garcons >= params[classe]["garcons_max"]:
            score += 35.0
            details.append("garçons max")

        # Équilibre de niveau par moyenne de base.
        if global_base is not None and moyenne_base is not None:
            nouvelle_somme = sommes_base[classe] + moyenne_base
            nouveau_nb = nb_base[classe] + 1
            moyenne_proj = nouvelle_somme / nouveau_nb
            score += abs(moyenne_proj - global_base) * 4.0
            details.append(f"moy.base proj {moyenne_proj:.2f}")

        # Ne pas concentrer excessivement les options contraintes.
        for option in options:
            count_option = option_counts[classe].get(option, 0)
            score += count_option * 4.0

        # Brassage des anciennes classes.
        if ancienne:
            count_ancienne = ancienne_counts[classe].get(ancienne, 0)
            score += count_ancienne * 2.0
            if count_ancienne >= 6:
                score += 10.0
                details.append(f"noyau {ancienne}")

        # Répartir les suivis.
        suivi_score = 0
        for mot in ["PAP", "PAI", "PPRE", "ULIS"]:
            if compter_suivi(row, mot):
                suivi_score += sum(1 for r in affectations[classe] if compter_suivi(r, mot))
        score += suivi_score * 3.0

        # Tie-breaker déterministe selon l'ordre des classes.
        score += classes.index(classe) / 100.0

        if meilleur_score is None or score < meilleur_score:
            meilleur_score = score
            meilleure_classe = classe
            meilleur_detail = " ; ".join(details)

    if meilleure_classe is None:
        return None, 999999.0, "aucune classe compatible avec place disponible"

    return meilleure_classe, float(meilleur_score), meilleur_detail


def ordre_repartition(vivier: pd.DataFrame, classes: list[str], compat_options: dict[str, list[str]]) -> pd.DataFrame:
    df = vivier.copy()

    infos = df.apply(lambda row: classes_compatibles(row, classes, compat_options), axis=1)
    df["Classes compatibles"] = [joindre_liste(item[0]) for item in infos]
    df["Options détectées"] = [joindre_liste(item[1]) for item in infos]
    df["_nb_compatibles"] = [len(item[0]) for item in infos]
    df["_classe_imposee_bool"] = df["Classe imposée"].map(lambda v: 1 if texte(v) else 0)
    df["_moy_base_num"] = pd.to_numeric(df.get("Moy. de base AN", ""), errors="coerce")

    # On place d'abord les élèves les plus contraints.
    # À contrainte égale, on alterne plutôt depuis les niveaux extrêmes en plaçant d'abord les moyennes connues.
    df["_moy_abs_ecart"] = (df["_moy_base_num"] - df["_moy_base_num"].mean()).abs()

    return df.sort_values(
        by=[
            "_classe_imposee_bool",
            "_nb_compatibles",
            "_moy_abs_ecart",
            "Ancienne classe",
            "Nom",
            "Prénom",
        ],
        ascending=[False, True, False, True, True, True],
    ).reset_index(drop=True)


def produire_repartition() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, str]:
    classes, params = charger_classes()
    compat_options = charger_options(classes)
    vivier = read_csv_semicolon(FICHIER_VIVIER)

    if vivier.empty:
        raise SystemExit("Le vivier est vide.")

    ordered = ordre_repartition(vivier, classes, compat_options)

    base_values = pd.to_numeric(vivier.get("Moy. de base AN", ""), errors="coerce").dropna()
    global_base = float(base_values.mean()) if len(base_values) else None

    affectations: dict[str, list[pd.Series]] = {classe: [] for classe in classes}
    sommes_base: dict[str, float] = {classe: 0.0 for classe in classes}
    nb_base: dict[str, int] = {classe: 0 for classe in classes}
    option_counts: dict[str, dict[str, int]] = {classe: defaultdict(int) for classe in classes}
    ancienne_counts: dict[str, dict[str, int]] = {classe: defaultdict(int) for classe in classes}

    lignes_placees: list[dict[str, object]] = []
    lignes_non_placees: list[dict[str, object]] = []

    for _, row in ordered.iterrows():
        compatibles, options, motifs = classes_compatibles(row, classes, compat_options)

        if not compatibles:
            rec = row.to_dict()
            rec["Motif non placement"] = "aucune classe compatible"
            rec["Options détectées"] = joindre_liste(options)
            rec["Classes compatibles"] = ""
            lignes_non_placees.append(rec)
            continue

        classe, score, detail = choisir_classe(
            row=row,
            compatibles=compatibles,
            classes=classes,
            params=params,
            affectations=affectations,
            sommes_base=sommes_base,
            nb_base=nb_base,
            global_base=global_base,
            option_counts=option_counts,
            ancienne_counts=ancienne_counts,
        )

        if classe is None:
            rec = row.to_dict()
            rec["Motif non placement"] = detail
            rec["Options détectées"] = joindre_liste(options)
            rec["Classes compatibles"] = joindre_liste(compatibles)
            lignes_non_placees.append(rec)
            continue

        affectations[classe].append(row)

        moyenne_base = nombre(row.get("Moy. de base AN", ""))
        if moyenne_base is not None:
            sommes_base[classe] += moyenne_base
            nb_base[classe] += 1

        ancienne = texte(row.get("Ancienne classe", ""))
        if ancienne:
            ancienne_counts[classe][ancienne] += 1

        for option in options:
            option_counts[classe][option] += 1

        rec = row.to_dict()
        rec["Classe proposée"] = classe
        rec["Options détectées"] = joindre_liste(options)
        rec["Classes compatibles"] = joindre_liste(compatibles)
        rec["Score placement"] = round(score, 3)
        rec["Motif placement"] = joindre_liste(motifs + ([detail] if detail else []), sep=" | ")
        lignes_placees.append(rec)

    repartition = pd.DataFrame(lignes_placees)
    non_places = pd.DataFrame(lignes_non_placees)

    if not repartition.empty:
        repartition["_ordre_classe"] = repartition["Classe proposée"].map({c: i for i, c in enumerate(classes)})
        repartition = repartition.sort_values(["_ordre_classe", "Nom", "Prénom"]).drop(columns=["_ordre_classe"]).reset_index(drop=True)
        repartition["Rang dans classe"] = repartition.groupby("Classe proposée").cumcount() + 1

    controle = construire_controle_classes(repartition, classes, params)
    controle_options = construire_controle_options(repartition, classes)

    rapport = produire_rapport(repartition, non_places, controle, controle_options, classes, params, global_base)

    return repartition, non_places, controle, controle_options, rapport


def construire_controle_classes(repartition: pd.DataFrame, classes: list[str], params: dict[str, dict[str, int]]) -> pd.DataFrame:
    lignes: list[dict[str, object]] = []

    for classe in classes:
        dfc = repartition[repartition["Classe proposée"] == classe] if not repartition.empty else pd.DataFrame()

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
            "Garçons": garcons,
            "Sexe non renseigné": non_renseigne,
            "Moyenne AN": round(float(moy.mean()), 2) if moy.notna().any() else "",
            "Moy. de base AN": round(float(moy_base.mean()), 2) if moy_base.notna().any() else "",
            "PAP": int(dfc.apply(lambda r: compter_suivi(r, "PAP"), axis=1).sum()) if not dfc.empty else 0,
            "PAI": int(dfc.apply(lambda r: compter_suivi(r, "PAI"), axis=1).sum()) if not dfc.empty else 0,
            "PPRE": int(dfc.apply(lambda r: compter_suivi(r, "PPRE"), axis=1).sum()) if not dfc.empty else 0,
            "ULIS": int(dfc.apply(lambda r: compter_suivi(r, "ULIS"), axis=1).sum()) if not dfc.empty else 0,
        })

    return pd.DataFrame(lignes)


def construire_controle_options(repartition: pd.DataFrame, classes: list[str]) -> pd.DataFrame:
    options = sorted({
        option
        for value in repartition.get("Options détectées", pd.Series(dtype=str)).fillna("")
        for option in split_liste(value)
    })

    lignes: list[dict[str, object]] = []
    for option in options:
        row = {"Option": option}
        total = 0
        for classe in classes:
            dfc = repartition[repartition["Classe proposée"] == classe]
            count = int(dfc["Options détectées"].fillna("").map(lambda s: option in split_liste(s)).sum())
            row[classe] = count
            total += count
        row["Total"] = total
        lignes.append(row)

    return pd.DataFrame(lignes)


def produire_rapport(
    repartition: pd.DataFrame,
    non_places: pd.DataFrame,
    controle: pd.DataFrame,
    controle_options: pd.DataFrame,
    classes: list[str],
    params: dict[str, dict[str, int]],
    global_base: float | None,
) -> str:
    lignes: list[str] = []

    lignes.append("# Rapport première répartition automatique")
    lignes.append("")
    lignes.append(f"Élèves placés : {len(repartition)}")
    lignes.append(f"Élèves non placés : {len(non_places)}")
    lignes.append(f"Doublons dans la répartition : {int(repartition.duplicated(subset=['Clé élève'], keep=False).sum()) if not repartition.empty else 0}")
    if global_base is not None:
        lignes.append(f"Moyenne de base globale du vivier : {global_base:.2f}")
    lignes.append("")

    lignes.append("## Contrôle par classe")
    lignes.append("")
    for _, row in controle.iterrows():
        lignes.append(
            f"- {row['Classe']} : {row['Effectif']} élèves, "
            f"{row['Filles']} F / {row['Garçons']} M / {row['Sexe non renseigné']} NR, "
            f"moy. base {row['Moy. de base AN']}"
        )

    if not controle_options.empty:
        lignes.append("")
        lignes.append("## Contrôle des options détectées")
        lignes.append("")
        for _, row in controle_options.iterrows():
            details = []
            for classe in classes:
                details.append(f"{classe}={row.get(classe, 0)}")
            lignes.append(f"- {row['Option']} : total {row['Total']} | " + ", ".join(details))

    if not non_places.empty:
        lignes.append("")
        lignes.append("## Élèves non placés")
        lignes.append("")
        for _, row in non_places.iterrows():
            lignes.append(
                f"- {row.get('Nom complet', '')} | {row.get('Options détectées', '')} | {row.get('Motif non placement', '')}"
            )

    lignes.append("")
    lignes.append("## Remarque")
    lignes.append("")
    lignes.append(
        "Cette répartition est un brouillon algorithmique. Elle doit être contrôlée, puis ajustée manuellement "
        "à partir des informations pédagogiques, vie scolaire, infirmerie et ULIS."
    )
    lignes.append("")

    return "\n".join(lignes)


def main() -> None:
    ensure_dir(BUILD)
    ensure_dir(LOGS)

    if not FICHIER_VIVIER.exists():
        raise SystemExit("Fichier build/03_eleves_a_repartir.csv introuvable. Lancez d'abord scripts/03_prepare_vivier.py.")

    repartition, non_places, controle, controle_options, rapport = produire_repartition()

    write_csv_semicolon(repartition, BUILD / "04_repartition_brouillon.csv")
    write_csv_semicolon(non_places, BUILD / "04_eleves_non_places.csv")
    write_csv_semicolon(controle, BUILD / "04_controle_repartition.csv")
    write_csv_semicolon(controle_options, BUILD / "04_controle_options.csv")
    (LOGS / "04_rapport_repartition.md").write_text(rapport, encoding="utf-8")

    print("OK - Première répartition générée.")
    print(f"Élèves placés : {len(repartition)}")
    print(f"Élèves non placés : {len(non_places)}")
    print(f"Doublons : {int(repartition.duplicated(subset=['Clé élève'], keep=False).sum()) if not repartition.empty else 0}")
    print("")
    print("Fichiers générés :")
    print(f"- {BUILD / '04_repartition_brouillon.csv'}")
    print(f"- {BUILD / '04_eleves_non_places.csv'}")
    print(f"- {BUILD / '04_controle_repartition.csv'}")
    print(f"- {BUILD / '04_controle_options.csv'}")
    print(f"- {LOGS / '04_rapport_repartition.md'}")


if __name__ == "__main__":
    main()
