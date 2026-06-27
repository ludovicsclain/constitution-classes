from __future__ import annotations

import argparse
import csv
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "data" / "projets" / "projets.csv"
SEP = ";"
ENC = "utf-8-sig"

COLLECTE_FILES = {
    "direction_manifest_imports.csv": ["Type export", "Nom fichier", "Classe source", "Période", "Actif", "Commentaire"],
    "direction_structure_classes.csv": ["Niveau", "Classe cible", "Effectif cible", "Effectif max", "Commentaire"],
    "direction_options_ouvertes.csv": ["Niveau", "Option", "Classe compatible", "Barrette", "Contrainte", "Actif", "Commentaire"],
    "direction_choix_options_eleves.csv": ["Nom", "Prénom", "Classe actuelle", "Option 1", "Option 2", "Option 3", "Option 4", "Commentaire"],
    "vie_scolaire_mouvements_eleves.csv": ["Nom", "Prénom", "Classe actuelle", "Statut", "Classe demandée", "Classe imposée", "Classe interdite", "Motif", "Actif", "Commentaire"],
    "vie_scolaire_separer_regrouper.csv": ["Type", "Nom élève 1", "Prénom élève 1", "Nom élève 2", "Prénom élève 2", "Motif", "Actif", "Commentaire"],
    "suivis_ulis_notifies.csv": ["Nom", "Prénom", "Classe actuelle", "Type suivi", "Classe préconisée", "Préconisation", "Actif", "Commentaire"],
}

TECH_HEADERS = {
    "data/imports/manifest_imports.csv": ["Type", "Fichier", "Classe source", "Période", "Actif", "Commentaire"],
    "data/imports/choix_options_source.csv": ["Nom", "Prénom", "Classe", "Options", "Classe imposée", "Classes interdites", "Commentaire"],
    "data/imports/ajustements_manuels.csv": ["Nom", "Prénom", "Nom complet", "Classe automatique attendue", "Classe demandée", "Motif", "Auteur", "Actif", "Commentaire"],
    "data/directives/classes_cibles.csv": ["Classe", "Effectif cible", "Effectif max", "Filles min", "Filles max", "Garçons min", "Garçons max", "Commentaire"],
    "data/directives/options_par_classe.csv": ["Option", "Classes compatibles", "Barrette", "Contrainte", "Commentaire"],
    "data/directives/choix_options_cible.csv": ["Niveau cible", "Nom", "Prénom", "Options cible", "Classe imposée", "Classes interdites", "Commentaire"],
    "data/directives/entrants_sortants.csv": ["Nom", "Prénom", "Statut", "Sexe", "Date de naissance", "Classe demandée", "Options 5e", "Commentaire"],
    "data/directives/contraintes_eleves.csv": ["Nom", "Prénom", "Classe imposée", "Classes interdites", "Priorité", "Commentaire"],
    "data/directives/eleves_a_separer.csv": ["Nom 1", "Prénom 1", "Nom 2", "Prénom 2", "Contrainte", "Commentaire"],
    "data/directives/eleves_a_regrouper.csv": ["Nom 1", "Prénom 1", "Nom 2", "Prénom 2", "Contrainte", "Commentaire"],
    "data/directives/ulis_notifies.csv": ["Nom", "Prénom", "Classe préconisée", "Commentaire"],
    "data/directives/commentaires_eleves.csv": ["Nom", "Prénom", "Commentaire"],
}

CLASSES_SOURCE = {
    "DEMO 6A": [
        ("ALPHA", "Alice", "F", "", ""),
        ("BRAVO", "Benoit", "M", "FOOTBALL", ""),
        ("CHARLES", "Chloé", "F", "LCA LATIN", ""),
        ("DURABLE", "Dorian", "M", "ANGLAIS LV1", ""),
        ("ELAN", "Eva", "F", "", ""),
        ("FLEUR", "Farid", "M", "LLC ANGLAIS", ""),
        ("GIVRE", "Gael", "M", "", ""),
        ("HORIZON", "Hana", "F", "", "PAI"),
    ],
    "DEMO 6B": [
        ("IRIS", "Ines", "F", "LCA LATIN", ""),
        ("JASMIN", "Jules", "M", "LV1 ESPAGNOL", ""),
        ("KAYAK", "Kenza", "F", "FOOTBALL", ""),
        ("LUMEN", "Liam", "M", "", "PAP"),
        ("MISTRAL", "Mila", "F", "", ""),
        ("NOVA", "Noe", "M", "LCA LATIN", ""),
        ("ORAGE", "Omar", "M", "", ""),
        ("PLUME", "Paula", "F", "", ""),
    ],
    "DEMO 6C": [
        ("QUARTZ", "Quentin", "M", "LLC ANGLAIS", ""),
        ("RIVAGE", "Rose", "F", "LV1 ESPAGNOL", ""),
        ("SABLE", "Sami", "M", "LCA LATIN", ""),
        ("TILLEUL", "Tara", "F", "FOOTBALL", ""),
        ("URBAN", "Ugo", "M", "", "PPRE"),
        ("VIOLETTE", "Vera", "F", "", "ULIS"),
        ("WAGON", "Walid", "M", "", ""),
        ("YLANG", "Yasmine", "F", "", ""),
    ],
}

