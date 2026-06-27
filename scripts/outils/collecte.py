#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Outil de gestion des fichiers de collecte user friendly.

Commandes disponibles :
    python scripts/outils/collecte.py init-modeles
    python scripts/outils/collecte.py init-modeles --force
    python scripts/outils/collecte.py verifier
    python scripts/outils/collecte.py convertir
    python scripts/outils/collecte.py convertir --dry-run
"""

from __future__ import annotations

import argparse
import csv
import shutil
import unicodedata
from datetime import datetime
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

DOSSIER_MODELES = ROOT / "modeles_a_transmettre"
DOSSIER_COLLECTE = ROOT / "data" / "collecte"
DOSSIER_BUILD = ROOT / "build"
DOSSIER_LOGS = ROOT / "logs"

FICHIER_CONTROLE = DOSSIER_BUILD / "collecte_controle.csv"
FICHIER_RAPPORT = DOSSIER_LOGS / "collecte_rapport.md"
FICHIER_RESUME_CONVERSION = DOSSIER_BUILD / "collecte_conversion_resume.csv"

ENCODING = "utf-8-sig"
SEPARATEUR = ";"

ENCODINGS_A_ESSAYER = ("utf-8-sig", "utf-8", "cp1252", "latin1")


FICHIERS_MODELES: dict[str, str] = {
    "direction_manifest_imports.csv": (
        "Type export;Nom fichier;Classe source;Période;Actif;Commentaire\n"
    ),
    "direction_structure_classes.csv": (
        "Niveau;Classe cible;Effectif cible;Effectif max;Commentaire\n"
    ),
    "direction_options_ouvertes.csv": (
        "Niveau;Option;Classe compatible;Barrette;Contrainte;Actif;Commentaire\n"
    ),
    "direction_choix_options_eleves.csv": (
        "Nom;Prénom;Classe actuelle;Option 1;Option 2;Option 3;Option 4;Commentaire\n"
    ),
    "vie_scolaire_mouvements_eleves.csv": (
        "Nom;Prénom;Classe actuelle;Statut;Classe demandée;Classe imposée;Classe interdite;Motif;Actif;Commentaire\n"
    ),
    "vie_scolaire_separer_regrouper.csv": (
        "Type;Nom élève 1;Prénom élève 1;Nom élève 2;Prénom élève 2;Motif;Actif;Commentaire\n"
    ),
    "suivis_ulis_notifies.csv": (
        "Nom;Prénom;Classe actuelle;Type suivi;Classe préconisée;Préconisation;Actif;Commentaire\n"
    ),
}


COLONNES_ATTENDUES: dict[str, list[str]] = {
    filename: contenu.strip().split(SEPARATEUR)
    for filename, contenu in FICHIERS_MODELES.items()
}


STATUTS_MOUVEMENTS = {"SORTANT", "ENTRANT", "MAINTENU", ""}
TYPES_SEPARER_REGROUPER = {"SEPARER", "REGROUPER"}
TYPES_EXPORT = {"CLASSE", "RESULTATS", ""}
TYPES_SUIVI = {"ULIS", "NOTIFICATION", "PAP", "PAI", "PPRE", "AUTRE", ""}


@dataclass
class Probleme:
    fichier: str
    ligne: int
    niveau: str
    type_controle: str
    message: str
    valeur: str = ""
    action: str = ""


def texte(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


def cle(value: object) -> str:
    t = texte(value)
    t = unicodedata.normalize("NFKD", t)
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    t = t.upper().strip()
    t = " ".join(t.replace("_", " ").replace("-", " ").split())
    return t


def est_oui(value: object) -> bool:
    t = cle(value)
    if t == "":
        return True
    return t in {"OUI", "O", "YES", "Y", "TRUE", "1", "ACTIF"}


def ligne_vide(row: dict[str, str]) -> bool:
    return all(texte(value) == "" for value in row.values())


def ecrire_si_absent(path: Path, contenu: str, force: bool = False) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists() and not force:
        return "déjà présent"

    path.write_text(contenu, encoding=ENCODING)

    if force:
        return "réécrit"

    return "créé"


def init_modeles(force: bool = False) -> None:
    DOSSIER_MODELES.mkdir(parents=True, exist_ok=True)
    DOSSIER_COLLECTE.mkdir(parents=True, exist_ok=True)

    (DOSSIER_MODELES / ".keep").touch()
    (DOSSIER_COLLECTE / ".keep").touch()

    lignes: list[str] = []

    for filename, contenu in FICHIERS_MODELES.items():
        modele = DOSSIER_MODELES / filename
        collecte = DOSSIER_COLLECTE / filename

        action_modele = ecrire_si_absent(modele, contenu, force=force)
        action_collecte = ecrire_si_absent(collecte, contenu, force=force)

        lignes.append(f"- {modele} : {action_modele}")
        lignes.append(f"- {collecte} : {action_collecte}")

    print("OK - Initialisation des modèles de collecte terminée.")
    print(f"Dossier modèles : {DOSSIER_MODELES}")
    print(f"Dossier collecte : {DOSSIER_COLLECTE}")
    print("")
    print("Fichiers :")
    for ligne in lignes:
        print(ligne)


def lire_csv(path: Path) -> tuple[list[dict[str, str]], list[str], str]:
    if not path.exists():
        return [], [], ""

    dernier_message = ""

    for encoding in ENCODINGS_A_ESSAYER:
        try:
            with path.open("r", encoding=encoding, newline="") as f:
                reader = csv.DictReader(f, delimiter=SEPARATEUR)
                colonnes = list(reader.fieldnames or [])
                lignes = [dict(row) for row in reader]
            return lignes, colonnes, encoding
        except UnicodeDecodeError as exc:
            dernier_message = str(exc)

    raise UnicodeError(
        f"Impossible de lire {path} avec les encodages connus. Dernière erreur : {dernier_message}"
    )


def lire_premiere_colonne_csv(path: Path) -> set[str]:
    if not path.exists() or path.stat().st_size == 0:
        return set()

    try:
        lignes, colonnes, _encoding = lire_csv(path)
    except Exception:
        return set()

    if not colonnes:
        return set()

    premiere_colonne = colonnes[0]
    valeurs: set[str] = set()

    for row in lignes:
        value = cle(row.get(premiere_colonne, ""))
        if value:
            valeurs.add(value)

    return valeurs


def classes_connues_depuis_collecte() -> set[str]:
    classes: set[str] = set()

    path = DOSSIER_COLLECTE / "direction_structure_classes.csv"
    lignes, colonnes, _encoding = lire_csv(path)

    if "Classe cible" in colonnes:
        for row in lignes:
            value = cle(row.get("Classe cible", ""))
            if value:
                classes.add(value)

    path_technique = ROOT / "data" / "directives" / "classes_cibles.csv"
    classes.update(lire_premiere_colonne_csv(path_technique))

    return classes


def options_connues() -> set[str]:
    options: set[str] = set()

    mapping = ROOT / "data" / "directives" / "mapping_options.csv"
    if mapping.exists():
        try:
            lignes, colonnes, _encoding = lire_csv(mapping)
            for row in lignes:
                for col in ("Libellé source", "Option canonique"):
                    value = cle(row.get(col, ""))
                    if value:
                        options.add(value)
        except Exception:
            pass

    options_par_classe = ROOT / "data" / "directives" / "options_par_classe.csv"
    options.update(lire_premiere_colonne_csv(options_par_classe))

    path_collecte = DOSSIER_COLLECTE / "direction_options_ouvertes.csv"
    if path_collecte.exists():
        try:
            lignes, colonnes, _encoding = lire_csv(path_collecte)
            if "Option" in colonnes:
                for row in lignes:
                    value = cle(row.get("Option", ""))
                    if value:
                        options.add(value)
        except Exception:
            pass

    return options


def ajouter(
    problemes: list[Probleme],
    fichier: str,
    ligne: int,
    niveau: str,
    type_controle: str,
    message: str,
    valeur: str = "",
    action: str = "",
) -> None:
    problemes.append(
        Probleme(
            fichier=fichier,
            ligne=ligne,
            niveau=niveau,
            type_controle=type_controle,
            message=message,
            valeur=valeur,
            action=action,
        )
    )


def verifier_colonnes(
    filename: str,
    colonnes_presentes: list[str],
    problemes: list[Probleme],
) -> bool:
    colonnes_attendues = COLONNES_ATTENDUES[filename]
    ok = True

    if not colonnes_presentes:
        ajouter(
            problemes,
            filename,
            0,
            "ERREUR",
            "EN-TETE",
            "Fichier sans en-tête lisible.",
            "",
            "Récréer le fichier depuis modeles_a_transmettre/ ou lancer init-modeles --force.",
        )
        return False

    manquantes = [col for col in colonnes_attendues if col not in colonnes_presentes]

    if manquantes:
        ok = False
        ajouter(
            problemes,
            filename,
            0,
            "ERREUR",
            "EN-TETE",
            "Colonnes obligatoires manquantes.",
            "|".join(manquantes),
            "Ne pas modifier les en-têtes ; repartir du modèle fourni.",
        )

    supplementaires = [col for col in colonnes_presentes if col not in colonnes_attendues]

    if supplementaires:
        ajouter(
            problemes,
            filename,
            0,
            "ALERTE",
            "EN-TETE",
            "Colonnes supplémentaires ignorées par le convertisseur.",
            "|".join(supplementaires),
            "Supprimer ces colonnes ou vérifier qu'elles ne contiennent pas une information utile.",
        )

    return ok


def verifier_manifest_imports(
    filename: str,
    lignes: list[dict[str, str]],
    problemes: list[Probleme],
) -> None:
    for i, row in enumerate(lignes, start=2):
        if ligne_vide(row):
            continue

        type_export = cle(row.get("Type export", ""))
        nom_fichier = texte(row.get("Nom fichier", ""))
        classe_source = texte(row.get("Classe source", ""))
        periode = texte(row.get("Période", ""))

        if type_export not in TYPES_EXPORT:
            ajouter(
                problemes,
                filename,
                i,
                "ERREUR",
                "VALEUR",
                "Type export inconnu.",
                row.get("Type export", ""),
                "Utiliser classe ou resultats.",
            )

        if nom_fichier == "":
            ajouter(
                problemes,
                filename,
                i,
                "ERREUR",
                "DONNEE",
                "Nom fichier manquant.",
                "",
                "Indiquer le nom exact du fichier CSV exporté.",
            )

        if type_export in {"CLASSE", "RESULTATS"} and classe_source == "":
            ajouter(
                problemes,
                filename,
                i,
                "ERREUR",
                "DONNEE",
                "Classe source manquante.",
                "",
                "Indiquer la classe source ProNote, par exemple 5 CASSIOPEE.",
            )

        if type_export == "RESULTATS" and periode == "":
            ajouter(
                problemes,
                filename,
                i,
                "ALERTE",
                "DONNEE",
                "Période vide pour un fichier de résultats.",
                "",
                "Indiquer S1, S2, T1, T2, T3 ou la période utilisée.",
            )


def verifier_structure_classes(
    filename: str,
    lignes: list[dict[str, str]],
    problemes: list[Probleme],
) -> None:
    vues: set[str] = set()

    for i, row in enumerate(lignes, start=2):
        if ligne_vide(row):
            continue

        classe = cle(row.get("Classe cible", ""))
        cible = texte(row.get("Effectif cible", ""))
        maximum = texte(row.get("Effectif max", ""))

        if classe == "":
            ajouter(
                problemes,
                filename,
                i,
                "ERREUR",
                "DONNEE",
                "Classe cible manquante.",
                "",
                "Compléter la classe cible.",
            )

        if classe and classe in vues:
            ajouter(
                problemes,
                filename,
                i,
                "ERREUR",
                "DOUBLON",
                "Classe cible déclarée plusieurs fois.",
                row.get("Classe cible", ""),
                "Conserver une seule ligne par classe cible.",
            )
        vues.add(classe)

        for col, valeur in (("Effectif cible", cible), ("Effectif max", maximum)):
            if valeur == "":
                ajouter(
                    problemes,
                    filename,
                    i,
                    "ERREUR",
                    "DONNEE",
                    f"{col} manquant.",
                    "",
                    "Indiquer un nombre entier.",
                )
                continue

            try:
                int(valeur)
            except ValueError:
                ajouter(
                    problemes,
                    filename,
                    i,
                    "ERREUR",
                    "VALEUR",
                    f"{col} n'est pas un entier.",
                    valeur,
                    "Indiquer un nombre entier, sans texte.",
                )

        try:
            if cible != "" and maximum != "" and int(cible) > int(maximum):
                ajouter(
                    problemes,
                    filename,
                    i,
                    "ERREUR",
                    "COHERENCE",
                    "Effectif cible supérieur à l'effectif max.",
                    f"{cible}>{maximum}",
                    "Corriger la cible ou le maximum.",
                )
        except ValueError:
            pass


def verifier_options_ouvertes(
    filename: str,
    lignes: list[dict[str, str]],
    classes_connues: set[str],
    problemes: list[Probleme],
) -> None:
    vues: set[tuple[str, str]] = set()

    for i, row in enumerate(lignes, start=2):
        if ligne_vide(row):
            continue

        if not est_oui(row.get("Actif", "")):
            continue

        option = cle(row.get("Option", ""))
        classe = cle(row.get("Classe compatible", ""))
        contrainte = cle(row.get("Contrainte", ""))

        if option == "":
            ajouter(
                problemes,
                filename,
                i,
                "ERREUR",
                "DONNEE",
                "Option manquante.",
                "",
                "Compléter l'option.",
            )

        if classe == "":
            ajouter(
                problemes,
                filename,
                i,
                "ERREUR",
                "DONNEE",
                "Classe compatible manquante.",
                "",
                "Compléter la classe compatible.",
            )

        if classes_connues and classe and classe not in classes_connues:
            ajouter(
                problemes,
                filename,
                i,
                "ERREUR",
                "CLASSE",
                "Classe compatible inconnue.",
                row.get("Classe compatible", ""),
                "Vérifier la classe dans direction_structure_classes.csv ou classes_cibles.csv.",
            )

        if contrainte and contrainte not in {"DURE", "SOUPLE"}:
            ajouter(
                problemes,
                filename,
                i,
                "ALERTE",
                "VALEUR",
                "Contrainte inhabituelle.",
                row.get("Contrainte", ""),
                "Utiliser dure ou souple, sauf cas volontaire.",
            )

        paire = (option, classe)
        if option and classe and paire in vues:
            ajouter(
                problemes,
                filename,
                i,
                "ALERTE",
                "DOUBLON",
                "Option déjà déclarée compatible avec cette classe.",
                f"{row.get('Option', '')} / {row.get('Classe compatible', '')}",
                "Supprimer le doublon si inutile.",
            )
        vues.add(paire)


def verifier_choix_options(
    filename: str,
    lignes: list[dict[str, str]],
    options_connues_set: set[str],
    problemes: list[Probleme],
) -> None:
    colonnes_options = ["Option 1", "Option 2", "Option 3", "Option 4"]

    for i, row in enumerate(lignes, start=2):
        if ligne_vide(row):
            continue

        nom = texte(row.get("Nom", ""))
        prenom = texte(row.get("Prénom", ""))

        if nom == "" or prenom == "":
            ajouter(
                problemes,
                filename,
                i,
                "ERREUR",
                "ELEVE",
                "Nom ou prénom manquant.",
                f"{nom} / {prenom}",
                "Compléter Nom et Prénom.",
            )

        options_ligne = [texte(row.get(col, "")) for col in colonnes_options]
        options_ligne = [opt for opt in options_ligne if opt != ""]

        if not options_ligne:
            ajouter(
                problemes,
                filename,
                i,
                "ALERTE",
                "OPTION",
                "Aucune option renseignée sur une ligne élève.",
                "",
                "Supprimer la ligne si elle est inutile.",
            )

        for option in options_ligne:
            option_cle = cle(option)
            if options_connues_set and option_cle not in options_connues_set:
                ajouter(
                    problemes,
                    filename,
                    i,
                    "ALERTE",
                    "OPTION",
                    "Option non reconnue dans les référentiels actuels.",
                    option,
                    "Vérifier mapping_options.csv ou direction_options_ouvertes.csv.",
                )


def verifier_mouvements(
    filename: str,
    lignes: list[dict[str, str]],
    classes_connues: set[str],
    problemes: list[Probleme],
) -> None:
    for i, row in enumerate(lignes, start=2):
        if ligne_vide(row):
            continue

        if not est_oui(row.get("Actif", "")):
            continue

        nom = texte(row.get("Nom", ""))
        prenom = texte(row.get("Prénom", ""))
        statut = cle(row.get("Statut", ""))

        if nom == "" or prenom == "":
            ajouter(
                problemes,
                filename,
                i,
                "ERREUR",
                "ELEVE",
                "Nom ou prénom manquant.",
                f"{nom} / {prenom}",
                "Compléter Nom et Prénom.",
            )

        if statut not in STATUTS_MOUVEMENTS:
            ajouter(
                problemes,
                filename,
                i,
                "ERREUR",
                "VALEUR",
                "Statut inconnu.",
                row.get("Statut", ""),
                "Utiliser sortant, entrant ou maintenu.",
            )

        for col in ("Classe demandée", "Classe imposée", "Classe interdite"):
            classe = cle(row.get(col, ""))
            if classes_connues and classe and classe not in classes_connues:
                ajouter(
                    problemes,
                    filename,
                    i,
                    "ERREUR",
                    "CLASSE",
                    f"{col} inconnue.",
                    row.get(col, ""),
                    "Vérifier le nom de classe dans les classes cibles.",
                )


def verifier_separer_regrouper(
    filename: str,
    lignes: list[dict[str, str]],
    problemes: list[Probleme],
) -> None:
    for i, row in enumerate(lignes, start=2):
        if ligne_vide(row):
            continue

        if not est_oui(row.get("Actif", "")):
            continue

        type_ligne = cle(row.get("Type", ""))

        if type_ligne not in TYPES_SEPARER_REGROUPER:
            ajouter(
                problemes,
                filename,
                i,
                "ERREUR",
                "VALEUR",
                "Type inconnu.",
                row.get("Type", ""),
                "Utiliser séparer ou regrouper.",
            )

        champs_eleves = [
            "Nom élève 1",
            "Prénom élève 1",
            "Nom élève 2",
            "Prénom élève 2",
        ]

        manquants = [col for col in champs_eleves if texte(row.get(col, "")) == ""]

        if manquants:
            ajouter(
                problemes,
                filename,
                i,
                "ERREUR",
                "ELEVE",
                "Informations élève incomplètes.",
                "|".join(manquants),
                "Compléter les deux élèves concernés.",
            )


def verifier_suivis(
    filename: str,
    lignes: list[dict[str, str]],
    problemes: list[Probleme],
) -> None:
    for i, row in enumerate(lignes, start=2):
        if ligne_vide(row):
            continue

        if not est_oui(row.get("Actif", "")):
            continue

        nom = texte(row.get("Nom", ""))
        prenom = texte(row.get("Prénom", ""))
        type_suivi = cle(row.get("Type suivi", ""))

        if nom == "" or prenom == "":
            ajouter(
                problemes,
                filename,
                i,
                "ERREUR",
                "ELEVE",
                "Nom ou prénom manquant.",
                f"{nom} / {prenom}",
                "Compléter Nom et Prénom.",
            )

        if type_suivi not in TYPES_SUIVI:
            ajouter(
                problemes,
                filename,
                i,
                "ALERTE",
                "VALEUR",
                "Type de suivi inhabituel.",
                row.get("Type suivi", ""),
                "Utiliser ULIS, notification, PAP, PAI, PPRE ou autre.",
            )


def verifier_collecte() -> list[Probleme]:
    problemes: list[Probleme] = []

    DOSSIER_BUILD.mkdir(parents=True, exist_ok=True)
    DOSSIER_LOGS.mkdir(parents=True, exist_ok=True)

    classes = classes_connues_depuis_collecte()
    options = options_connues()

    fichiers_lus = 0
    lignes_utiles = 0

    for filename in FICHIERS_MODELES:
        path = DOSSIER_COLLECTE / filename

        if not path.exists():
            ajouter(
                problemes,
                filename,
                0,
                "ALERTE",
                "FICHIER",
                "Fichier de collecte absent.",
                str(path),
                "Lancer init-modeles ou déposer le fichier complété.",
            )
            continue

        try:
            lignes, colonnes, encoding = lire_csv(path)
        except Exception as exc:
            ajouter(
                problemes,
                filename,
                0,
                "ERREUR",
                "LECTURE",
                "Impossible de lire le fichier.",
                str(exc),
                "Réenregistrer le fichier en CSV séparateur point-virgule.",
            )
            continue

        fichiers_lus += 1

        if not verifier_colonnes(filename, colonnes, problemes):
            continue

        utiles = [row for row in lignes if not ligne_vide(row)]
        lignes_utiles += len(utiles)

        if not utiles:
            ajouter(
                problemes,
                filename,
                0,
                "INFO",
                "FICHIER",
                "Fichier présent mais sans ligne de donnée.",
                f"encodage={encoding}",
                "Aucune action nécessaire si ce fichier n'est pas utilisé cette année.",
            )
            continue

        if filename == "direction_manifest_imports.csv":
            verifier_manifest_imports(filename, lignes, problemes)
        elif filename == "direction_structure_classes.csv":
            verifier_structure_classes(filename, lignes, problemes)
        elif filename == "direction_options_ouvertes.csv":
            verifier_options_ouvertes(filename, lignes, classes, problemes)
        elif filename == "direction_choix_options_eleves.csv":
            verifier_choix_options(filename, lignes, options, problemes)
        elif filename == "vie_scolaire_mouvements_eleves.csv":
            verifier_mouvements(filename, lignes, classes, problemes)
        elif filename == "vie_scolaire_separer_regrouper.csv":
            verifier_separer_regrouper(filename, lignes, problemes)
        elif filename == "suivis_ulis_notifies.csv":
            verifier_suivis(filename, lignes, problemes)

    ecrire_controle(problemes)
    ecrire_rapport(problemes, fichiers_lus=fichiers_lus, lignes_utiles=lignes_utiles)

    return problemes


def ecrire_controle(problemes: list[Probleme]) -> None:
    DOSSIER_BUILD.mkdir(parents=True, exist_ok=True)

    colonnes = [
        "Fichier",
        "Ligne",
        "Niveau",
        "Type contrôle",
        "Message",
        "Valeur",
        "Action conseillée",
    ]

    with FICHIER_CONTROLE.open("w", encoding=ENCODING, newline="") as f:
        writer = csv.DictWriter(f, fieldnames=colonnes, delimiter=SEPARATEUR)
        writer.writeheader()

        for p in problemes:
            writer.writerow(
                {
                    "Fichier": p.fichier,
                    "Ligne": p.ligne,
                    "Niveau": p.niveau,
                    "Type contrôle": p.type_controle,
                    "Message": p.message,
                    "Valeur": p.valeur,
                    "Action conseillée": p.action,
                }
            )


def ecrire_rapport(
    problemes: list[Probleme],
    fichiers_lus: int,
    lignes_utiles: int,
) -> None:
    DOSSIER_LOGS.mkdir(parents=True, exist_ok=True)

    erreurs = [p for p in problemes if p.niveau == "ERREUR"]
    alertes = [p for p in problemes if p.niveau == "ALERTE"]
    infos = [p for p in problemes if p.niveau == "INFO"]

    lignes: list[str] = []
    lignes.append("# Rapport de vérification de la collecte")
    lignes.append("")
    lignes.append("## Résumé")
    lignes.append("")
    lignes.append(f"- Fichiers attendus : {len(FICHIERS_MODELES)}")
    lignes.append(f"- Fichiers lus : {fichiers_lus}")
    lignes.append(f"- Lignes de données non vides : {lignes_utiles}")
    lignes.append(f"- Erreurs : {len(erreurs)}")
    lignes.append(f"- Alertes : {len(alertes)}")
    lignes.append(f"- Informations : {len(infos)}")
    lignes.append("")
    lignes.append("## Fichiers générés")
    lignes.append("")
    lignes.append(f"- `{FICHIER_CONTROLE}`")
    lignes.append(f"- `{FICHIER_RAPPORT}`")
    lignes.append("")

    if problemes:
        lignes.append("## Détail")
        lignes.append("")

        for p in problemes:
            lignes.append(
                f"- **{p.niveau}** — `{p.fichier}`, ligne {p.ligne} — {p.message}"
            )
            if p.valeur:
                lignes.append(f"  - Valeur : `{p.valeur}`")
            if p.action:
                lignes.append(f"  - Action conseillée : {p.action}")
    else:
        lignes.append("Aucune anomalie détectée.")
        lignes.append("")

    FICHIER_RAPPORT.write_text("\n".join(lignes) + "\n", encoding="utf-8")


def afficher_resume_verification(problemes: list[Probleme]) -> None:
    erreurs = sum(1 for p in problemes if p.niveau == "ERREUR")
    alertes = sum(1 for p in problemes if p.niveau == "ALERTE")
    infos = sum(1 for p in problemes if p.niveau == "INFO")

    print("OK - Vérification de la collecte terminée.")
    print(f"Erreurs : {erreurs}")
    print(f"Alertes : {alertes}")
    print(f"Informations : {infos}")
    print("")
    print("Fichiers générés :")
    print(f"- {FICHIER_CONTROLE}")
    print(f"- {FICHIER_RAPPORT}")



def horodatage() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def lignes_non_vides(filename: str) -> tuple[list[dict[str, str]], list[str]]:
    path = DOSSIER_COLLECTE / filename

    if not path.exists():
        return [], []

    lignes, colonnes, _encoding = lire_csv(path)
    utiles = [row for row in lignes if not ligne_vide(row)]

    return utiles, colonnes


def lire_entete_technique(path: Path, defaut: list[str]) -> list[str]:
    if not path.exists() or path.stat().st_size == 0:
        return defaut

    try:
        _lignes, colonnes, _encoding = lire_csv(path)
    except Exception:
        return defaut

    if not colonnes:
        return defaut

    return colonnes


def ecrire_csv(path: Path, colonnes: list[str], lignes: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding=ENCODING, newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=colonnes,
            delimiter=SEPARATEUR,
            extrasaction="ignore",
        )
        writer.writeheader()

        for row in lignes:
            writer.writerow({col: row.get(col, "") for col in colonnes})


def sauvegarder_fichier_technique(path: Path, ts: str) -> str:
    if not path.exists():
        return ""

    destination = DOSSIER_BUILD / "backup_collecte" / ts / path.relative_to(ROOT)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, destination)

    return str(destination)


def type_export_technique(value: object) -> str:
    t = cle(value)

    if t == "CLASSE":
        return "classe"

    if t == "RESULTATS":
        return "resultats"

    return texte(value)


def actif_technique(value: object) -> str:
    if texte(value) == "":
        return "oui"

    return texte(value)


def ligne_resume(
    fichier_collecte: str,
    fichier_technique: Path,
    action: str,
    lignes_source: int,
    lignes_ecrites: int,
    commentaire: str = "",
    sauvegarde: str = "",
) -> dict[str, str]:
    return {
        "Fichier collecte": fichier_collecte,
        "Fichier technique": str(fichier_technique),
        "Action": action,
        "Lignes source utiles": str(lignes_source),
        "Lignes écrites": str(lignes_ecrites),
        "Sauvegarde": sauvegarde,
        "Commentaire": commentaire,
    }


def convertir_manifest_imports(dry_run: bool, ts: str) -> list[dict[str, str]]:
    filename = "direction_manifest_imports.csv"
    target = ROOT / "data" / "imports" / "manifest_imports.csv"

    source, _colonnes = lignes_non_vides(filename)

    if not source:
        return [
            ligne_resume(
                filename,
                target,
                "IGNORÉ_SOURCE_VIDE",
                0,
                0,
                "Aucune ligne utile dans le fichier de collecte ; fichier technique laissé inchangé.",
            )
        ]

    colonnes = ["Type", "Fichier", "Classe source", "Période", "Actif", "Commentaire"]

    lignes = []
    for row in source:
        lignes.append(
            {
                "Type": type_export_technique(row.get("Type export", "")),
                "Fichier": texte(row.get("Nom fichier", "")),
                "Classe source": texte(row.get("Classe source", "")),
                "Période": texte(row.get("Période", "")),
                "Actif": actif_technique(row.get("Actif", "")),
                "Commentaire": texte(row.get("Commentaire", "")),
            }
        )

    if dry_run:
        action = "DRY_RUN"
        sauvegarde = ""
    else:
        sauvegarde = sauvegarder_fichier_technique(target, ts)
        ecrire_csv(target, colonnes, lignes)
        action = "ÉCRIT"

    return [
        ligne_resume(
            filename,
            target,
            action,
            len(source),
            len(lignes),
            "Conversion vers le manifeste technique ProNote.",
            sauvegarde,
        )
    ]


def valeur_classe_cible(row: dict[str, str], col_technique: str) -> str:
    c = cle(col_technique)

    if c in {"CLASSE", "CLASSE CIBLE", "CLASSE DESTINATION"}:
        return texte(row.get("Classe cible", ""))

    if c in {"EFFECTIF CIBLE", "CIBLE", "EFFECTIF"}:
        return texte(row.get("Effectif cible", ""))

    if c in {"EFFECTIF MAX", "EFFECTIF MAXIMUM", "MAX", "MAXIMUM"}:
        return texte(row.get("Effectif max", ""))

    if c == "COMMENTAIRE":
        return texte(row.get("Commentaire", ""))

    if c == "NIVEAU":
        return texte(row.get("Niveau", ""))

    return ""


def convertir_classes_cibles(dry_run: bool, ts: str) -> list[dict[str, str]]:
    filename = "direction_structure_classes.csv"
    target = ROOT / "data" / "directives" / "classes_cibles.csv"

    source, _colonnes = lignes_non_vides(filename)

    if not source:
        return [
            ligne_resume(
                filename,
                target,
                "IGNORÉ_SOURCE_VIDE",
                0,
                0,
                "Aucune ligne utile dans le fichier de collecte ; fichier technique laissé inchangé.",
            )
        ]

    colonnes_defaut = ["Classe cible", "Effectif cible", "Effectif max", "Commentaire"]
    colonnes = lire_entete_technique(target, colonnes_defaut)

    lignes = []
    for row in source:
        lignes.append(
            {
                col: valeur_classe_cible(row, col)
                for col in colonnes
            }
        )

    if dry_run:
        action = "DRY_RUN"
        sauvegarde = ""
    else:
        sauvegarde = sauvegarder_fichier_technique(target, ts)
        ecrire_csv(target, colonnes, lignes)
        action = "ÉCRIT"

    return [
        ligne_resume(
            filename,
            target,
            action,
            len(source),
            len(lignes),
            "Conversion vers les classes cibles techniques.",
            sauvegarde,
        )
    ]



def premiere_valeur_non_vide(valeurs: list[str]) -> str:
    for valeur in valeurs:
        if texte(valeur) != "":
            return texte(valeur)
    return ""


def classes_jointes(classes: list[str]) -> str:
    vues: set[str] = set()
    resultat: list[str] = []

    for classe in classes:
        classe_txt = texte(classe)
        classe_cle = cle(classe_txt)

        if classe_cle == "":
            continue

        if classe_cle in vues:
            continue

        vues.add(classe_cle)
        resultat.append(classe_txt)

    return "|".join(resultat)


def valeur_options_par_classe(row: dict[str, str], col_technique: str) -> str:
    c = cle(col_technique)

    if c == "OPTION":
        return texte(row.get("Option", ""))

    if c in {"CLASSES COMPATIBLES", "CLASSE COMPATIBLE", "CLASSES"}:
        return texte(row.get("Classes compatibles", ""))

    if c == "BARRETTE":
        return texte(row.get("Barrette", ""))

    if c == "CONTRAINTE":
        return texte(row.get("Contrainte", ""))

    if c == "COMMENTAIRE":
        return texte(row.get("Commentaire", ""))

    return ""


def convertir_options_par_classe(dry_run: bool, ts: str) -> list[dict[str, str]]:
    filename = "direction_options_ouvertes.csv"
    target = ROOT / "data" / "directives" / "options_par_classe.csv"

    source, _colonnes = lignes_non_vides(filename)

    source_active = [
        row for row in source
        if est_oui(row.get("Actif", ""))
        and texte(row.get("Option", "")) != ""
        and texte(row.get("Classe compatible", "")) != ""
    ]

    if not source_active:
        return [
            ligne_resume(
                filename,
                target,
                "IGNORÉ_SOURCE_VIDE",
                len(source),
                0,
                "Aucune ligne active exploitable ; fichier technique laissé inchangé.",
            )
        ]

    groupes: dict[str, list[dict[str, str]]] = {}

    for row in source_active:
        option = cle(row.get("Option", ""))
        groupes.setdefault(option, []).append(row)

    lignes_intermediaires: list[dict[str, str]] = []

    for _option_cle, rows in groupes.items():
        option = premiere_valeur_non_vide([row.get("Option", "") for row in rows])
        classes = classes_jointes([row.get("Classe compatible", "") for row in rows])
        barrette = premiere_valeur_non_vide([row.get("Barrette", "") for row in rows])
        contrainte = premiere_valeur_non_vide([row.get("Contrainte", "") for row in rows])
        commentaire = premiere_valeur_non_vide([row.get("Commentaire", "") for row in rows])

        lignes_intermediaires.append(
            {
                "Option": option,
                "Classes compatibles": classes,
                "Barrette": barrette,
                "Contrainte": contrainte,
                "Commentaire": commentaire,
            }
        )

    lignes_intermediaires.sort(key=lambda row: cle(row.get("Option", "")))

    colonnes_defaut = ["Option", "Classes compatibles", "Barrette", "Contrainte", "Commentaire"]
    colonnes = lire_entete_technique(target, colonnes_defaut)

    lignes = [
        {
            col: valeur_options_par_classe(row, col)
            for col in colonnes
        }
        for row in lignes_intermediaires
    ]

    if dry_run:
        action = "DRY_RUN"
        sauvegarde = ""
    else:
        sauvegarde = sauvegarder_fichier_technique(target, ts)
        ecrire_csv(target, colonnes, lignes)
        action = "ÉCRIT"

    return [
        ligne_resume(
            filename,
            target,
            action,
            len(source_active),
            len(lignes),
            "Conversion vers les options compatibles par classe.",
            sauvegarde,
        )
    ]



def valeur_choix_options_source(row: dict[str, str], col_technique: str) -> str:
    c = cle(col_technique)

    options = [
        texte(row.get("Option 1", "")),
        texte(row.get("Option 2", "")),
        texte(row.get("Option 3", "")),
        texte(row.get("Option 4", "")),
    ]
    options = [opt for opt in options if opt]

    correspondances = {
        "NOM": "Nom",
        "PRENOM": "Prénom",
        "PRÉNOM": "Prénom",
        "CLASSE": "Classe actuelle",
        "CLASSE ACTUELLE": "Classe actuelle",
        "ANCIENNE CLASSE": "Classe actuelle",
        "CLASSE SOURCE": "Classe actuelle",
        "OPTION 1": "Option 1",
        "OPTION 2": "Option 2",
        "OPTION 3": "Option 3",
        "OPTION 4": "Option 4",
        "COMMENTAIRE": "Commentaire",
    }

    if c in {"OPTIONS", "OPTION", "OPTIONS CIBLE", "CHOIX"}:
        return "|".join(options)

    source_col = correspondances.get(c)

    if source_col:
        return texte(row.get(source_col, ""))

    return ""


def convertir_choix_options_source(dry_run: bool, ts: str) -> list[dict[str, str]]:
    filename = "direction_choix_options_eleves.csv"
    target = ROOT / "data" / "imports" / "choix_options_source.csv"

    source, _colonnes = lignes_non_vides(filename)

    source_active = [
        row for row in source
        if texte(row.get("Nom", "")) != ""
        or texte(row.get("Prénom", "")) != ""
        or texte(row.get("Option 1", "")) != ""
        or texte(row.get("Option 2", "")) != ""
        or texte(row.get("Option 3", "")) != ""
        or texte(row.get("Option 4", "")) != ""
    ]

    if not source_active:
        return [
            ligne_resume(
                filename,
                target,
                "IGNORÉ_SOURCE_VIDE",
                len(source),
                0,
                "Aucune ligne utile dans le fichier de collecte ; fichier technique laissé inchangé.",
            )
        ]

    colonnes_defaut = [
        "Nom",
        "Prénom",
        "Classe actuelle",
        "Option 1",
        "Option 2",
        "Option 3",
        "Option 4",
        "Commentaire",
    ]

    colonnes = lire_entete_technique(target, colonnes_defaut)

    lignes = [
        {
            col: valeur_choix_options_source(row, col)
            for col in colonnes
        }
        for row in source_active
    ]

    if dry_run:
        action = "DRY_RUN"
        sauvegarde = ""
    else:
        sauvegarde = sauvegarder_fichier_technique(target, ts)
        ecrire_csv(target, colonnes, lignes)
        action = "ÉCRIT"

    return [
        ligne_resume(
            filename,
            target,
            action,
            len(source_active),
            len(lignes),
            "Conversion vers le fichier source des choix d'options.",
            sauvegarde,
        )
    ]



def nom_complet_depuis_row(row: dict[str, str]) -> str:
    nom = texte(row.get("Nom", ""))
    prenom = texte(row.get("Prénom", ""))

    if nom and prenom:
        return f"{nom} {prenom}"

    return nom or prenom


def statut_mouvement_technique(value: object) -> str:
    t = cle(value)

    if t == "SORTANT":
        return "sortant"

    if t == "ENTRANT":
        return "entrant"

    if t == "MAINTENU":
        return "maintenu"

    return texte(value)


def valeur_entrants_sortants(row: dict[str, str], col_technique: str) -> str:
    c = cle(col_technique)
    statut = cle(row.get("Statut", ""))

    if c == "NOM":
        return texte(row.get("Nom", ""))

    if c in {"PRENOM", "PRÉNOM"}:
        return texte(row.get("Prénom", ""))

    if c in {"NOM COMPLET", "ELEVE", "ÉLÈVE"}:
        return nom_complet_depuis_row(row)

    if c in {"CLASSE ACTUELLE", "ANCIENNE CLASSE", "CLASSE SOURCE"}:
        return texte(row.get("Classe actuelle", ""))

    if c in {"STATUT", "TYPE", "MOUVEMENT", "SITUATION"}:
        return statut_mouvement_technique(row.get("Statut", ""))

    if c == "SORTANT":
        return "oui" if statut == "SORTANT" else ""

    if c == "ENTRANT":
        return "oui" if statut == "ENTRANT" else ""

    if c in {"CLASSE DEMANDEE", "CLASSE DEMANDÉE", "CLASSE CIBLE", "CLASSE DESTINATION"}:
        return texte(row.get("Classe demandée", ""))

    if c in {"CLASSE IMPOSEE", "CLASSE IMPOSÉE"}:
        return texte(row.get("Classe imposée", ""))

    if c in {"CLASSE INTERDITE", "CLASSES INTERDITES"}:
        return texte(row.get("Classe interdite", ""))

    if c == "MOTIF":
        return texte(row.get("Motif", ""))

    if c == "ACTIF":
        return actif_technique(row.get("Actif", ""))

    if c == "COMMENTAIRE":
        commentaire = texte(row.get("Commentaire", ""))
        motif = texte(row.get("Motif", ""))

        if commentaire and motif:
            return f"{motif} — {commentaire}"

        return commentaire or motif

    return ""


def convertir_entrants_sortants(dry_run: bool, ts: str) -> list[dict[str, str]]:
    filename = "vie_scolaire_mouvements_eleves.csv"
    target = ROOT / "data" / "directives" / "entrants_sortants.csv"

    source, _colonnes = lignes_non_vides(filename)

    source_active = [
        row for row in source
        if est_oui(row.get("Actif", ""))
        and (
            texte(row.get("Nom", "")) != ""
            or texte(row.get("Prénom", "")) != ""
            or texte(row.get("Statut", "")) != ""
            or texte(row.get("Classe demandée", "")) != ""
            or texte(row.get("Classe imposée", "")) != ""
        )
    ]

    if not source_active:
        return [
            ligne_resume(
                filename,
                target,
                "IGNORÉ_SOURCE_VIDE",
                len(source),
                0,
                "Aucune ligne active exploitable ; fichier technique laissé inchangé.",
            )
        ]

    colonnes_defaut = [
        "Nom",
        "Prénom",
        "Classe actuelle",
        "Statut",
        "Classe demandée",
        "Classe imposée",
        "Motif",
        "Commentaire",
    ]

    colonnes = lire_entete_technique(target, colonnes_defaut)

    lignes = [
        {
            col: valeur_entrants_sortants(row, col)
            for col in colonnes
        }
        for row in source_active
    ]

    if dry_run:
        action = "DRY_RUN"
        sauvegarde = ""
    else:
        sauvegarde = sauvegarder_fichier_technique(target, ts)
        ecrire_csv(target, colonnes, lignes)
        action = "ÉCRIT"

    return [
        ligne_resume(
            filename,
            target,
            action,
            len(source_active),
            len(lignes),
            "Conversion vers les mouvements élèves entrants/sortants.",
            sauvegarde,
        )
    ]


def contraintes_format_long(colonnes: list[str]) -> bool:
    cles = {cle(col) for col in colonnes}

    contient_type = bool(
        cles & {
            "TYPE",
            "CONTRAINTE",
            "TYPE CONTRAINTE",
            "TYPE DE CONTRAINTE",
        }
    )

    contient_valeur = bool(
        cles & {
            "VALEUR",
            "CLASSE",
            "CLASSE CONCERNEE",
            "CLASSE CONCERNÉE",
            "CLASSE CIBLE",
        }
    )

    return contient_type and contient_valeur


def valeur_contrainte_wide(row: dict[str, str], col_technique: str) -> str:
    c = cle(col_technique)

    if c == "NOM":
        return texte(row.get("Nom", ""))

    if c in {"PRENOM", "PRÉNOM"}:
        return texte(row.get("Prénom", ""))

    if c in {"NOM COMPLET", "ELEVE", "ÉLÈVE"}:
        return nom_complet_depuis_row(row)

    if c in {"CLASSE ACTUELLE", "ANCIENNE CLASSE", "CLASSE SOURCE"}:
        return texte(row.get("Classe actuelle", ""))

    if c in {"CLASSE DEMANDEE", "CLASSE DEMANDÉE"}:
        return texte(row.get("Classe demandée", ""))

    if c in {"CLASSE IMPOSEE", "CLASSE IMPOSÉE"}:
        return texte(row.get("Classe imposée", ""))

    if c in {"CLASSE INTERDITE", "CLASSES INTERDITES"}:
        return texte(row.get("Classe interdite", ""))

    if c == "MOTIF":
        return texte(row.get("Motif", ""))

    if c == "ACTIF":
        return actif_technique(row.get("Actif", ""))

    if c == "COMMENTAIRE":
        commentaire = texte(row.get("Commentaire", ""))
        motif = texte(row.get("Motif", ""))

        if commentaire and motif:
            return f"{motif} — {commentaire}"

        return commentaire or motif

    return ""


def valeur_contrainte_long(
    row: dict[str, str],
    col_technique: str,
    type_contrainte: str,
    valeur: str,
) -> str:
    c = cle(col_technique)

    if c == "NOM":
        return texte(row.get("Nom", ""))

    if c in {"PRENOM", "PRÉNOM"}:
        return texte(row.get("Prénom", ""))

    if c in {"NOM COMPLET", "ELEVE", "ÉLÈVE"}:
        return nom_complet_depuis_row(row)

    if c in {"CLASSE ACTUELLE", "ANCIENNE CLASSE", "CLASSE SOURCE"}:
        return texte(row.get("Classe actuelle", ""))

    if c in {"TYPE", "CONTRAINTE", "TYPE CONTRAINTE", "TYPE DE CONTRAINTE"}:
        return type_contrainte

    if c in {"VALEUR", "CLASSE", "CLASSE CONCERNEE", "CLASSE CONCERNÉE", "CLASSE CIBLE"}:
        return valeur

    if c in {"CLASSE IMPOSEE", "CLASSE IMPOSÉE"}:
        return valeur if cle(type_contrainte) == "CLASSE IMPOSEE" else ""

    if c in {"CLASSE INTERDITE", "CLASSES INTERDITES"}:
        return valeur if cle(type_contrainte) == "CLASSE INTERDITE" else ""

    if c == "MOTIF":
        return texte(row.get("Motif", ""))

    if c == "ACTIF":
        return actif_technique(row.get("Actif", ""))

    if c == "COMMENTAIRE":
        commentaire = texte(row.get("Commentaire", ""))
        motif = texte(row.get("Motif", ""))

        if commentaire and motif:
            return f"{motif} — {commentaire}"

        return commentaire or motif

    return ""


def convertir_contraintes_eleves(dry_run: bool, ts: str) -> list[dict[str, str]]:
    filename = "vie_scolaire_mouvements_eleves.csv"
    target = ROOT / "data" / "directives" / "contraintes_eleves.csv"

    source, _colonnes = lignes_non_vides(filename)

    source_active = [
        row for row in source
        if est_oui(row.get("Actif", ""))
        and (
            texte(row.get("Classe imposée", "")) != ""
            or texte(row.get("Classe interdite", "")) != ""
        )
    ]

    if not source_active:
        return [
            ligne_resume(
                filename,
                target,
                "IGNORÉ_SOURCE_VIDE",
                len(source),
                0,
                "Aucune contrainte de classe imposée/interdite ; fichier technique laissé inchangé.",
            )
        ]

    colonnes_defaut = [
        "Nom",
        "Prénom",
        "Classe actuelle",
        "Classe imposée",
        "Classe interdite",
        "Motif",
        "Commentaire",
    ]

    colonnes = lire_entete_technique(target, colonnes_defaut)

    lignes: list[dict[str, str]] = []

    if contraintes_format_long(colonnes):
        for row in source_active:
            classe_imposee = texte(row.get("Classe imposée", ""))
            classe_interdite = texte(row.get("Classe interdite", ""))

            if classe_imposee:
                lignes.append(
                    {
                        col: valeur_contrainte_long(
                            row,
                            col,
                            "classe imposée",
                            classe_imposee,
                        )
                        for col in colonnes
                    }
                )

            if classe_interdite:
                lignes.append(
                    {
                        col: valeur_contrainte_long(
                            row,
                            col,
                            "classe interdite",
                            classe_interdite,
                        )
                        for col in colonnes
                    }
                )
    else:
        lignes = [
            {
                col: valeur_contrainte_wide(row, col)
                for col in colonnes
            }
            for row in source_active
        ]

    if dry_run:
        action = "DRY_RUN"
        sauvegarde = ""
    else:
        sauvegarde = sauvegarder_fichier_technique(target, ts)
        ecrire_csv(target, colonnes, lignes)
        action = "ÉCRIT"

    return [
        ligne_resume(
            filename,
            target,
            action,
            len(source_active),
            len(lignes),
            "Conversion vers les contraintes élèves de classe imposée/interdite.",
            sauvegarde,
        )
    ]



def valeur_relation_eleves(row: dict[str, str], col_technique: str) -> str:
    c = cle(col_technique)

    correspondances = {
        "NOM ELEVE 1": "Nom élève 1",
        "NOM ÉLÈVE 1": "Nom élève 1",
        "NOM 1": "Nom élève 1",
        "PRENOM ELEVE 1": "Prénom élève 1",
        "PRÉNOM ÉLÈVE 1": "Prénom élève 1",
        "PRENOM ÉLÈVE 1": "Prénom élève 1",
        "PRÉNOM ELEVE 1": "Prénom élève 1",
        "PRENOM 1": "Prénom élève 1",
        "PRÉNOM 1": "Prénom élève 1",

        "NOM ELEVE 2": "Nom élève 2",
        "NOM ÉLÈVE 2": "Nom élève 2",
        "NOM 2": "Nom élève 2",
        "PRENOM ELEVE 2": "Prénom élève 2",
        "PRÉNOM ÉLÈVE 2": "Prénom élève 2",
        "PRENOM ÉLÈVE 2": "Prénom élève 2",
        "PRÉNOM ELEVE 2": "Prénom élève 2",
        "PRENOM 2": "Prénom élève 2",
        "PRÉNOM 2": "Prénom élève 2",

        "MOTIF": "Motif",
        "CONTRAINTE": "Motif",
        "COMMENTAIRE": "Commentaire",
    }

    if c in correspondances:
        return texte(row.get(correspondances[c], ""))

    if c in {"ELEVE 1", "ÉLÈVE 1", "NOM COMPLET ELEVE 1", "NOM COMPLET ÉLÈVE 1"}:
        nom = texte(row.get("Nom élève 1", ""))
        prenom = texte(row.get("Prénom élève 1", ""))
        return f"{nom} {prenom}".strip()

    if c in {"ELEVE 2", "ÉLÈVE 2", "NOM COMPLET ELEVE 2", "NOM COMPLET ÉLÈVE 2"}:
        nom = texte(row.get("Nom élève 2", ""))
        prenom = texte(row.get("Prénom élève 2", ""))
        return f"{nom} {prenom}".strip()

    if c == "ACTIF":
        return actif_technique(row.get("Actif", ""))

    return ""


def convertir_relations_eleves(
    dry_run: bool,
    ts: str,
    type_relation: str,
    target: Path,
) -> list[dict[str, str]]:
    filename = "vie_scolaire_separer_regrouper.csv"

    source, _colonnes = lignes_non_vides(filename)

    type_attendu = cle(type_relation)

    source_active = [
        row for row in source
        if est_oui(row.get("Actif", ""))
        and cle(row.get("Type", "")) == type_attendu
        and (
            texte(row.get("Nom élève 1", "")) != ""
            or texte(row.get("Prénom élève 1", "")) != ""
            or texte(row.get("Nom élève 2", "")) != ""
            or texte(row.get("Prénom élève 2", "")) != ""
        )
    ]

    if not source_active:
        return [
            ligne_resume(
                filename,
                target,
                "IGNORÉ_SOURCE_VIDE",
                len(source),
                0,
                f"Aucune ligne active de type {type_relation} ; fichier technique laissé inchangé.",
            )
        ]

    colonnes_defaut = [
        "Nom élève 1",
        "Prénom élève 1",
        "Nom élève 2",
        "Prénom élève 2",
        "Motif",
        "Commentaire",
    ]

    colonnes = lire_entete_technique(target, colonnes_defaut)

    lignes = [
        {
            col: valeur_relation_eleves(row, col)
            for col in colonnes
        }
        for row in source_active
    ]

    if dry_run:
        action = "DRY_RUN"
        sauvegarde = ""
    else:
        sauvegarde = sauvegarder_fichier_technique(target, ts)
        ecrire_csv(target, colonnes, lignes)
        action = "ÉCRIT"

    return [
        ligne_resume(
            filename,
            target,
            action,
            len(source_active),
            len(lignes),
            f"Conversion vers les élèves à {type_relation}.",
            sauvegarde,
        )
    ]


def convertir_eleves_a_separer(dry_run: bool, ts: str) -> list[dict[str, str]]:
    return convertir_relations_eleves(
        dry_run=dry_run,
        ts=ts,
        type_relation="séparer",
        target=ROOT / "data" / "directives" / "eleves_a_separer.csv",
    )


def convertir_eleves_a_regrouper(dry_run: bool, ts: str) -> list[dict[str, str]]:
    return convertir_relations_eleves(
        dry_run=dry_run,
        ts=ts,
        type_relation="regrouper",
        target=ROOT / "data" / "directives" / "eleves_a_regrouper.csv",
    )



def type_suivi_technique(value: object) -> str:
    t = cle(value)

    if t == "ULIS":
        return "ULIS"

    if t in {"NOTIFICATION", "NOTIFIE", "NOTIFIÉ", "ELEVE NOTIFIE", "ÉLÈVE NOTIFIÉ"}:
        return "notification"

    if t == "PAP":
        return "PAP"

    if t == "PAI":
        return "PAI"

    if t == "PPRE":
        return "PPRE"

    if t == "AUTRE":
        return "autre"

    return texte(value)


def oui_si_type_suivi(row: dict[str, str], type_attendu: str) -> str:
    return "oui" if cle(row.get("Type suivi", "")) == cle(type_attendu) else ""


def valeur_suivi_ulis(row: dict[str, str], col_technique: str) -> str:
    c = cle(col_technique)

    if c == "NOM":
        return texte(row.get("Nom", ""))

    if c in {"PRENOM", "PRÉNOM"}:
        return texte(row.get("Prénom", ""))

    if c in {"NOM COMPLET", "ELEVE", "ÉLÈVE"}:
        nom = texte(row.get("Nom", ""))
        prenom = texte(row.get("Prénom", ""))
        return f"{nom} {prenom}".strip()

    if c in {"CLASSE ACTUELLE", "ANCIENNE CLASSE", "CLASSE SOURCE"}:
        return texte(row.get("Classe actuelle", ""))

    if c in {
        "CLASSE PRECONISEE",
        "CLASSE PRÉCONISÉE",
        "CLASSE CONSEILLEE",
        "CLASSE CONSEILLÉE",
        "CLASSE SOUHAITEE",
        "CLASSE SOUHAITÉE",
    }:
        return texte(row.get("Classe préconisée", ""))

    if c in {"TYPE SUIVI", "TYPE DE SUIVI", "SUIVI", "DISPOSITIF", "TYPE"}:
        return type_suivi_technique(row.get("Type suivi", ""))

    if c == "ULIS":
        return oui_si_type_suivi(row, "ULIS")

    if c in {"NOTIFICATION", "NOTIFIE", "NOTIFIÉ", "ELEVE NOTIFIE", "ÉLÈVE NOTIFIÉ"}:
        return oui_si_type_suivi(row, "notification")

    if c == "PAP":
        return oui_si_type_suivi(row, "PAP")

    if c == "PAI":
        return oui_si_type_suivi(row, "PAI")

    if c == "PPRE":
        return oui_si_type_suivi(row, "PPRE")

    if c in {"PRECONISATION", "PRÉCONISATION", "PRECONISATIONS", "PRÉCONISATIONS", "VIGILANCE"}:
        return texte(row.get("Préconisation", ""))

    if c == "ACTIF":
        return actif_technique(row.get("Actif", ""))

    if c == "COMMENTAIRE":
        morceaux = []

        type_suivi = type_suivi_technique(row.get("Type suivi", ""))
        preconisation = texte(row.get("Préconisation", ""))
        commentaire = texte(row.get("Commentaire", ""))

        if type_suivi:
            morceaux.append(type_suivi)
        if preconisation:
            morceaux.append(preconisation)
        if commentaire:
            morceaux.append(commentaire)

        return " — ".join(morceaux)

    return ""


def convertir_suivis_ulis_notifies(dry_run: bool, ts: str) -> list[dict[str, str]]:
    filename = "suivis_ulis_notifies.csv"
    target = ROOT / "data" / "directives" / "ulis_notifies.csv"

    source, _colonnes = lignes_non_vides(filename)

    source_active = [
        row for row in source
        if est_oui(row.get("Actif", ""))
        and (
            texte(row.get("Nom", "")) != ""
            or texte(row.get("Prénom", "")) != ""
            or texte(row.get("Type suivi", "")) != ""
            or texte(row.get("Préconisation", "")) != ""
        )
    ]

    if not source_active:
        return [
            ligne_resume(
                filename,
                target,
                "IGNORÉ_SOURCE_VIDE",
                len(source),
                0,
                "Aucune ligne active exploitable ; fichier technique laissé inchangé.",
            )
        ]

    colonnes_defaut = [
        "Nom",
        "Prénom",
        "Classe actuelle",
        "Type suivi",
        "Préconisation",
        "Commentaire",
    ]

    colonnes = lire_entete_technique(target, colonnes_defaut)

    lignes = [
        {
            col: valeur_suivi_ulis(row, col)
            for col in colonnes
        }
        for row in source_active
    ]

    if dry_run:
        action = "DRY_RUN"
        sauvegarde = ""
    else:
        sauvegarde = sauvegarder_fichier_technique(target, ts)
        ecrire_csv(target, colonnes, lignes)
        action = "ÉCRIT"

    return [
        ligne_resume(
            filename,
            target,
            action,
            len(source_active),
            len(lignes),
            "Conversion vers les élèves ULIS/notifiés ou suivis.",
            sauvegarde,
        )
    ]


def ecrire_resume_conversion(lignes: list[dict[str, str]]) -> None:
    DOSSIER_BUILD.mkdir(parents=True, exist_ok=True)

    colonnes = [
        "Fichier collecte",
        "Fichier technique",
        "Action",
        "Lignes source utiles",
        "Lignes écrites",
        "Sauvegarde",
        "Commentaire",
    ]

    ecrire_csv(FICHIER_RESUME_CONVERSION, colonnes, lignes)


def convertir_collecte(dry_run: bool = False) -> list[dict[str, str]]:
    problemes = verifier_collecte()
    erreurs = [p for p in problemes if p.niveau == "ERREUR"]

    if erreurs:
        print("ERREUR - Conversion interrompue.")
        print(f"Erreurs détectées dans la collecte : {len(erreurs)}")
        print("")
        print("Consulter :")
        print(f"- {FICHIER_CONTROLE}")
        print(f"- {FICHIER_RAPPORT}")
        raise SystemExit(1)

    ts = horodatage()
    resume: list[dict[str, str]] = []

    resume.extend(convertir_manifest_imports(dry_run=dry_run, ts=ts))
    resume.extend(convertir_classes_cibles(dry_run=dry_run, ts=ts))
    resume.extend(convertir_options_par_classe(dry_run=dry_run, ts=ts))
    resume.extend(convertir_choix_options_source(dry_run=dry_run, ts=ts))
    resume.extend(convertir_entrants_sortants(dry_run=dry_run, ts=ts))
    resume.extend(convertir_contraintes_eleves(dry_run=dry_run, ts=ts))
    resume.extend(convertir_eleves_a_separer(dry_run=dry_run, ts=ts))
    resume.extend(convertir_eleves_a_regrouper(dry_run=dry_run, ts=ts))
    resume.extend(convertir_suivis_ulis_notifies(dry_run=dry_run, ts=ts))

    ecrire_resume_conversion(resume)

    print("OK - Conversion de la collecte terminée.")
    print(f"Mode dry-run : {'oui' if dry_run else 'non'}")
    print("")
    print("Fichiers générés :")
    print(f"- {FICHIER_CONTROLE}")
    print(f"- {FICHIER_RAPPORT}")
    print(f"- {FICHIER_RESUME_CONVERSION}")
    print("")
    print("Résumé :")

    for row in resume:
        try:
            cible = Path(row["Fichier technique"]).relative_to(ROOT)
        except ValueError:
            cible = row["Fichier technique"]
        print(
            f"- {row['Fichier collecte']} → {cible} → {row['Action']} "
            f"({row['Lignes écrites']} ligne(s) écrite(s))"
        )

    return resume


def construire_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Gestion des fichiers de collecte user friendly."
    )

    subparsers = parser.add_subparsers(dest="commande", required=True)

    parser_init = subparsers.add_parser(
        "init-modeles",
        help="Créer les dossiers et CSV vierges de collecte.",
    )
    parser_init.add_argument(
        "--force",
        action="store_true",
        help="Réécrire les modèles même s'ils existent déjà.",
    )

    subparsers.add_parser(
        "verifier",
        help="Vérifier les fichiers de data/collecte sans convertir.",
    )

    parser_convertir = subparsers.add_parser(
        "convertir",
        help="Vérifier puis convertir les fichiers de collecte vers les fichiers techniques.",
    )
    parser_convertir.add_argument(
        "--dry-run",
        action="store_true",
        help="Simuler la conversion sans écrire les fichiers techniques.",
    )

    return parser


def main() -> None:
    parser = construire_parser()
    args = parser.parse_args()

    if args.commande == "init-modeles":
        init_modeles(force=args.force)
        return

    if args.commande == "verifier":
        problemes = verifier_collecte()
        afficher_resume_verification(problemes)
        return

    if args.commande == "convertir":
        convertir_collecte(dry_run=args.dry_run)
        return

    parser.error(f"Commande inconnue : {args.commande}")


if __name__ == "__main__":
    main()
