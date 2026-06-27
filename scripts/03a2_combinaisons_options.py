from __future__ import annotations

import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib.io_csv import ensure_dir, read_csv_semicolon, write_csv_semicolon
from scripts.lib.normalisation import cle_simple, joindre_liste, split_liste, texte


BUILD = ROOT / "build"
LOGS = ROOT / "logs"
DIRECTIVES = ROOT / "data" / "directives"

FICHIER_VIVIER = BUILD / "03_eleves_a_repartir.csv"
FICHIER_CLASSES = DIRECTIVES / "classes_cibles.csv"
FICHIER_OPTIONS = DIRECTIVES / "options_par_classe.csv"

SORTIE_PROFILS = BUILD / "03a2_profils_options.csv"
SORTIE_PAIRES = BUILD / "03a2_paires_options.csv"
SORTIE_OPTIONS = BUILD / "03a2_options_capacites.csv"
RAPPORT = LOGS / "03a2_rapport_combinaisons_options.md"


def entier(value: object, default: int = 0) -> int:
    s = texte(value).replace(",", ".")
    if not s:
        return default
    try:
        return int(float(s))
    except ValueError:
        return default


def lire_classes() -> pd.DataFrame:
    if not FICHIER_CLASSES.exists():
        raise SystemExit(f"Fichier introuvable : {FICHIER_CLASSES}")

    df = read_csv_semicolon(FICHIER_CLASSES)

    for col in ["Classe", "Effectif cible", "Effectif max", "Commentaire"]:
        if col not in df.columns:
            df[col] = ""

    df["Classe"] = df["Classe"].map(texte)
    df = df[df["Classe"] != ""].copy()

    df["Effectif cible numérique"] = df["Effectif cible"].map(entier)
    df["Effectif max numérique"] = df["Effectif max"].map(entier)

    mask_max_vide = df["Effectif max numérique"] <= 0
    df.loc[mask_max_vide, "Effectif max numérique"] = df.loc[mask_max_vide, "Effectif cible numérique"]

    return df.reset_index(drop=True)


def lire_options() -> pd.DataFrame:
    if not FICHIER_OPTIONS.exists():
        raise SystemExit(f"Fichier introuvable : {FICHIER_OPTIONS}")

    df = read_csv_semicolon(FICHIER_OPTIONS)

    for col in ["Option", "Classes compatibles", "Barrette", "Contrainte", "Commentaire"]:
        if col not in df.columns:
            df[col] = ""

    df["Option"] = df["Option"].map(texte)
    df = df[df["Option"] != ""].copy()

    return df.reset_index(drop=True)


def classes_depuis_cellule(value: object, classes_connues: set[str]) -> set[str]:
    s = texte(value)

    if not s:
        return set()

    if cle_simple(s) in {"TOUTESCLASSES", "TOUTES", "ALL", "TOUS"}:
        return set(classes_connues)

    return {
        texte(item)
        for item in split_liste(s)
        if texte(item)
    }


def construire_regles_options(options_df: pd.DataFrame, classes_connues: set[str]) -> dict[str, dict[str, object]]:
    regles: dict[str, dict[str, object]] = {}

    for _, row in options_df.iterrows():
        option = texte(row.get("Option", ""))
        if not option:
            continue

        compatibles = classes_depuis_cellule(row.get("Classes compatibles", ""), classes_connues)

        regles[option] = {
            "classes": compatibles,
            "barrette": texte(row.get("Barrette", "")),
            "contrainte": texte(row.get("Contrainte", "")),
            "commentaire": texte(row.get("Commentaire", "")),
        }

    return regles


def nom_complet(row: pd.Series) -> str:
    if "Nom complet" in row.index and texte(row.get("Nom complet", "")):
        return texte(row.get("Nom complet", ""))

    nom = texte(row.get("Nom", ""))
    prenom = texte(row.get("Prénom", row.get("Prenom", "")))

    return f"{nom} {prenom}".strip()