RESULTS = {
    "ALPHA": 13.4, "BRAVO": 11.2, "CHARLES": 15.1, "DURABLE": 9.8,
    "ELAN": 14.2, "FLEUR": 12.6, "GIVRE": 10.1, "HORIZON": 16.2,
    "IRIS": 13.7, "JASMIN": 8.9, "KAYAK": 12.3, "LUMEN": 10.7,
    "MISTRAL": 15.5, "NOVA": 11.6, "ORAGE": 13.1, "PLUME": 9.5,
    "QUARTZ": 12.8, "RIVAGE": 14.8, "SABLE": 10.4, "TILLEUL": 11.9,
    "URBAN": 13.9, "VIOLETTE": 15.8, "WAGON": 9.2, "YLANG": 12.1,
}


def write_csv(path: Path, headers: list[str], rows: list[dict[str, object]] | list[list[object]] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding=ENC, newline="") as f:
        writer = csv.writer(f, delimiter=SEP)
        writer.writerow(headers)
        if rows:
            if isinstance(rows[0], dict):
                for row in rows:  # type: ignore[union-attr]
                    writer.writerow([row.get(h, "") for h in headers])
            else:
                writer.writerows(rows)  # type: ignore[arg-type]


def read_registry() -> list[dict[str, str]]:
    with REGISTRY.open("r", encoding=ENC, newline="") as f:
        return list(csv.DictReader(f, delimiter=SEP))


def project_path(project: str) -> Path:
    for row in read_registry():
        if (row.get("Projet") or "").strip() == project:
            raw = Path((row.get("Chemin") or "").strip())
            return raw if raw.is_absolute() else (ROOT / raw).resolve()
    raise SystemExit(f"Projet introuvable dans {REGISTRY} : {project}")


def clean_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    for item in path.iterdir():
        if item.name == ".keep":
            continue
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()


def reset_project(target: Path) -> None:
    for rel in [
        "build",
        "logs",
        "sorties/classes",
        "data/pronote/classes",
        "data/pronote/resultats",
    ]:
        clean_dir(target / rel)

    for rel in ["data/collecte", "data/imports", "data/directives", "sorties", "sorties/classes"]:
        (target / rel).mkdir(parents=True, exist_ok=True)

    for filename, headers in COLLECTE_FILES.items():
        write_csv(target / "data" / "collecte" / filename, headers, [])

    for rel, headers in TECH_HEADERS.items():
        write_csv(target / rel, headers, [])


def class_filename(classe_source: str) -> str:
    return classe_source.lower().replace(" ", "_") + "_classes.csv"


def result_filename(classe_source: str) -> str:
    return classe_source.lower().replace(" ", "_") + "_resultats_s1.csv"


def write_pronote_classes(target: Path) -> None:
    headers = [
        "Élèves", "Encouragement/Valorisation", "Né(e) le", "Sexe", "Adresse E-mail",
        "Entrée", "Sortie", "Projet d'accompagnement", "Classe de rattachement", "Tuteur",
        "Cnx Ele.", "Cnx Resp.", "Option 1", "Option 2", "Option 3", "Régime",
    ]

    for classe_source, pupils in CLASSES_SOURCE.items():
        rows = []
        for idx, (nom, prenom, sexe, option1, projet) in enumerate(pupils, start=1):
            rows.append({
                "Élèves": f"{nom} {prenom}",
                "Encouragement/Valorisation": "",
                "Né(e) le": f"{idx:02d}/01/2012",
                "Sexe": sexe,
                "Adresse E-mail": "",
                "Entrée": "",
                "Sortie": "",
                "Projet d'accompagnement": projet,
                "Classe de rattachement": classe_source,
                "Tuteur": "",
                "Cnx Ele.": "",
                "Cnx Resp.": "",
                "Option 1": option1,
                "Option 2": "",
                "Option 3": "",
                "Régime": "DP",
            })
        write_csv(target / "data" / "pronote" / "classes" / class_filename(classe_source), headers, rows)


