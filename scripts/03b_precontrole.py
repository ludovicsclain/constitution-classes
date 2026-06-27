from __future__ import annotations

import sys
import re
from collections import Counter, defaultdict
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
FICHIER_MAPPING = DIRECTIVES / "mapping_options.csv"

SORTIE_CONTROLE = BUILD / "03b_precontrole.csv"
SORTIE_ELEVES = BUILD / "03b_precontrole_eleves.csv"
SORTIE_PROFILS = BUILD / "03b_precontrole_profils_options.csv"
RAPPORT = LOGS / "03b_rapport_precontrole.md"


COLONNES_OPTIONS_POSSIBLES = [
    "Options 5e",
    "Options cible",
    "Options ProNote",
    "Options détectées",
    "Option 1",
    "Option 2",
    "Option 3",
    "Option 4",
]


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

    for col in [
        "Classe",
        "Effectif cible",
        "Effectif max",
        "Filles min",
        "Filles max",
        "Garçons min",
        "Garçons max",
        "Commentaire",
    ]:
        if col not in df.columns:
            df[col] = ""

    df["Classe"] = df["Classe"].map(texte)
    df = df[df["Classe"] != ""].copy()

    df["Effectif cible numérique"] = df["Effectif cible"].map(entier)
    df["Effectif max numérique"] = df["Effectif max"].map(entier)

    # Si l'effectif max est vide, on le considère égal à la cible.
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


def lire_mapping() -> dict[str, list[str]]:
    """
    Retourne un mapping :
    clé normalisée du libellé source -> liste d'options canoniques.

    Les options composites sont acceptées :
    LV2 ESPAGNOL|LCA LATIN
    """
    mapping: dict[str, list[str]] = {}

    if not FICHIER_MAPPING.exists():
        return mapping

    df = read_csv_semicolon(FICHIER_MAPPING)

    for col in ["Libellé source", "Option canonique", "Actif"]:
        if col not in df.columns:
            df[col] = ""

    for _, row in df.iterrows():
        source = texte(row.get("Libellé source", ""))
        canonique = texte(row.get("Option canonique", ""))
        actif = cle_simple(row.get("Actif", "oui"))

        if not source or not canonique:
            continue

        if actif in {"NON", "N", "NO", "FALSE", "FAUX", "0"}:
            continue

        options = [texte(opt) for opt in split_liste(canonique) if texte(opt)]
        if options:
            mapping[cle_simple(source)] = options

    return mapping


def classes_compatibles_depuis_cellule(value: object, classes_connues: set[str]) -> set[str]:
    s = texte(value)

    if not s:
        return set()

    if cle_simple(s) in {"TOUTESCLASSES", "TOUTES", "ALL"}:
        return set(classes_connues)

    classes = {texte(item) for item in split_liste(s) if texte(item)}
    return classes


def construire_regles_options(options_df: pd.DataFrame, classes_connues: set[str]) -> dict[str, dict[str, object]]:
    regles: dict[str, dict[str, object]] = {}

    for _, row in options_df.iterrows():
        option = texte(row.get("Option", ""))
        if not option:
            continue

        compatibles = classes_compatibles_depuis_cellule(row.get("Classes compatibles", ""), classes_connues)

        regles[option] = {
            "classes": compatibles,
            "barrette": texte(row.get("Barrette", "")),
            "contrainte": texte(row.get("Contrainte", "")),
            "commentaire": texte(row.get("Commentaire", "")),
        }

    return regles


def ajouter_option_si_connue(options_trouvees: set[str], option: str, options_connues: set[str]) -> None:
    """
    Ajoute une option uniquement si elle est déclarée dans options_par_classe.csv.
    """
    option = texte(option)
    if option and option in options_connues:
        options_trouvees.add(option)


def fragments_options(raw: str) -> list[str]:
    """
    Découpe une cellule d'options en fragments.

    On découpe aussi sur +, car les documents de direction utilisent souvent :
    LV2 ESPAGNOL + LCA LATIN
    """
    s = texte(raw)
    if not s:
        return []

    morceaux = re.split(r"[|,;/+\n\r]+", s)
    return [texte(m) for m in morceaux if texte(m)]