def options_eleve(row: pd.Series) -> tuple[str, ...]:
    raw = texte(row.get("Options 5e", ""))

    options = [
        texte(option)
        for option in split_liste(raw)
        if texte(option)
    ]

    return tuple(sorted(set(options)))


def classes_possibles_pour_options(
    options: tuple[str, ...],
    classes_connues: set[str],
    regles: dict[str, dict[str, object]],
) -> set[str]:
    possibles = set(classes_connues)

    for option in options:
        if option not in regles:
            return set()

        possibles &= set(regles[option]["classes"])

    return possibles


def manques_par_classe(
    options: tuple[str, ...],
    classes_connues: set[str],
    regles: dict[str, dict[str, object]],
) -> dict[str, list[str]]:
    resultat: dict[str, list[str]] = {}

    for classe in sorted(classes_connues):
        manques = []

        for option in options:
            if option not in regles:
                manques.append(f"{option} [option absente de options_par_classe.csv]")
                continue

            compatibles = set(regles[option]["classes"])
            if classe not in compatibles:
                manques.append(option)

        resultat[classe] = manques

    return resultat


def suggestion_ajustement(
    options: tuple[str, ...],
    classes_connues: set[str],
    regles: dict[str, dict[str, object]],
    classes_possibles: set[str],
    effectif: int,
    capacite: int,
) -> tuple[str, str]:
    if not options:
        return "", ""

    if not classes_possibles:
        manques = manques_par_classe(options, classes_connues, regles)

        if not manques:
            return "Aucune classe compatible.", ""

        min_manques = min(len(v) for v in manques.values())
        classes_proches = {
            classe: opts
            for classe, opts in manques.items()
            if len(opts) == min_manques
        }

        if min_manques == 1:
            par_option: dict[str, list[str]] = defaultdict(list)
            for classe, opts in classes_proches.items():
                par_option[opts[0]].append(classe)

            suggestions = [
                f"ajouter {option} à {joindre_liste(classes)}"
                for option, classes in sorted(par_option.items())
            ]

            return (
                "Intersection vide.",
                "Ajustement minimal possible : " + " ; ".join(suggestions),
            )

        detail = []
        for classe, opts in sorted(classes_proches.items()):
            detail.append(f"{classe} manque {joindre_liste(opts)}")

        return (
            "Intersection vide.",
            "Classes les plus proches : " + " ; ".join(detail[:8]),
        )

    if effectif > capacite:
        return (
            f"Capacité insuffisante : {effectif} élèves pour {capacite} places maximum.",
            "Augmenter l'effectif max des classes compatibles ou ouvrir ce profil dans d'autres classes.",
        )

    if len(classes_possibles) == 1:
        classe = next(iter(classes_possibles))
        return (
            f"Profil très contraint : une seule classe possible ({classe}).",
            "Surveiller l'effectif et les arbitrages manuels pour cette classe.",
        )

    return "", ""


