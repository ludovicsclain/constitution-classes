from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENC = "utf-8-sig"
SEP = ";"

BUILD = ROOT / "build"
LOGS = ROOT / "logs"

SORTIE_CSV = BUILD / "audit_documentation.csv"
SORTIE_MD = LOGS / "audit_documentation.md"

DOCS_ATTENDUS = [
    "00_sommaire.md",
    "01_installation_premiere_utilisation.md",
    "02_mode_operatoire_annuel.md",
    "03_donnees_a_collecter.md",
    "04_fichiers_de_collecte.md",
    "05_modeles_emails.md",
    "06_depannage.md",
    "07_reference_fichiers_techniques.md",
    "08_reference_pipeline_actuelle.md",
    "09_jeu_de_demonstration.md",
    "10_dictionnaire_colonnes_collecte.md",
    "11_lexique.md",
    "12_dictionnaire_fichiers_techniques.md",
    "13_workflow_et_pilotage.md",
]

MODELES_ATTENDUS = [
    "direction_manifest_imports.csv",
    "direction_structure_classes.csv",
    "direction_options_ouvertes.csv",
    "direction_choix_options_eleves.csv",
    "vie_scolaire_mouvements_eleves.csv",
    "vie_scolaire_separer_regrouper.csv",
    "suivis_ulis_notifies.csv",
]

REFERENTIELS_PARTAGES = [
    "mapping_options.csv",
    "matieres_base.csv",
]

TERMES_LEXIQUE = [
    "Projet central",
    "Projet de travail",
    "Classe source",
    "Classe cible",
    "Vivier",
    "Contrainte dure",
    "Option canonique",
    "Barrette",
    "Précontrôle",
    "Synchroniser",
    "Non-régression",
]

COLLECTE_DOC_TERMS = [
    "direction_manifest_imports.csv",
    "direction_structure_classes.csv",
    "direction_options_ouvertes.csv",
    "direction_choix_options_eleves.csv",
    "vie_scolaire_mouvements_eleves.csv",
    "vie_scolaire_separer_regrouper.csv",
    "suivis_ulis_notifies.csv",
    "Actif",
    "Type export",
    "Statut",
    "Contrainte",
    "Classe imposée",
    "Classe interdite",
]


