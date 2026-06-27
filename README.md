# Constitution automatisée des classes

Outil Python pour produire une première proposition de répartition des élèves dans leurs nouvelles classes, à partir d'exports **ProNote** et de directives internes.

Conçu pour les équipes de direction de collège, il automatise les étapes fastidieuses (import, calcul de moyennes, répartition, contrôles) tout en produisant un **brouillon contrôlé** : la décision finale reste à l'équipe humaine.

---

## Fonctionnalités

- Import des listes d'élèves et des résultats depuis ProNote (CSV)
- Calcul des moyennes annuelles par matière configurable
- Normalisation des options choisies par les élèves
- Répartition automatique avec respect des contraintes :
  - effectifs cibles et maximums
  - options compatibles par classe
  - classes imposées / interdites
  - élèves à séparer / regrouper
  - équilibre filles/garçons et niveaux
  - préconisations ULIS et suivis PAP/PAI/PPRE
- Traçabilité des ajustements manuels post-répartition
- Contrôles finaux avec rapport d'erreurs et d'alertes
- Export CSV global et par classe
- Jeu de démonstration synthétique intégré (`DEMO`)
- Audit documentaire automatisé

---

## Prérequis

- macOS, Terminal, zsh
- Python 3.10 ou supérieur
- Exports ProNote au format CSV (listes d'élèves et résultats)

---

## Installation

```bash
cd /chemin/vers/constitution-classes
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Vérifier l'installation :

```bash
python scripts/outils/projets.py compile
```

---

## Démarrage rapide

```bash
source .venv/bin/activate
```

Lancer le jeu de démonstration :

```bash
python scripts/outils/demo.py creer DEMO
python scripts/outils/projets.py run DEMO
```

Lancer un projet réel :

```bash
python scripts/outils/projets.py run NOM_DU_PROJET
```

---

## Documentation

```txt
docs/01_installation_premiere_utilisation.md  — installation et première exécution
docs/02_mode_operatoire_annuel.md             — reprise annuelle pas à pas
docs/03_donnees_a_collecter.md                — données à demander aux services
docs/04_fichiers_de_collecte.md               — fichiers à transmettre et récupérer
docs/06_depannage.md                          — erreurs courantes
docs/08_reference_pipeline_actuelle.md        — référence complète du pipeline
docs/09_jeu_de_demonstration.md               — jeu de démonstration synthétique
docs/12_dictionnaire_fichiers_techniques.md   — dictionnaire des fichiers techniques
docs/13_workflow_et_pilotage.md               — workflow et pilotage de campagne
```

Point d'entrée : `docs/00_sommaire.md`

---

## Structure du projet

```txt
scripts/          — pipeline Python (00 à 06) + outils (collecte, demo, audit...)
data/collecte/    — fichiers simples complétés par les services
data/directives/  — directives techniques utilisées par le pipeline
data/pronote/     — exports ProNote déposés avant exécution
modeles_a_transmettre/  — modèles vierges à envoyer aux services
build/            — fichiers intermédiaires générés (non versionnés)
logs/             — rapports de contrôle générés (non versionnés)
sorties/          — exports finaux générés (non versionnés)
docs/             — documentation complète
```

---

## Licence

© 2026 [@ludovicsclain](https://github.com/ludovicsclain) — [CC BY-NC 4.0](LICENSE)

Usage non-commercial libre avec attribution. Usage commercial soumis à accord préalable.

