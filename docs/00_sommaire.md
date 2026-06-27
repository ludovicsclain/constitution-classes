# Sommaire de la documentation

## Objectif

Cette documentation décrit l’utilisation du projet de constitution automatique des classes.

Elle couvre :

```txt
l’installation ;
la collecte annuelle ;
les fichiers à transmettre aux services ;
le pipeline technique ;
les contrôles ;
les exports ;
le dépannage.
```

## Lecture rapide selon le besoin

### Première utilisation

Lire dans cet ordre :

```txt
01_installation_premiere_utilisation.md
02_mode_operatoire_annuel.md
04_fichiers_de_collecte.md
10_dictionnaire_colonnes_collecte.md
11_lexique.md
```

### Campagne annuelle de constitution des classes

Lire dans cet ordre :

```txt
03_donnees_a_collecter.md
05_modeles_emails.md
02_mode_operatoire_annuel.md
13_workflow_et_pilotage.md
04_fichiers_de_collecte.md
10_dictionnaire_colonnes_collecte.md
11_lexique.md
```

### Problème ou erreur pendant l’exécution

Lire :

```txt
06_depannage.md
07_reference_fichiers_techniques.md
08_reference_pipeline_actuelle.md
12_dictionnaire_fichiers_techniques.md
```

### Comprendre les fichiers techniques

Lire :

```txt
07_reference_fichiers_techniques.md
08_reference_pipeline_actuelle.md
12_dictionnaire_fichiers_techniques.md
```

## Documents disponibles

### `01_installation_premiere_utilisation.md`

But : installer l’environnement et lancer une première exécution.

Contenu attendu :

```txt
préparation de Python ;
activation de l’environnement virtuel ;
installation des dépendances ;
vérification de compilation ;
premier lancement.
```

### `02_mode_operatoire_annuel.md`

But : suivre la procédure annuelle complète.

Ce document décrit :

```txt
préparation du projet ;
collecte ;
vérification ;
conversion ;
lancement du pipeline ;
lecture des contrôles ;
ajustements manuels ;
exports finaux ;
résultats de référence.
```

À utiliser comme procédure principale pendant une campagne réelle.

### `03_donnees_a_collecter.md`

But : savoir quelles informations demander, à qui, et à quel moment.

Ce document distingue :

```txt
exports ProNote ;
structure des classes ;
options ouvertes ;
choix d’options nominatifs ;
mouvements d’élèves ;
élèves à séparer ou regrouper ;
ULIS, notifications et suivis particuliers ;
fichiers permanents ;
ajustements manuels.
```

À utiliser avant d’envoyer les fichiers aux services.

### `04_fichiers_de_collecte.md`

But : comprendre les fichiers CSV user friendly.

Ce document décrit :

```txt
les 7 fichiers de collecte ;
leurs colonnes ;
leurs règles de saisie ;
les fichiers techniques générés ;
le comportement en collecte vide ;
le mode dry-run ;
les sauvegardes.
```

À utiliser pour contrôler la conformité des fichiers remplis.

### `05_modeles_emails.md`

But : disposer de messages prêts à adapter.

Ce document contient des modèles pour :

```txt
lancement global de collecte ;
structure des classes ;
options ouvertes ;
exports ProNote ;
manifest des imports ;
choix d’options ;
mouvements d’élèves ;
élèves à séparer ou regrouper ;
ULIS et suivis particuliers ;
relance ;
correction ;
première répartition ;
ajustement manuel ;
clôture.
```

À utiliser pour demander les informations aux différents services.

### `06_depannage.md`

But : résoudre les problèmes fréquents.

Ce document doit regrouper :

```txt
erreurs de chemin ;
problèmes d’encodage CSV ;
séparateur incorrect ;
fichiers macOS parasites ;
variables zsh ;
erreurs de collecte ;
erreurs de mapping d’options ;
élèves non rapprochés ;
précontrôles bloquants ;
alertes finales.
```

### `07_reference_fichiers_techniques.md`

But : documenter les fichiers internes du projet.

Ce document doit expliquer les fichiers situés dans :

```txt
data/imports/
data/directives/
build/
logs/
sorties/
```

À utiliser pour comprendre les entrées et sorties techniques du pipeline.

### `08_reference_pipeline_actuelle.md`

But : conserver la référence détaillée historique du pipeline.

Ce document décrit l’état technique complet du pipeline actuel :

```txt
scripts exécutés ;
fichiers produits ;
règles internes ;
contrôles ;
améliorations ajoutées ;
résultats de validation.
```

À utiliser comme documentation de référence développeur ou administrateur.


### `09_jeu_de_demonstration.md`

But : disposer d’un jeu synthétique, anonyme et régénérable.

Ce document décrit :

```txt
le projet DEMO ;
les données synthétiques générées ;
les cas fonctionnels couverts ;
la commande de génération ;
le résultat attendu ;
la différence entre DEMO et les jeux de non-régression.
```

À utiliser pour présenter, tester ou former sans données réelles.


### `10_dictionnaire_colonnes_collecte.md`

But : expliquer précisément les colonnes des fichiers de collecte.

Ce document décrit :

