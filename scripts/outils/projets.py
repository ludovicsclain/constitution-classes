from __future__ import annotations

import argparse
import csv
import py_compile
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
FICHIER_PROJETS = ROOT / "data" / "projets" / "projets.csv"

COLONNES_PROJETS = ["Projet", "Niveau", "Chemin", "Actif", "Commentaire"]

FICHIERS_DIRECTIVES_PARTAGEES = [
    "mapping_options.csv",
    "matieres_base.csv",
]

FICHIERS_IMPORTS_A_CREER_SI_ABSENTS = {
    "ajustements_manuels.csv": (
        "Nom;Prénom;Nom complet;Classe automatique attendue;Classe demandée;"
        "Motif;Auteur;Actif;Commentaire\n"
    ),
    "manifest_imports.csv": "Type;Fichier;Classe source;Période;Actif;Commentaire\n",
}


def texte(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


def est_actif(value: object) -> bool:
    key = texte(value).lower()

    if not key:
        return True

    return key not in {"non", "n", "no", "false", "faux", "0"}


def lire_csv_semicolon(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise SystemExit(f"Fichier introuvable : {path}")

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter=";")
        return [
            {texte(k): texte(v) for k, v in row.items()}
            for row in reader
        ]


def ecrire_csv_semicolon(path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, delimiter=";", fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({col: texte(row.get(col, "")) for col in fieldnames})


def initialiser_registre() -> None:
    if FICHIER_PROJETS.exists():
        print(f"OK - Registre déjà présent : {FICHIER_PROJETS}")
        return

    rows = [
        {
            "Projet": "4e",
            "Niveau": "4e",
            "Chemin": "../constitution-classes-4e",
            "Actif": "oui",
            "Commentaire": "Jeu de validation 4e",
        },
        {
            "Projet": "5e_VALIDE",
            "Niveau": "5e",
            "Chemin": "../constitution-classes-5e_VALIDE",
            "Actif": "oui",
            "Commentaire": "Jeu de validation 5e",
        },
    ]

    ecrire_csv_semicolon(FICHIER_PROJETS, rows, COLONNES_PROJETS)
    print(f"OK - Registre créé : {FICHIER_PROJETS}")


def lire_projets(actifs_seulement: bool = True) -> list[dict[str, str]]:
    rows = lire_csv_semicolon(FICHIER_PROJETS)

    projets: list[dict[str, str]] = []

    for row in rows:
        for col in COLONNES_PROJETS:
            row.setdefault(col, "")

        if actifs_seulement and not est_actif(row.get("Actif", "")):
            continue

        if not texte(row.get("Projet", "")):
            continue

        projets.append(row)

    return projets


def chemin_projet(row: dict[str, str]) -> Path:
    raw = texte(row.get("Chemin", ""))

    if not raw:
        raise SystemExit(f"Chemin non renseigné pour le projet {row.get('Projet', '')}")

    path = Path(raw)

    if not path.is_absolute():
        path = ROOT / path

    return path.resolve()


def trouver_projets(noms: list[str], actifs_seulement: bool = True) -> list[dict[str, str]]:
    projets = lire_projets(actifs_seulement=actifs_seulement)

    if not noms:
        return projets

    par_nom = {texte(p["Projet"]): p for p in projets}
    manquants = [nom for nom in noms if nom not in par_nom]

    if manquants:
        disponibles = ", ".join(sorted(par_nom))
        raise SystemExit(
            f"Projet(s) introuvable(s) : {', '.join(manquants)}\n"
            f"Projets disponibles : {disponibles}"
        )

    return [par_nom[nom] for nom in noms]


def meme_fichier(src: Path, dst: Path) -> bool:
    if not dst.exists():
        return False

    try:
        return src.samefile(dst)
    except OSError:
        return src.resolve() == dst.resolve()


def copier_fichier(src: Path, dst: Path) -> bool:
    if not src.exists():
        return False

    dst.parent.mkdir(parents=True, exist_ok=True)

    if meme_fichier(src, dst):
        return False

    shutil.copy2(src, dst)
    return True


def copier_scripts(projet_path: Path) -> int:
    total = 0

    destinations = [
        ("scripts/*.py", projet_path / "scripts"),
        ("scripts/lib/*.py", projet_path / "scripts" / "lib"),
        ("scripts/outils/*.py", projet_path / "scripts" / "outils"),
    ]

    for pattern, dst_dir in destinations:
        dst_dir.mkdir(parents=True, exist_ok=True)

        for src in ROOT.glob(pattern):
            if not src.is_file():
                continue

            dst = dst_dir / src.name

            if meme_fichier(src, dst):
                continue

            shutil.copy2(src, dst)
            total += 1

    return total


def copier_modeles_a_transmettre(projet_path: Path) -> int:
    total = 0

    src_dir = ROOT / "modeles_a_transmettre"
    dst_dir = projet_path / "modeles_a_transmettre"

    if not src_dir.exists():
        return 0

    dst_dir.mkdir(parents=True, exist_ok=True)

    for src in sorted(src_dir.glob("*.csv")):
        if not src.is_file():
            continue

        dst = dst_dir / src.name

        if copier_fichier(src, dst):
            total += 1

    keep = dst_dir / ".keep"
    if not keep.exists():
        keep.write_text("", encoding="utf-8")

    return total


def creer_fichiers_minimaux(projet_path: Path) -> None:
    dossiers = [
        "build",
        "logs",
        "sorties",
        "sorties/classes",
        "data/imports",
        "data/collecte",
        "data/pronote/classes",
        "data/pronote/resultats",
        "data/directives",
        "modeles_a_transmettre",
    ]

    for dossier in dossiers:
        path = projet_path / dossier
        path.mkdir(parents=True, exist_ok=True)
        keep = path / ".keep"
        if not keep.exists():
            keep.write_text("", encoding="utf-8")

    for filename, contenu in FICHIERS_IMPORTS_A_CREER_SI_ABSENTS.items():
        path = projet_path / "data" / "imports" / filename
        entete_attendue = contenu.splitlines()[0]
        colonnes_attendues = set(entete_attendue.split(";"))

        if not path.exists() or path.stat().st_size == 0:
            path.write_text(contenu, encoding="utf-8-sig")
            continue

        try:
            premiere_ligne = path.read_text(encoding="utf-8-sig").splitlines()[0]
        except Exception:
            backup = path.with_suffix(path.suffix + ".bak")
            path.replace(backup)
            path.write_text(contenu, encoding="utf-8-sig")
            continue

        colonnes_presentes = set(premiere_ligne.split(";"))

        if not colonnes_attendues.issubset(colonnes_presentes):
            backup = path.with_name(path.name + ".bak")
            if not backup.exists():
                path.replace(backup)
            path.write_text(contenu, encoding="utf-8-sig")


def synchroniser_projet(row: dict[str, str]) -> None:
    nom = texte(row["Projet"])
    niveau = texte(row.get("Niveau", ""))
    projet_path = chemin_projet(row)

    if not projet_path.exists():
        raise SystemExit(f"Le dossier du projet {nom} est introuvable : {projet_path}")

    creer_fichiers_minimaux(projet_path)

    nb_scripts = copier_scripts(projet_path)

    run_src = ROOT / "run.sh"
    run_dst = projet_path / "run.sh"
    if copier_fichier(run_src, run_dst):
        run_dst.chmod(run_dst.stat().st_mode | 0o111)

    nb_directives = 0
    for filename in FICHIERS_DIRECTIVES_PARTAGEES:
        src = ROOT / "data" / "directives" / filename
        dst = projet_path / "data" / "directives" / filename
        if copier_fichier(src, dst):
            nb_directives += 1

    nb_modeles = copier_modeles_a_transmettre(projet_path)

    print(f"OK - Projet synchronisé : {nom} ({niveau})")
    print(f"  Chemin : {projet_path}")
    print(f"  Scripts copiés : {nb_scripts}")
    print(f"  Directives partagées copiées : {nb_directives}")
    print(f"  Modèles de collecte copiés : {nb_modeles}")


def lister_projets() -> None:
    projets = lire_projets(actifs_seulement=False)

    print("Projets déclarés :")
    for row in projets:
        nom = texte(row["Projet"])
        niveau = texte(row.get("Niveau", ""))
        actif = "oui" if est_actif(row.get("Actif", "")) else "non"
        path = chemin_projet(row)
        existe = "oui" if path.exists() else "non"

        print(f"- {nom} | niveau {niveau} | actif {actif} | existe {existe} | {path}")


def compiler_code() -> None:
    fichiers = []
    fichiers.extend(ROOT.glob("scripts/*.py"))
    fichiers.extend(ROOT.glob("scripts/lib/*.py"))
    fichiers.extend(ROOT.glob("scripts/outils/*.py"))

    erreurs = 0

    for path in sorted(fichiers):
        try:
            py_compile.compile(str(path), doraise=True)
        except py_compile.PyCompileError as exc:
            erreurs += 1
            print(f"ERREUR - Compilation : {path}")
            print(exc)

    if erreurs:
        raise SystemExit(f"Compilation échouée : {erreurs} erreur(s).")

    print(f"OK - Compilation réussie : {len(fichiers)} fichier(s).")


def lancer_projet(row: dict[str, str], sync_avant: bool = True) -> None:
    nom = texte(row["Projet"])
    projet_path = chemin_projet(row)

    if sync_avant:
        synchroniser_projet(row)

    run_path = projet_path / "run.sh"

    if not run_path.exists():
        raise SystemExit(f"run.sh introuvable pour {nom} : {run_path}")

    print("")
    print(f"===== Lancement projet {nom} =====")
    print(f"Chemin : {projet_path}")
    print("")

    subprocess.run(["bash", "./run.sh"], cwd=projet_path, check=True)


def archiver_projet(row: dict[str, str], suffixe: str = "") -> None:
    nom = texte(row["Projet"])
    projet_path = chemin_projet(row)

    if not projet_path.exists():
        raise SystemExit(f"Dossier introuvable pour {nom} : {projet_path}")

    archives_dir = ROOT.parent / "archives"
    archives_dir.mkdir(parents=True, exist_ok=True)

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    suffix = f"_{suffixe}" if suffixe else ""
    archive = archives_dir / f"{projet_path.name}{suffix}_{ts}.zip"

    subprocess.run(
        [
            "ditto",
            "-c",
            "-k",
            "--sequesterRsrc",
            "--keepParent",
            str(projet_path),
            str(archive),
        ],
        check=True,
    )

    print(f"OK - Archive créée : {archive}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Gestion centralisée des projets constitution-classes."
    )

    sub = parser.add_subparsers(dest="commande", required=True)

    sub.add_parser("init-registry", help="Créer le registre des projets s'il n'existe pas.")
    sub.add_parser("list", help="Lister les projets déclarés.")
    sub.add_parser("compile", help="Compiler le code du dossier principal.")

    p_sync = sub.add_parser("sync", help="Synchroniser les scripts vers les projets.")
    p_sync.add_argument("projets", nargs="*", help="Projet(s) à synchroniser. Vide = tous les actifs.")

    p_run = sub.add_parser("run", help="Lancer un ou plusieurs projets.")
    p_run.add_argument("projets", nargs="*", help="Projet(s) à lancer. Vide = tous les actifs.")
    p_run.add_argument("--no-sync", action="store_true", help="Ne pas synchroniser avant lancement.")

    p_archive = sub.add_parser("archive", help="Archiver un ou plusieurs projets.")
    p_archive.add_argument("projets", nargs="*", help="Projet(s) à archiver. Vide = tous les actifs.")
    p_archive.add_argument("--suffixe", default="", help="Suffixe ajouté au nom de l'archive.")

    args = parser.parse_args()

    if args.commande == "init-registry":
        initialiser_registre()
        return

    if args.commande == "list":
        lister_projets()
        return

    if args.commande == "compile":
        compiler_code()
        return

    if args.commande == "sync":
        compiler_code()
        for row in trouver_projets(args.projets):
            synchroniser_projet(row)
        return

    if args.commande == "run":
        compiler_code()
        for row in trouver_projets(args.projets):
            lancer_projet(row, sync_avant=not args.no_sync)
        return

    if args.commande == "archive":
        for row in trouver_projets(args.projets):
            archiver_projet(row, suffixe=args.suffixe)
        return


if __name__ == "__main__":
    main()