def note_parts(base: float) -> tuple[float, float, float, float, float, float]:
    return (
        round(base + 0.3, 1),
        round(base - 0.2, 1),
        round(base + 0.1, 1),
        round(base - 0.4, 1),
        round(base + 0.2, 1),
        round(base, 1),
    )


def write_pronote_resultats(target: Path) -> None:
    h0 = ["Élèves", "moyenne", "", "", "", "", "", ""]
    h1 = ["", "", "FRANC", "MATHS", "AGL1", "HI-GE", "PH-CH", "SVT"]
    h2 = ["", "", "Moy", "Moy", "Moy", "Moy", "Moy", "Moy"]

    for classe_source, pupils in CLASSES_SOURCE.items():
        rows = [h0, h1, h2]
        for nom, prenom, _sexe, _option1, _projet in pupils:
            base = RESULTS[nom]
            notes = note_parts(base)
            rows.append([f"{nom} {prenom}", str(base).replace(".", ","), *[str(n).replace(".", ",") for n in notes]])

        path = target / "data" / "pronote" / "resultats" / result_filename(classe_source)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding=ENC, newline="") as f:
            csv.writer(f, delimiter=SEP).writerows(rows)


def write_collecte(target: Path) -> None:
    manifest = []
    for classe in CLASSES_SOURCE:
        manifest.append({"Type export": "classe", "Nom fichier": class_filename(classe), "Classe source": classe, "Période": "", "Actif": "oui", "Commentaire": "Démo synthétique"})
        manifest.append({"Type export": "resultats", "Nom fichier": result_filename(classe), "Classe source": classe, "Période": "S1", "Actif": "oui", "Commentaire": "Démo synthétique"})
    write_csv(target / "data/collecte/direction_manifest_imports.csv", COLLECTE_FILES["direction_manifest_imports.csv"], manifest)

    classes = [
        {"Niveau": "DEMO", "Classe cible": "DEMO A", "Effectif cible": 8, "Effectif max": 9, "Commentaire": "Classe cible démonstration"},
        {"Niveau": "DEMO", "Classe cible": "DEMO B", "Effectif cible": 8, "Effectif max": 9, "Commentaire": "Classe cible démonstration"},
        {"Niveau": "DEMO", "Classe cible": "DEMO C", "Effectif cible": 8, "Effectif max": 9, "Commentaire": "Classe cible démonstration"},
    ]
    write_csv(target / "data/collecte/direction_structure_classes.csv", COLLECTE_FILES["direction_structure_classes.csv"], classes)

    options = [
        ("FOOTBALL", "DEMO A", "FOOT"),
        ("FOOTBALL", "DEMO B", "FOOT"),
        ("LV1 ESPAGNOL", "DEMO B", "LV1_ESP"),
        ("LCA LATIN", "DEMO A", "LCA"),
        ("LCA LATIN", "DEMO C", "LCA"),
        ("LLC ANGLAIS", "DEMO C", "LLC"),
    ]
    option_rows = [
        {"Niveau": "DEMO", "Option": opt, "Classe compatible": cls, "Barrette": bar, "Contrainte": "dure", "Actif": "oui", "Commentaire": "Démo"}
        for opt, cls, bar in options
    ]
    write_csv(target / "data/collecte/direction_options_ouvertes.csv", COLLECTE_FILES["direction_options_ouvertes.csv"], option_rows)

    choix = [
        ("BRAVO", "Benoit", "DEMO 6A", "FOOTBALL", "", "", "", "option issue collecte"),
        ("ELAN", "Eva", "DEMO 6A", "LV1 ESPAGNOL", "", "", "", "option issue collecte"),
        ("IRIS", "Ines", "DEMO 6B", "LCA LATIN", "LLC ANGLAIS", "", "", "profil combiné très contraint"),
        ("JASMIN", "Jules", "DEMO 6B", "LV1 ESPAGNOL", "", "", "", "option issue collecte"),
        ("KAYAK", "Kenza", "DEMO 6B", "FOOTBALL", "", "", "", "option issue collecte"),
        ("QUARTZ", "Quentin", "DEMO 6C", "LLC ANGLAIS", "", "", "", "option issue collecte"),
        ("RIVAGE", "Rose", "DEMO 6C", "LV1 ESPAGNOL", "", "", "", "option issue collecte"),
        ("TILLEUL", "Tara", "DEMO 6C", "FOOTBALL", "", "", "", "option issue collecte"),
    ]
    choix_rows = [dict(zip(COLLECTE_FILES["direction_choix_options_eleves.csv"], row)) for row in choix]
    write_csv(target / "data/collecte/direction_choix_options_eleves.csv", COLLECTE_FILES["direction_choix_options_eleves.csv"], choix_rows)

    mouvements = [
        {"Nom": "GIVRE", "Prénom": "Gael", "Classe actuelle": "DEMO 6A", "Statut": "sortant", "Classe demandée": "", "Classe imposée": "", "Classe interdite": "", "Motif": "Départ établissement", "Actif": "oui", "Commentaire": "Cas sortant"},
        {"Nom": "ZEN", "Prénom": "Zoe", "Classe actuelle": "", "Statut": "entrant", "Classe demandée": "DEMO C", "Classe imposée": "", "Classe interdite": "", "Motif": "Arrivée établissement", "Actif": "oui", "Commentaire": "Cas entrant"},
        {"Nom": "ORAGE", "Prénom": "Omar", "Classe actuelle": "DEMO 6B", "Statut": "maintenu", "Classe demandée": "", "Classe imposée": "DEMO A", "Classe interdite": "", "Motif": "Contrainte de démonstration", "Actif": "oui", "Commentaire": "Contrainte technique documentée"},
        {"Nom": "PLUME", "Prénom": "Paula", "Classe actuelle": "DEMO 6B", "Statut": "maintenu", "Classe demandée": "", "Classe imposée": "", "Classe interdite": "DEMO B", "Motif": "Classe à éviter", "Actif": "oui", "Commentaire": "Contrainte technique documentée"},
        {"Nom": "VIOLETTE", "Prénom": "Vera", "Classe actuelle": "DEMO 6C", "Statut": "maintenu", "Classe demandée": "", "Classe imposée": "DEMO C", "Classe interdite": "", "Motif": "Préconisation ULIS sécurisée", "Actif": "oui", "Commentaire": "Contrainte issue de la collecte"},
    ]
    write_csv(target / "data/collecte/vie_scolaire_mouvements_eleves.csv", COLLECTE_FILES["vie_scolaire_mouvements_eleves.csv"], mouvements)

    relations = [
        {"Type": "séparer", "Nom élève 1": "ELAN", "Prénom élève 1": "Eva", "Nom élève 2": "FLEUR", "Prénom élève 2": "Farid", "Motif": "Démonstration séparation", "Actif": "oui", "Commentaire": "Options différentes"},
        {"Type": "regrouper", "Nom élève 1": "FLEUR", "Prénom élève 1": "Farid", "Nom élève 2": "QUARTZ", "Prénom élève 2": "Quentin", "Motif": "Démonstration regroupement", "Actif": "oui", "Commentaire": "Même option LLC"},
    ]
    write_csv(target / "data/collecte/vie_scolaire_separer_regrouper.csv", COLLECTE_FILES["vie_scolaire_separer_regrouper.csv"], relations)

    suivis = [
        {"Nom": "VIOLETTE", "Prénom": "Vera", "Classe actuelle": "DEMO 6C", "Type suivi": "ULIS", "Classe préconisée": "DEMO C", "Préconisation": "Maintenir un repère stable", "Actif": "oui", "Commentaire": "Démo ULIS"},
        {"Nom": "HORIZON", "Prénom": "Hana", "Classe actuelle": "DEMO 6A", "Type suivi": "PAI", "Classe préconisée": "", "Préconisation": "Vigilance santé", "Actif": "oui", "Commentaire": "Démo PAI"},
    ]
    write_csv(target / "data/collecte/suivis_ulis_notifies.csv", COLLECTE_FILES["suivis_ulis_notifies.csv"], suivis)


def creer(project: str) -> None:
    target = project_path(project)
    if not target.exists():
        raise SystemExit(f"Le dossier projet n'existe pas : {target}")

    reset_project(target)
    write_pronote_classes(target)
    write_pronote_resultats(target)
    write_collecte(target)

    subprocess.run([sys.executable, "scripts/outils/collecte.py", "verifier"], cwd=target, check=True)
    subprocess.run([sys.executable, "scripts/outils/collecte.py", "convertir"], cwd=target, check=True)

    print("")
    print(f"OK - Jeu de démonstration généré : {project}")
    print(f"Chemin : {target}")
    print("À lancer depuis le projet central avec :")
    print(f"python scripts/outils/projets.py run {project}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Génère un jeu de démonstration synthétique.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_creer = sub.add_parser("creer", help="Créer ou réinitialiser un projet DEMO")
    p_creer.add_argument("projet", nargs="?", default="DEMO", help="Identifiant projet dans data/projets/projets.csv")

    args = parser.parse_args()

    if args.command == "creer":
        creer(args.projet)


if __name__ == "__main__":
    main()