def lire(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def lire_entete_csv(path: Path) -> list[str]:
    if not path.exists():
        return []
    with path.open("r", encoding=ENC, newline="") as f:
        reader = csv.reader(f, delimiter=SEP)
        try:
            return next(reader)
        except StopIteration:
            return []


def ajouter(lignes: list[dict[str, str]], niveau: str, objet: str, controle: str, detail: str) -> None:
    lignes.append({
        "Niveau": niveau,
        "Objet": objet,
        "Contrôle": controle,
        "Détail": detail,
    })


def ok(lignes: list[dict[str, str]], objet: str, controle: str, detail: str = "") -> None:
    ajouter(lignes, "OK", objet, controle, detail)


def erreur(lignes: list[dict[str, str]], objet: str, controle: str, detail: str) -> None:
    ajouter(lignes, "ERREUR", objet, controle, detail)


def alerte(lignes: list[dict[str, str]], objet: str, controle: str, detail: str) -> None:
    ajouter(lignes, "ALERTE", objet, controle, detail)


def audit_docs_existants(lignes: list[dict[str, str]]) -> None:
    for doc in DOCS_ATTENDUS:
        path = ROOT / "docs" / doc
        if path.exists():
            ok(lignes, doc, "Document présent")
        else:
            erreur(lignes, doc, "Document manquant", str(path))


def audit_sommaire(lignes: list[dict[str, str]]) -> None:
    path = ROOT / "docs" / "00_sommaire.md"
    text = lire(path)

    for doc in DOCS_ATTENDUS[1:]:
        if doc in text:
            ok(lignes, "docs/00_sommaire.md", f"Référence présente : {doc}")
        else:
            erreur(lignes, "docs/00_sommaire.md", f"Référence manquante : {doc}", "Ajouter le document au sommaire.")


def audit_readme(lignes: list[dict[str, str]]) -> None:
    path = ROOT / "README.md"
    text = lire(path)

    attendus = [
        "docs/00_sommaire.md",
        "docs/09_jeu_de_demonstration.md",
        "docs/10_dictionnaire_colonnes_collecte.md",
        "docs/11_lexique.md",
        "docs/12_dictionnaire_fichiers_techniques.md",
        "docs/13_workflow_et_pilotage.md",
        "CHANGELOG.md",
        "ROADMAP.md",
        "modeles_a_transmettre/",
        "data/collecte/",
    ]

    for attendu in attendus:
        if attendu in text:
            ok(lignes, "README.md", f"Référence présente : {attendu}")
        else:
            erreur(lignes, "README.md", f"Référence manquante : {attendu}", "Mettre à jour le README.")


def audit_modeles(lignes: list[dict[str, str]]) -> None:
    modele_dir = ROOT / "modeles_a_transmettre"
    collecte_dir = ROOT / "data" / "collecte"

    for filename in MODELES_ATTENDUS:
        modele = modele_dir / filename
        collecte = collecte_dir / filename

        if modele.exists():
            ok(lignes, f"modeles_a_transmettre/{filename}", "Modèle présent")
        else:
            erreur(lignes, f"modeles_a_transmettre/{filename}", "Modèle manquant", str(modele))

        if collecte.exists():
            ok(lignes, f"data/collecte/{filename}", "Fichier de collecte présent")
        else:
            erreur(lignes, f"data/collecte/{filename}", "Fichier de collecte manquant", str(collecte))

        entete_modele = lire_entete_csv(modele)
        entete_collecte = lire_entete_csv(collecte)

        if entete_modele and entete_collecte and entete_modele == entete_collecte:
            ok(lignes, filename, "En-têtes modèle/collecte identiques")
        elif entete_modele and entete_collecte:
            erreur(
                lignes,
                filename,
                "En-têtes modèle/collecte différents",
                f"modèle={entete_modele} ; collecte={entete_collecte}",
            )


def audit_sync(lignes: list[dict[str, str]]) -> None:
    path = ROOT / "scripts" / "outils" / "projets.py"
    text = lire(path)

    for ref in REFERENTIELS_PARTAGES:
        if ref in text:
            ok(lignes, "scripts/outils/projets.py", f"Référentiel partagé synchronisé : {ref}")
        else:
            erreur(lignes, "scripts/outils/projets.py", f"Référentiel partagé absent : {ref}", "Vérifier FICHIERS_DIRECTIVES_PARTAGEES.")

    if "modeles_a_transmettre" in text and "Modèles de collecte copiés" in text:
        ok(lignes, "scripts/outils/projets.py", "Synchronisation des modèles documentée dans la sortie")
    else:
        erreur(
            lignes,
            "scripts/outils/projets.py",
            "Synchronisation des modèles absente ou non affichée",
            "Vérifier copier_modeles_a_transmettre() et le print associé.",
        )


def audit_docs_coherence(lignes: list[dict[str, str]]) -> None:
    doc02 = lire(ROOT / "docs" / "02_mode_operatoire_annuel.md")
    doc04 = lire(ROOT / "docs" / "04_fichiers_de_collecte.md")
    doc09 = lire(ROOT / "docs" / "09_jeu_de_demonstration.md")
    doc10 = lire(ROOT / "docs" / "10_dictionnaire_colonnes_collecte.md")
    doc11 = lire(ROOT / "docs" / "11_lexique.md")

    for attendu in [
        "modeles_a_transmettre/",
        "data/directives/mapping_options.csv",
        "data/directives/matieres_base.csv",
        "exports ProNote",
        "fichiers de collecte complétés",
    ]:
        if attendu in doc02:
            ok(lignes, "docs/02_mode_operatoire_annuel.md", f"Mention présente : {attendu}")
        else:
            erreur(lignes, "docs/02_mode_operatoire_annuel.md", f"Mention manquante : {attendu}", "")

    for attendu in ["docs/10_dictionnaire_colonnes_collecte.md", "docs/11_lexique.md"]:
        if attendu in doc04:
            ok(lignes, "docs/04_fichiers_de_collecte.md", f"Renvoi présent : {attendu}")
        else:
            erreur(lignes, "docs/04_fichiers_de_collecte.md", f"Renvoi manquant : {attendu}", "")

    for attendu in [
        "modeles_a_transmettre/",
        "data/collecte/",
        "modèles vierges",
        "fichiers fictifs remplis",
        "collecte.py verifier",
        "collecte.py convertir",
    ]:
        if attendu in doc09:
            ok(lignes, "docs/09_jeu_de_demonstration.md", f"Mention présente : {attendu}")
        else:
            erreur(lignes, "docs/09_jeu_de_demonstration.md", f"Mention manquante : {attendu}", "")

    for terme in COLLECTE_DOC_TERMS:
        if terme in doc10:
            ok(lignes, "docs/10_dictionnaire_colonnes_collecte.md", f"Terme couvert : {terme}")
        else:
            erreur(lignes, "docs/10_dictionnaire_colonnes_collecte.md", f"Terme manquant : {terme}", "")

    for terme in TERMES_LEXIQUE:
        if terme in doc11:
            ok(lignes, "docs/11_lexique.md", f"Terme couvert : {terme}")
        else:
            alerte(lignes, "docs/11_lexique.md", f"Terme non trouvé : {terme}", "Vérifier si le terme est couvert sous une autre forme.")



def audit_suivi_et_docs12(lignes: list[dict[str, str]]) -> None:
    changelog_path = ROOT / "CHANGELOG.md"
    roadmap_path = ROOT / "ROADMAP.md"
    doc12_path = ROOT / "docs" / "12_dictionnaire_fichiers_techniques.md"

    changelog = lire(changelog_path)
    roadmap = lire(roadmap_path)
    doc12 = lire(doc12_path)

    if changelog_path.exists():
        ok(lignes, "CHANGELOG.md", "Fichier présent")
    else:
        erreur(lignes, "CHANGELOG.md", "Fichier manquant", str(changelog_path))

    for attendu in [
        "Version stabilisée actuelle",
        "4e",
        "5e_VALIDE",
        "DEMO",
        "Audit documentaire",
    ]:
        if attendu in changelog:
            ok(lignes, "CHANGELOG.md", f"Mention présente : {attendu}")
        else:
            erreur(lignes, "CHANGELOG.md", f"Mention manquante : {attendu}", "")

    if roadmap_path.exists():
        ok(lignes, "ROADMAP.md", "Fichier présent")
    else:
        erreur(lignes, "ROADMAP.md", "Fichier manquant", str(roadmap_path))

    for attendu in [
        "Groupes à disperser",
        "vie_scolaire_groupes_a_disperser.csv",
        "Maximum par classe",
        "Dictionnaire des fichiers techniques",
    ]:
        if attendu in roadmap:
            ok(lignes, "ROADMAP.md", f"Mention présente : {attendu}")
        else:
            erreur(lignes, "ROADMAP.md", f"Mention manquante : {attendu}", "")

    if doc12_path.exists():
        ok(lignes, "docs/12_dictionnaire_fichiers_techniques.md", "Document présent")
    else:
        erreur(lignes, "docs/12_dictionnaire_fichiers_techniques.md", "Document manquant", str(doc12_path))

    for attendu in [
        "data/imports/ajustements_manuels.csv",
        "Classe automatique attendue",
        "À ouvrir en priorité",
        "À ne pas modifier directement en usage normal",
        "data/directives/mapping_options.csv",
        "data/directives/matieres_base.csv",
        "data/projets/projets.csv",
        "data/directives/choix_options_cible.csv",
        "data/directives/eleves_a_separer.csv",
        "data/directives/eleves_a_regrouper.csv",
        "build/03_contraintes_eleves_non_rapproches.csv",
    ]:
        if attendu in doc12:
            ok(lignes, "docs/12_dictionnaire_fichiers_techniques.md", f"Mention présente : {attendu}")
        else:
            erreur(lignes, "docs/12_dictionnaire_fichiers_techniques.md", f"Mention manquante : {attendu}", "")



def audit_docs13(lignes: list[dict[str, str]]) -> None:
    doc13_path = ROOT / "docs" / "13_workflow_et_pilotage.md"
    doc13 = lire(doc13_path)
    sommaire = lire(ROOT / "docs" / "00_sommaire.md")

    if doc13_path.exists():
        ok(lignes, "docs/13_workflow_et_pilotage.md", "Document présent")
    else:
        erreur(lignes, "docs/13_workflow_et_pilotage.md", "Document manquant", str(doc13_path))

    if "### `13_workflow_et_pilotage.md`" in sommaire:
        ok(lignes, "docs/00_sommaire.md", "Notice dédiée présente : 13_workflow_et_pilotage.md")
    else:
        erreur(lignes, "docs/00_sommaire.md", "Notice dédiée manquante : 13_workflow_et_pilotage.md", "")

    if "````" in doc13:
        erreur(lignes, "docs/13_workflow_et_pilotage.md", "Clôture Markdown invalide détectée", "Remplacer ```` par ```.")
    else:
        ok(lignes, "docs/13_workflow_et_pilotage.md", "Aucune clôture Markdown invalide à quatre backticks")

    for attendu in [
        "Workflow global",
        "Tableau d’avancement recommandé",
        "Où en suis-je",
        "Gantt simplifié",
        "Diagramme Mermaid",
        "Checklist finale",
        "Points bloquants",
        "data/imports/ajustements_manuels.csv",
        "Classe automatique attendue",
        "python scripts/outils/projets.py run NOM_DU_PROJET",
    ]:
        if attendu in doc13:
            ok(lignes, "docs/13_workflow_et_pilotage.md", f"Mention présente : {attendu}")
        else:
            erreur(lignes, "docs/13_workflow_et_pilotage.md", f"Mention manquante : {attendu}", "")


def audit_docs_pipeline(lignes: list[dict[str, str]]) -> None:
    doc08 = lire(ROOT / "docs" / "08_reference_pipeline_actuelle.md")

    for attendu in [
        "03a_normaliser_options.py",
        "03a2_combinaisons_options.py",
        "03b_precontrole.py",
        "04b_tracer_ajustements.py",
        "build/03_contraintes_eleves_non_rapproches.csv",
    ]:
        if attendu in doc08:
            ok(lignes, "docs/08_reference_pipeline_actuelle.md", f"Mention présente : {attendu}")
        else:
            erreur(lignes, "docs/08_reference_pipeline_actuelle.md", f"Mention manquante : {attendu}", "")


def ecrire_csv(lignes: list[dict[str, str]]) -> None:
    BUILD.mkdir(parents=True, exist_ok=True)
    champs = ["Niveau", "Objet", "Contrôle", "Détail"]
    with SORTIE_CSV.open("w", encoding=ENC, newline="") as f:
        writer = csv.DictWriter(f, fieldnames=champs, delimiter=SEP)
        writer.writeheader()
        writer.writerows(lignes)


def ecrire_md(lignes: list[dict[str, str]]) -> None:
    LOGS.mkdir(parents=True, exist_ok=True)

    nb_erreurs = sum(1 for row in lignes if row["Niveau"] == "ERREUR")
    nb_alertes = sum(1 for row in lignes if row["Niveau"] == "ALERTE")
    nb_ok = sum(1 for row in lignes if row["Niveau"] == "OK")

    parts = [
        "# Audit documentaire",
        "",
        "## Résumé",
        "",
        f"- OK : {nb_ok}",
        f"- Alertes : {nb_alertes}",
        f"- Erreurs : {nb_erreurs}",
        "",
    ]

    for niveau in ["ERREUR", "ALERTE"]:
        subset = [row for row in lignes if row["Niveau"] == niveau]
        if not subset:
            continue

        parts.append(f"## {niveau.title()}s")
        parts.append("")
        for row in subset:
            detail = f" — {row['Détail']}" if row["Détail"] else ""
            parts.append(f"- `{row['Objet']}` : {row['Contrôle']}{detail}")
        parts.append("")

    SORTIE_MD.write_text("\n".join(parts), encoding="utf-8")


def main() -> int:
    lignes: list[dict[str, str]] = []

    audit_docs_existants(lignes)
    audit_sommaire(lignes)
    audit_readme(lignes)
    audit_modeles(lignes)
    audit_sync(lignes)
    audit_docs_coherence(lignes)
    audit_suivi_et_docs12(lignes)
    audit_docs13(lignes)
    audit_docs_pipeline(lignes)

    ecrire_csv(lignes)
    ecrire_md(lignes)

    nb_erreurs = sum(1 for row in lignes if row["Niveau"] == "ERREUR")
    nb_alertes = sum(1 for row in lignes if row["Niveau"] == "ALERTE")
    nb_ok = sum(1 for row in lignes if row["Niveau"] == "OK")

    print("OK - Audit documentaire terminé." if nb_erreurs == 0 else "ERREUR - Audit documentaire terminé avec erreurs.")
    print(f"OK : {nb_ok}")
    print(f"Alertes : {nb_alertes}")
    print(f"Erreurs : {nb_erreurs}")
    print("")
    print("Fichiers générés :")
    print(f"- {SORTIE_CSV}")
    print(f"- {SORTIE_MD}")

    return 1 if nb_erreurs else 0


if __name__ == "__main__":
    raise SystemExit(main())