```txt
les en-têtes attendus ;
la signification métier de chaque colonne ;
les colonnes obligatoires ou facultatives ;
les valeurs libres ou contrôlées ;
les valeurs recommandées ;
les exemples corrects ;
les erreurs fréquentes.
```

À utiliser avant de remplir ou contrôler les fichiers de `modeles_a_transmettre/` et `data/collecte/`.

### `11_lexique.md`

But : stabiliser le vocabulaire métier et technique.

Ce document définit notamment :

```txt
projet central ;
projet de travail ;
classe source ;
classe cible ;
vivier ;
contrainte ;
option canonique ;
barrette ;
précontrôle ;
synchronisation ;
non-régression.
```

À utiliser pour accompagner une direction, une vie scolaire, une équipe éducative ou un technicien.

### `12_dictionnaire_fichiers_techniques.md`

But : expliquer les fichiers techniques utilisés directement par le pipeline.

Ce document distingue :

```txt
les fichiers générés par la collecte ;
les fichiers générés par le pipeline ;
les référentiels partagés ;
les fichiers manuels avancés ;
les fichiers à ne pas modifier directement.
```

Il précise notamment le rôle de :

```txt
data/imports/ajustements_manuels.csv
data/directives/mapping_options.csv
data/directives/matieres_base.csv
data/projets/projets.csv
```

À utiliser pour comprendre ce qui peut être ouvert, modifié ou seulement contrôlé.


### `13_workflow_et_pilotage.md`

But : suivre l’avancement opérationnel d’une campagne.

Ce document contient :

```txt
workflow global ;
tableau d’avancement ;
statuts recommandés ;
critères de passage ;
points bloquants ;
Gantt simplifié ;
diagramme Mermaid ;
checklist finale.
```

À utiliser comme tableau de bord de campagne pour savoir où l’on en est et quelle étape vient ensuite.


## Commandes principales

### Compiler le code

```bash
python scripts/outils/projets.py compile
```

### Initialiser les modèles de collecte

```bash
python scripts/outils/collecte.py init-modeles
```

### Vérifier la collecte

```bash
python scripts/outils/collecte.py verifier
```

### Simuler la conversion de la collecte

```bash
python scripts/outils/collecte.py convertir --dry-run
```

### Convertir la collecte

```bash
python scripts/outils/collecte.py convertir
```

### Lister les projets

```bash
python scripts/outils/projets.py list
```

### Synchroniser les projets

```bash
python scripts/outils/projets.py sync
```

### Lancer un projet déclaré

```bash
python scripts/outils/projets.py run NOM_DU_PROJET
```

Exemples :

```bash
python scripts/outils/projets.py run 4e
python scripts/outils/projets.py run 5e_VALIDE
```

### Lancer le pipeline localement dans un projet

```bash
./run.sh
```

## Ordre recommandé en production

```bash
python scripts/outils/projets.py compile
python scripts/outils/collecte.py verifier
python scripts/outils/collecte.py convertir --dry-run
python scripts/outils/collecte.py convertir
python scripts/outils/projets.py sync
python scripts/outils/projets.py run NOM_DU_PROJET
```

## Fichiers de collecte

Les fichiers à transmettre ou à récupérer auprès des services sont :

```txt
modeles_a_transmettre/direction_manifest_imports.csv
modeles_a_transmettre/direction_structure_classes.csv
modeles_a_transmettre/direction_options_ouvertes.csv
modeles_a_transmettre/direction_choix_options_eleves.csv
modeles_a_transmettre/vie_scolaire_mouvements_eleves.csv
modeles_a_transmettre/vie_scolaire_separer_regrouper.csv
modeles_a_transmettre/suivis_ulis_notifies.csv
```

Les fichiers complétés doivent être placés dans :

```txt
data/collecte/
```

## Fichiers techniques principaux

### Imports

```txt
data/imports/manifest_imports.csv
data/imports/choix_options_source.csv
data/imports/ajustements_manuels.csv
```

### Directives

```txt
data/directives/classes_cibles.csv
data/directives/options_par_classe.csv
data/directives/choix_options_cible.csv
data/directives/entrants_sortants.csv
data/directives/contraintes_eleves.csv
data/directives/eleves_a_separer.csv
data/directives/eleves_a_regrouper.csv
data/directives/ulis_notifies.csv
data/directives/mapping_options.csv
data/directives/matieres_base.csv
```

### Sorties

```txt
build/
logs/
sorties/
sorties/classes/
```

## Points de vigilance

Ne pas modifier les en-têtes des fichiers CSV.

Conserver le séparateur `;`.

Ne pas utiliser `path` comme nom de variable dans zsh.

Ne pas remettre à vide les fichiers permanents :

```txt
data/directives/mapping_options.csv
data/directives/matieres_base.csv
```

Ne pas supprimer les exports ProNote des projets de validation.

Toujours corriger les erreurs avant d’interpréter les alertes.

## Résultats de référence actuels

Projet 4e :

```txt
Élèves exportés : 152
Classes exportées : 6
Erreurs : 0
Alertes : 4
```

Projet 5e_VALIDE :

```txt
Élèves exportés : 162
Classes exportées : 6
Erreurs : 0
Alertes : 2
```

Ces résultats servent de repère de non-régression.