# DETTE TECHNIQUE — contient_motif_option() et contient_bilangue() sont définies identiquement
# dans scripts/lib/options_normalisation.py. Cette duplication est intentionnelle dans le palier
# stable actuel. À supprimer ici et à importer depuis lib/ lors d'une campagne de refactoring
# ultérieure (voir ROADMAP : "Centralisation options / compatibilités").
def contient_motif_option(key: str, langue: str, niveau: str) -> bool:
    """
    Détecte seulement les formes adjacentes :
    - LV2 ESPAGNOL
    - ESPAGNOL LV2

    Cela évite l'erreur :
    ESPAGNOL LV1 + ANGLAIS LV2 => ne doit pas devenir LV2 ESPAGNOL.
    """
    return bool(
        re.search(rf"(^|[^A-Z0-9]){niveau}([^A-Z0-9])*{langue}([^A-Z0-9]|$)", key)
        or re.search(rf"(^|[^A-Z0-9]){langue}([^A-Z0-9])*{niveau}([^A-Z0-9]|$)", key)
    )


def contient_bilangue(key: str, langue: str) -> bool:
    return bool(
        re.search(rf"(^|[^A-Z0-9])BILANGUE([^A-Z0-9])*{langue}([^A-Z0-9]|$)", key)
        or re.search(rf"(^|[^A-Z0-9]){langue}([^A-Z0-9])*BILANGUE([^A-Z0-9]|$)", key)
    )


def ajouter_options_depuis_fragment(
    fragment: str,
    options_trouvees: set[str],
    mapping: dict[str, list[str]],
    options_connues: set[str],
) -> None:
    """
    Analyse un fragment court, pas une cellule entière.
    """
    key = cle_simple(fragment)
    if not key:
        return

    options_connues_par_cle = {cle_simple(opt): opt for opt in options_connues}

    # 1. Mapping exact.
    if key in mapping:
        for option in mapping[key]:
            ajouter_option_si_connue(options_trouvees, option, options_connues)
        return

    # 2. Option canonique exacte.
    if key in options_connues_par_cle:
        ajouter_option_si_connue(options_trouvees, options_connues_par_cle[key], options_connues)
        return

    # 3. Motifs adjacents explicites.
    if "FOOTBALL" in key or key == "FOOT" or "SECTIONSPORTIVEFOOT" in key:
        ajouter_option_si_connue(options_trouvees, "FOOTBALL", options_connues)

    if contient_motif_option(key, "ESPAGNOL", "LV1") or contient_motif_option(key, "ESP", "LV1") or contient_bilangue(key, "ESPAGNOL") or contient_bilangue(key, "ESP"):
        ajouter_option_si_connue(options_trouvees, "LV1 ESPAGNOL", options_connues)

    if contient_motif_option(key, "ALLEMAND", "LV1") or contient_motif_option(key, "ALLD", "LV1") or contient_bilangue(key, "ALLEMAND") or contient_bilangue(key, "ALLD"):
        ajouter_option_si_connue(options_trouvees, "LV1 ALLEMAND", options_connues)

    if contient_motif_option(key, "ESPAGNOL", "LV2") or contient_motif_option(key, "ESP", "LV2"):
        ajouter_option_si_connue(options_trouvees, "LV2 ESPAGNOL", options_connues)

    if contient_motif_option(key, "ALLEMAND", "LV2") or contient_motif_option(key, "ALLD", "LV2"):
        ajouter_option_si_connue(options_trouvees, "LV2 ALLEMAND", options_connues)

    if "LV2NS" in key or "LV2NONSUIVIE" in key or key in {"NONSUIVIE", "NS"}:
        ajouter_option_si_connue(options_trouvees, "LV2 NS", options_connues)

    if ("LLC" in key or "LCR" in key) and ("ANGLAIS" in key or "ANG" in key or "AGL" in key):
        ajouter_option_si_connue(options_trouvees, "LLC ANGLAIS", options_connues)

    if ("LLC" in key or "LCR" in key) and ("ESPAGNOL" in key or "ESP" in key):
        ajouter_option_si_connue(options_trouvees, "LLC ESPAGNOL", options_connues)

    if ("LLC" in key or "LCR" in key) and ("CREOLE" in key or "CREOL" in key):
        ajouter_option_si_connue(options_trouvees, "LLC CREOLE", options_connues)

    if "LCA" in key or "LATIN" in key:
        ajouter_option_si_connue(options_trouvees, "LCA LATIN", options_connues)


def ajouter_options_depuis_texte(
    raw: str,
    options_trouvees: set[str],
    mapping: dict[str, list[str]],
    options_connues: set[str],
) -> None:
    """
    Détection stricte.

    On teste d'abord la cellule entière pour les mappings exacts,
    puis on découpe la cellule en fragments.
    On ne fait aucune recherche de sous-chaîne globale.
    """
    raw = texte(raw)
    if not raw:
        return

    key_raw = cle_simple(raw)

    # Mapping exact sur la cellule entière, utile pour les libellés composites.
    if key_raw in mapping:
        for option in mapping[key_raw]:
            ajouter_option_si_connue(options_trouvees, option, options_connues)
        return

    # Puis analyse fragment par fragment.
    for fragment in fragments_options(raw):
        ajouter_options_depuis_fragment(fragment, options_trouvees, mapping, options_connues)