def produire_diagnostics() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, str]:
    ensure_dir(BUILD)
    ensure_dir(LOGS)

    if not FICHIER_VIVIER.exists():
        raise SystemExit(
            f"Fichier introuvable : {FICHIER_VIVIER}\n"
            "Lancez d'abord : python scripts/03_prepare_vivier.py puis python scripts/03a_normaliser_options.py"
        )

    vivier = read_csv_semicolon(FICHIER_VIVIER)
    classes_df = lire_classes()
    options_df = lire_options()

    classes_connues = set(classes_df["Classe"].map(texte))
    regles = construire_regles_options(options_df, classes_connues)

    max_par_classe = {
        texte(row["Classe"]): entier(row["Effectif max numérique"])
        for _, row in classes_df.iterrows()
    }

    profils_counter: Counter[tuple[str, ...]] = Counter()
    profils_exemples: dict[tuple[str, ...], list[str]] = defaultdict(list)

    options_counter: Counter[str] = Counter()
    paires_counter: Counter[tuple[str, str]] = Counter()
    paires_exemples: dict[tuple[str, str], list[str]] = defaultdict(list)

    for _, row in vivier.iterrows():
        eleve = nom_complet(row)
        options = options_eleve(row)

        profils_counter[options] += 1

        if len(profils_exemples[options]) < 8:
            profils_exemples[options].append(eleve)

        for option in options:
            options_counter[option] += 1

        for paire in combinations(options, 2):
            paire = tuple(sorted(paire))
            paires_counter[paire] += 1

            if len(paires_exemples[paire]) < 8:
                paires_exemples[paire].append(eleve)

    lignes_profils: list[dict[str, object]] = []

    for options, effectif in sorted(profils_counter.items(), key=lambda item: (-item[1], item[0])):
        classes_possibles = classes_possibles_pour_options(options, classes_connues, regles)
        capacite = sum(max_par_classe.get(classe, 0) for classe in classes_possibles)
        detail, suggestion = suggestion_ajustement(
            options=options,
            classes_connues=classes_connues,
            regles=regles,
            classes_possibles=classes_possibles,
            effectif=effectif,
            capacite=capacite,
        )

        if not classes_possibles and options:
            gravite = "ERREUR"
        elif effectif > capacite:
            gravite = "ERREUR"
        elif len(classes_possibles) == 1 and options:
            gravite = "ALERTE"
        else:
            gravite = "OK"

        manques = manques_par_classe(options, classes_connues, regles)
        manques_txt = " ; ".join(
            f"{classe}: {joindre_liste(opts)}"
            for classe, opts in manques.items()
            if opts
        )

        lignes_profils.append({
            "Gravité": gravite,
            "Effectif profil": effectif,
            "Options": joindre_liste(options),
            "Nombre options": len(options),
            "Classes compatibles": joindre_liste(sorted(classes_possibles)),
            "Nombre classes compatibles": len(classes_possibles),
            "Capacité max théorique": capacite,
            "Détail": detail,
            "Suggestion": suggestion,
            "Manques par classe": manques_txt,
            "Exemples élèves": joindre_liste(profils_exemples[options]),
        })

    lignes_paires: list[dict[str, object]] = []

    for paire, effectif in sorted(paires_counter.items(), key=lambda item: (-item[1], item[0])):
        classes_possibles = classes_possibles_pour_options(paire, classes_connues, regles)
        capacite = sum(max_par_classe.get(classe, 0) for classe in classes_possibles)

        if not classes_possibles:
            gravite = "ERREUR"
            detail = "Paire d'options sans classe commune."
        elif effectif > capacite:
            gravite = "ERREUR"
            detail = f"Capacité insuffisante : {effectif} élèves pour {capacite} places maximum."
        elif len(classes_possibles) == 1:
            gravite = "ALERTE"
            detail = "Paire très contrainte : une seule classe commune."
        else:
            gravite = "OK"
            detail = ""

        _, suggestion = suggestion_ajustement(
            options=paire,
            classes_connues=classes_connues,
            regles=regles,
            classes_possibles=classes_possibles,
            effectif=effectif,
            capacite=capacite,
        )

        lignes_paires.append({
            "Gravité": gravite,
            "Effectif paire": effectif,
            "Option 1": paire[0],
            "Option 2": paire[1],
            "Classes communes": joindre_liste(sorted(classes_possibles)),
            "Nombre classes communes": len(classes_possibles),
            "Capacité max théorique": capacite,
            "Détail": detail,
            "Suggestion": suggestion,
            "Exemples élèves": joindre_liste(paires_exemples[paire]),
        })

    lignes_options: list[dict[str, object]] = []

    toutes_options = sorted(set(regles.keys()) | set(options_counter.keys()))

    for option in toutes_options:
        effectif = options_counter[option]
        classes = set(regles.get(option, {}).get("classes", set()))
        capacite = sum(max_par_classe.get(classe, 0) for classe in classes)

        if effectif > 0 and not classes:
            gravite = "ERREUR"
            detail = "Option présente chez des élèves mais sans classe compatible."
        elif effectif > capacite:
            gravite = "ERREUR"
            detail = f"Capacité insuffisante : {effectif} élèves pour {capacite} places maximum."
        elif effectif > 0 and len(classes) == 1:
            gravite = "ALERTE"
            detail = "Option très contrainte : une seule classe compatible."
        else:
            gravite = "OK"
            detail = ""

        lignes_options.append({
            "Gravité": gravite,
            "Option": option,
            "Effectif option": effectif,
            "Classes compatibles": joindre_liste(sorted(classes)),
            "Nombre classes compatibles": len(classes),
            "Capacité max théorique": capacite,
            "Barrette": texte(regles.get(option, {}).get("barrette", "")),
            "Contrainte": texte(regles.get(option, {}).get("contrainte", "")),
            "Détail": detail,
        })

    profils_df = pd.DataFrame(lignes_profils)
    paires_df = pd.DataFrame(lignes_paires)
    options_df_out = pd.DataFrame(lignes_options)

    if profils_df.empty:
        profils_df = pd.DataFrame(columns=[
            "Gravité",
            "Effectif profil",
            "Options",
            "Nombre options",
            "Classes compatibles",
            "Nombre classes compatibles",
            "Capacité max théorique",
            "Détail",
            "Suggestion",
            "Manques par classe",
            "Exemples élèves",
        ])

    if paires_df.empty:
        paires_df = pd.DataFrame(columns=[
            "Gravité",
            "Effectif paire",
            "Option 1",
            "Option 2",
            "Classes communes",
            "Nombre classes communes",
            "Capacité max théorique",
            "Détail",
            "Suggestion",
            "Exemples élèves",
        ])

    if options_df_out.empty:
        options_df_out = pd.DataFrame(columns=[
            "Gravité",
            "Option",
            "Effectif option",
            "Classes compatibles",
            "Nombre classes compatibles",
            "Capacité max théorique",
            "Barrette",
            "Contrainte",
            "Détail",
        ])

    rapport = produire_rapport(profils_df, paires_df, options_df_out, len(vivier))

    return profils_df, paires_df, options_df_out, rapport


def produire_rapport(
    profils: pd.DataFrame,
    paires: pd.DataFrame,
    options: pd.DataFrame,
    nb_eleves: int,
) -> str:
    nb_profils_erreur = int((profils["Gravité"] == "ERREUR").sum()) if not profils.empty else 0
    nb_profils_alerte = int((profils["Gravité"] == "ALERTE").sum()) if not profils.empty else 0
    nb_paires_erreur = int((paires["Gravité"] == "ERREUR").sum()) if not paires.empty else 0
    nb_paires_alerte = int((paires["Gravité"] == "ALERTE").sum()) if not paires.empty else 0
    nb_options_erreur = int((options["Gravité"] == "ERREUR").sum()) if not options.empty else 0
    nb_options_alerte = int((options["Gravité"] == "ALERTE").sum()) if not options.empty else 0

    lignes: list[str] = []

    lignes.append("# Rapport des combinaisons d'options")
    lignes.append("")
    lignes.append(f"- Élèves analysés : {nb_eleves}")
    lignes.append(f"- Profils d'options distincts : {len(profils)}")
    lignes.append(f"- Profils en erreur : {nb_profils_erreur}")
    lignes.append(f"- Profils en alerte : {nb_profils_alerte}")
    lignes.append(f"- Paires d'options en erreur : {nb_paires_erreur}")
    lignes.append(f"- Paires d'options en alerte : {nb_paires_alerte}")
    lignes.append(f"- Options en erreur : {nb_options_erreur}")
    lignes.append(f"- Options en alerte : {nb_options_alerte}")
    lignes.append("")

    profils_erreur = profils[profils["Gravité"] == "ERREUR"] if not profils.empty else pd.DataFrame()
    if not profils_erreur.empty:
        lignes.append("## Profils d'options impossibles ou saturés")
        lignes.append("")
        for _, row in profils_erreur.iterrows():
            lignes.append(f"- {row['Effectif profil']} élève(s) | {row['Options'] or 'sans option'}")
            lignes.append(f"  - Classes compatibles : {row['Classes compatibles'] or 'aucune'}")
            lignes.append(f"  - Détail : {row['Détail']}")
            if texte(row.get("Suggestion", "")):
                lignes.append(f"  - Suggestion : {row['Suggestion']}")
            if texte(row.get("Exemples élèves", "")):
                lignes.append(f"  - Exemples : {row['Exemples élèves']}")
        lignes.append("")

    paires_erreur = paires[paires["Gravité"] == "ERREUR"] if not paires.empty else pd.DataFrame()
    if not paires_erreur.empty:
        lignes.append("## Paires d'options sans solution")
        lignes.append("")
        for _, row in paires_erreur.iterrows():
            lignes.append(
                f"- {row['Option 1']} + {row['Option 2']} | "
                f"{row['Effectif paire']} élève(s) | "
                f"classes communes : {row['Classes communes'] or 'aucune'}"
            )
            if texte(row.get("Suggestion", "")):
                lignes.append(f"  - Suggestion : {row['Suggestion']}")
        lignes.append("")

    profils_alertes = profils[profils["Gravité"] == "ALERTE"] if not profils.empty else pd.DataFrame()
    if not profils_alertes.empty:
        lignes.append("## Profils très contraints")
        lignes.append("")
        for _, row in profils_alertes.head(30).iterrows():
            lignes.append(
                f"- {row['Effectif profil']} élève(s) | "
                f"{row['Options']} | "
                f"classes possibles : {row['Classes compatibles']} | "
                f"capacité : {row['Capacité max théorique']}"
            )
        lignes.append("")

    lignes.append("## Profils les plus fréquents")
    lignes.append("")
    if profils.empty:
        lignes.append("Aucun profil détecté.")
    else:
        for _, row in profils.head(30).iterrows():
            lignes.append(
                f"- {row['Effectif profil']} élève(s) | "
                f"{row['Options'] or 'sans option contraignante'} | "
                f"classes possibles : {row['Classes compatibles'] or 'aucune'}"
            )
    lignes.append("")

    lignes.append("## Principe")
    lignes.append("")
    lignes.append(
        "Ce rapport analyse les options après normalisation. "
        "Il ne modifie pas la répartition et ne bloque pas le pipeline. "
        "Le blocage reste assuré par le précontrôle `03b_precontrole.py`."
    )
    lignes.append("")

    return "\n".join(lignes)