def detecter_options_eleve(row: pd.Series, mapping: dict[str, list[str]], options_connues: set[str]) -> list[str]:
    options: set[str] = set()

    for col in COLONNES_OPTIONS_POSSIBLES:
        if col in row.index:
            ajouter_options_depuis_texte(
                raw=texte(row.get(col, "")),
                options_trouvees=options,
                mapping=mapping,
                options_connues=options_connues,
            )

    return sorted(options)


def lire_classes_liste(value: object) -> set[str]:
    return {texte(x) for x in split_liste(value) if texte(x)}


def nom_complet(row: pd.Series) -> str:
    if "Nom complet" in row.index and texte(row.get("Nom complet", "")):
        return texte(row.get("Nom complet", ""))

    nom = texte(row.get("Nom", ""))
    prenom = texte(row.get("Prénom", row.get("Prenom", "")))

    if nom or prenom:
        return f"{nom} {prenom}".strip()

    return texte(row.get("Élèves", row.get("Eleves", "")))


def produire_precontrole() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, str, int, int]:
    ensure_dir(BUILD)
    ensure_dir(LOGS)

    if not FICHIER_VIVIER.exists():
        raise SystemExit(
            f"Fichier introuvable : {FICHIER_VIVIER}\n"
            "Lancez d'abord : python scripts/03_prepare_vivier.py"
        )

    vivier = read_csv_semicolon(FICHIER_VIVIER)
    classes_df = lire_classes()
    options_df = lire_options()
    mapping = lire_mapping()

    classes_connues = set(classes_df["Classe"].map(texte))
    regles_options = construire_regles_options(options_df, classes_connues)
    options_connues = set(regles_options.keys())

    controles: list[dict[str, object]] = []
    lignes_eleves: list[dict[str, object]] = []

    def ajouter_controle(gravite: str, objet: str, detail: str, suggestion: str = "") -> None:
        controles.append({
            "Gravité": gravite,
            "Objet": objet,
            "Détail": detail,
            "Suggestion": suggestion,
        })

    nb_eleves = len(vivier)
    somme_cibles = int(classes_df["Effectif cible numérique"].sum())
    somme_max = int(classes_df["Effectif max numérique"].sum())

    if classes_df.empty:
        ajouter_controle(
            "ERREUR",
            "Classes cibles",
            "Aucune classe cible déclarée.",
            "Renseigner data/directives/classes_cibles.csv.",
        )

    if nb_eleves > somme_max:
        ajouter_controle(
            "ERREUR",
            "Capacité globale",
            f"{nb_eleves} élèves dans le vivier pour {somme_max} places maximum.",
            "Augmenter les effectifs max, ajouter une classe, ou déclarer les sortants.",
        )

    if nb_eleves != somme_cibles:
        ajouter_controle(
            "ALERTE",
            "Effectifs cibles",
            f"{nb_eleves} élèves dans le vivier pour {somme_cibles} places cibles.",
            "Vérifier si les cibles doivent être ajustées. Ce n'est pas bloquant si les max suffisent.",
        )

    for _, row in classes_df.iterrows():
        classe = texte(row["Classe"])
        cible = entier(row["Effectif cible numérique"])
        maxi = entier(row["Effectif max numérique"])

        if maxi < cible:
            ajouter_controle(
                "ERREUR",
                "Classe cible",
                f"{classe} : effectif max {maxi} inférieur à l'effectif cible {cible}.",
                "Corriger classes_cibles.csv.",
            )

        if maxi <= 0:
            ajouter_controle(
                "ERREUR",
                "Classe cible",
                f"{classe} : effectif max nul ou invalide.",
                "Renseigner un effectif max strictement positif.",
            )

    # Contrôle des classes mentionnées dans options_par_classe.
    for _, row in options_df.iterrows():
        option = texte(row.get("Option", ""))
        compatibles = classes_compatibles_depuis_cellule(row.get("Classes compatibles", ""), classes_connues)

        if not compatibles:
            ajouter_controle(
                "ERREUR",
                "Option sans classe compatible",
                f"{option} n'a aucune classe compatible.",
                "Corriger options_par_classe.csv.",
            )

        inconnues = compatibles - classes_connues
        if inconnues:
            ajouter_controle(
                "ERREUR",
                "Classe inconnue dans options_par_classe",
                f"{option} mentionne : {joindre_liste(sorted(inconnues))}.",
                "Corriger le nom de classe ou classes_cibles.csv.",
            )

    profil_counter: Counter[tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]] = Counter()
    profil_classes: dict[tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]], set[str]] = {}
    options_counter: Counter[str] = Counter()

    for _, row in vivier.iterrows():
        eleve = nom_complet(row)
        options = detecter_options_eleve(row, mapping, options_connues)
        options_contraignantes = [opt for opt in options if opt in regles_options]

        possibles = set(classes_connues)

        for option in options_contraignantes:
            compatibles = set(regles_options[option]["classes"])
            possibles &= compatibles
            options_counter[option] += 1

        classe_imposee = texte(row.get("Classe imposée", row.get("Classe demandée", "")))
        classes_interdites = lire_classes_liste(row.get("Classes interdites", ""))

        if classe_imposee:
            if classe_imposee not in classes_connues:
                ajouter_controle(
                    "ERREUR",
                    "Classe imposée inconnue",
                    f"{eleve} : classe imposée {classe_imposee} absente de classes_cibles.csv.",
                    "Corriger la directive nominative ou classes_cibles.csv.",
                )
                possibles = set()
            else:
                possibles &= {classe_imposee}

        inconnues_interdites = classes_interdites - classes_connues
        if inconnues_interdites:
            ajouter_controle(
                "ALERTE",
                "Classe interdite inconnue",
                f"{eleve} : {joindre_liste(sorted(inconnues_interdites))}.",
                "Corriger la directive nominative si nécessaire.",
            )

        possibles -= classes_interdites

        motif = ""
        gravite_eleve = "OK"

        if not possibles:
            gravite_eleve = "ERREUR"
            motif = "Aucune classe compatible avec les options et directives de l'élève."
            ajouter_controle(
                "ERREUR",
                "Élève sans classe compatible",
                f"{eleve} | options : {joindre_liste(options_contraignantes)}",
                "Modifier options_par_classe.csv ou la directive nominative de l'élève.",
            )

        profil_key = (
            tuple(sorted(options_contraignantes)),
            tuple([classe_imposee] if classe_imposee else []),
            tuple(sorted(classes_interdites)),
        )
        profil_counter[profil_key] += 1
        profil_classes[profil_key] = set(possibles)

        lignes_eleves.append({
            "Gravité": gravite_eleve,
            "Élève": eleve,
            "Ancienne classe": texte(row.get("Ancienne classe", "")),
            "Options détectées": joindre_liste(options),
            "Options contraignantes": joindre_liste(options_contraignantes),
            "Classe imposée": classe_imposee,
            "Classes interdites": joindre_liste(sorted(classes_interdites)),
            "Classes compatibles restantes": joindre_liste(sorted(possibles)),
            "Motif": motif,
        })

    # Contrôle de capacité par option simple.
    max_par_classe = dict(zip(classes_df["Classe"], classes_df["Effectif max numérique"]))

    for option, count in sorted(options_counter.items()):
        compatibles = set(regles_options[option]["classes"])
        capacite = sum(int(max_par_classe.get(classe, 0)) for classe in compatibles)

        if count > capacite:
            ajouter_controle(
                "ERREUR",
                "Capacité option",
                f"{option} : {count} élèves pour {capacite} places maximum dans les classes compatibles.",
                "Ajouter une classe compatible ou revoir la directive d'option.",
            )

    lignes_profils: list[dict[str, object]] = []

    for profil_key, count in sorted(profil_counter.items(), key=lambda item: (-item[1], item[0])):
        options_tuple, imposees_tuple, interdites_tuple = profil_key
        classes_possibles = profil_classes.get(profil_key, set())
        capacite = sum(int(max_par_classe.get(classe, 0)) for classe in classes_possibles)

        gravite = "OK"
        motif = ""

        if not classes_possibles:
            gravite = "ERREUR"
            motif = "Profil sans classe compatible."
        elif count > capacite:
            gravite = "ERREUR"
            motif = f"Profil trop nombreux : {count} élèves pour {capacite} places maximum."

        if gravite == "ERREUR":
            ajouter_controle(
                "ERREUR",
                "Profil d'options impossible ou saturé",
                f"{joindre_liste(options_tuple) or 'sans option contraignante'} : {count} élèves, classes possibles : {joindre_liste(sorted(classes_possibles))}",
                "Modifier options_par_classe.csv ou les effectifs max.",
            )

        lignes_profils.append({
            "Gravité": gravite,
            "Effectif profil": count,
            "Options contraignantes": joindre_liste(options_tuple),
            "Classe imposée": joindre_liste(imposees_tuple),
            "Classes interdites": joindre_liste(interdites_tuple),
            "Classes compatibles restantes": joindre_liste(sorted(classes_possibles)),
            "Capacité max théorique": capacite,
            "Motif": motif,
        })

    controles_df = pd.DataFrame(controles)
    if controles_df.empty:
        controles_df = pd.DataFrame(columns=["Gravité", "Objet", "Détail", "Suggestion"])

    eleves_df = pd.DataFrame(lignes_eleves)
    profils_df = pd.DataFrame(lignes_profils)

    nb_erreurs = int((controles_df["Gravité"] == "ERREUR").sum()) if not controles_df.empty else 0
    nb_alertes = int((controles_df["Gravité"] == "ALERTE").sum()) if not controles_df.empty else 0

    rapport = produire_rapport(
        nb_eleves=nb_eleves,
        somme_cibles=somme_cibles,
        somme_max=somme_max,
        controles=controles_df,
        eleves=eleves_df,
        profils=profils_df,
        nb_erreurs=nb_erreurs,
        nb_alertes=nb_alertes,
    )

    return controles_df, eleves_df, profils_df, rapport, nb_erreurs, nb_alertes


def produire_rapport(
    nb_eleves: int,
    somme_cibles: int,
    somme_max: int,
    controles: pd.DataFrame,
    eleves: pd.DataFrame,
    profils: pd.DataFrame,
    nb_erreurs: int,
    nb_alertes: int,
) -> str:
    lignes: list[str] = []

    lignes.append("# Rapport précontrôle capacités et incompatibilités")
    lignes.append("")
    lignes.append(f"- Élèves dans le vivier : {nb_eleves}")
    lignes.append(f"- Somme des effectifs cibles : {somme_cibles}")
    lignes.append(f"- Somme des effectifs maximums : {somme_max}")
    lignes.append(f"- Erreurs : {nb_erreurs}")
    lignes.append(f"- Alertes : {nb_alertes}")
    lignes.append("")

    if controles.empty:
        lignes.append("Aucune erreur ni alerte détectée.")
        lignes.append("")
    else:
        lignes.append("## Erreurs et alertes")
        lignes.append("")
        for _, row in controles.iterrows():
            lignes.append(
                f"- [{row['Gravité']}] {row['Objet']} : {row['Détail']}"
                + (f" | Suggestion : {row['Suggestion']}" if texte(row.get("Suggestion", "")) else "")
            )
        lignes.append("")

    if not profils.empty:
        lignes.append("## Profils d'options les plus fréquents")
        lignes.append("")
        for _, row in profils.head(30).iterrows():
            lignes.append(
                f"- {row['Effectif profil']} élève(s) | "
                f"options : {row['Options contraignantes'] or 'aucune'} | "
                f"classes possibles : {row['Classes compatibles restantes'] or 'aucune'} | "
                f"capacité : {row['Capacité max théorique']}"
            )
        lignes.append("")

    eleves_erreur = eleves[eleves["Gravité"] == "ERREUR"] if not eleves.empty else pd.DataFrame()
    if not eleves_erreur.empty:
        lignes.append("## Élèves sans classe compatible")
        lignes.append("")
        for _, row in eleves_erreur.iterrows():
            lignes.append(
                f"- {row['Élève']} | options : {row['Options contraignantes']} | motif : {row['Motif']}"
            )
        lignes.append("")

    lignes.append("## Principe")
    lignes.append("")
    lignes.append(
        "Ce précontrôle est exécuté après la constitution du vivier et avant la répartition. "
        "Il bloque le pipeline si des erreurs structurelles rendent la répartition impossible ou incohérente."
    )
    lignes.append("")

    return "\n".join(lignes)


def main() -> None:
    controles, eleves, profils, rapport, nb_erreurs, nb_alertes = produire_precontrole()

    write_csv_semicolon(controles, SORTIE_CONTROLE)
    write_csv_semicolon(eleves, SORTIE_ELEVES)
    write_csv_semicolon(profils, SORTIE_PROFILS)
    RAPPORT.write_text(rapport, encoding="utf-8")

    print("OK - Précontrôle terminé.")
    print(f"Erreurs : {nb_erreurs}")
    print(f"Alertes : {nb_alertes}")
    print("")
    print("Fichiers générés :")
    print(f"- {SORTIE_CONTROLE}")
    print(f"- {SORTIE_ELEVES}")
    print(f"- {SORTIE_PROFILS}")
    print(f"- {RAPPORT}")

    if nb_erreurs > 0:
        raise SystemExit(
            "Précontrôle bloquant : corrigez les directives ou le vivier avant de lancer la répartition."
        )


if __name__ == "__main__":
    main()