def main() -> None:
    profils, paires, options, rapport = produire_diagnostics()

    write_csv_semicolon(profils, SORTIE_PROFILS)
    write_csv_semicolon(paires, SORTIE_PAIRES)
    write_csv_semicolon(options, SORTIE_OPTIONS)
    RAPPORT.write_text(rapport, encoding="utf-8")

    nb_profils_erreur = int((profils["Gravité"] == "ERREUR").sum()) if not profils.empty else 0
    nb_profils_alerte = int((profils["Gravité"] == "ALERTE").sum()) if not profils.empty else 0
    nb_paires_erreur = int((paires["Gravité"] == "ERREUR").sum()) if not paires.empty else 0
    nb_paires_alerte = int((paires["Gravité"] == "ALERTE").sum()) if not paires.empty else 0

    print("OK - Rapport des combinaisons d'options généré.")
    print(f"Profils en erreur : {nb_profils_erreur}")
    print(f"Profils en alerte : {nb_profils_alerte}")
    print(f"Paires en erreur : {nb_paires_erreur}")
    print(f"Paires en alerte : {nb_paires_alerte}")
    print("")
    print("Fichiers générés :")
    print(f"- {SORTIE_PROFILS}")
    print(f"- {SORTIE_PAIRES}")
    print(f"- {SORTIE_OPTIONS}")
    print(f"- {RAPPORT}")


if __name__ == "__main__":
    main()
