# Constitution automatisée des classes

Ce projet permet de produire une première proposition de répartition de classes à partir d’exports ProNote et de fichiers de directives internes.

Le résultat produit est un **brouillon contrôlé** : il automatise la répartition initiale, signale les erreurs et alertes, puis laisse l’arbitrage final à l’équipe humaine.

Le fonctionnement repose sur des fichiers CSV au séparateur `;`.

## Démarrage rapide

Depuis le dossier principal :

```bash
cd "/Volumes/LSC Seagate 4T/3_Templates/scripts/finder/_COLLEGE/constitution_classes/constitution-classes"
source /Users/ludovicsclain/Documents/virtualenvs/venv_constitution-classes/bin/activate
```

Vérifier que les scripts compilent :

```bash
python scripts/outils/projets.py compile
```

Lister les projets déclarés :

```bash
python scripts/outils/projets.py list
```

Lancer un projet :

```bash
python scripts/outils/projets.py run 4e
python scripts/outils/projets.py run 5e_VALIDE
```

## Documentation

La documentation détaillée est dans le dossier :

```txt
docs/
```

Point d’entrée recommandé :

```txt
docs/00_sommaire.md
```

Parcours conseillé :

```txt
Nouvel utilisateur
→ docs/01_installation_premiere_utilisation.md

Reprise annuelle
→ docs/02_mode_operatoire_annuel.md

Données à demander aux services
→ docs/03_donnees_a_collecter.md

Fichiers simples à transmettre et à récupérer
→ docs/04_fichiers_de_collecte.md

Modèles d’e-mails
→ docs/05_modeles_emails.md

Erreurs courantes
→ docs/06_depannage.md

Référence technique complète
→ docs/07_reference_fichiers_techniques.md

Référence du pipeline complet
→ docs/08_reference_pipeline_actuelle.md

Jeu de démonstration
→ docs/09_jeu_de_demonstration.md

Dictionnaire des colonnes de collecte
→ docs/10_dictionnaire_colonnes_collecte.md

Lexique métier et technique
→ docs/11_lexique.md

Dictionnaire des fichiers techniques
→ docs/12_dictionnaire_fichiers_techniques.md

Workflow et pilotage de campagne
→ docs/13_workflow_et_pilotage.md
```

## Suivi du projet

Les évolutions stabilisées sont tracées dans :

```txt
CHANGELOG.md
```

Les évolutions prévues ou envisagées sont suivies dans :

```txt
ROADMAP.md
```

## Organisation des fichiers

```txt
data/pronote/classes/
→ exports ProNote des listes d’élèves

data/pronote/resultats/
→ exports ProNote des résultats par classe et par période

data/collecte/
→ fichiers simples complétés par les services

data/imports/
→ fichiers d’import techniques ou semi-techniques

data/directives/
→ directives utilisées par le pipeline

build/
→ fichiers intermédiaires générés

logs/
→ rapports de contrôle

sorties/
→ exports finaux
```

## Pipeline principal

La commande suivante lance toutes les étapes du pipeline dans un projet donné :

```bash
./run.sh
```

Ordre des scripts :

```txt
00_convertir_choix_options.py
01_import_pronote.py
02_calcul_moyennes.py
03_prepare_vivier.py
03a_normaliser_options.py
03a2_combinaisons_options.py
03b_precontrole.py
04_repartition.py
04b_tracer_ajustements.py
05_controles.py
06_export.py
```

## Gestion multi-projets

Le dossier principal `constitution-classes` contient le code de référence.

Les projets de validation ou de production sont déclarés dans :

```txt
data/projets/projets.csv
```

Commandes utiles :

```bash
python scripts/outils/projets.py compile
python scripts/outils/projets.py list
python scripts/outils/projets.py sync
python scripts/outils/projets.py run 4e
python scripts/outils/projets.py run 5e_VALIDE
```

## Collecte des données

Les fichiers destinés aux services sont placés dans :

```txt
modeles_a_transmettre/
```

Les fichiers complétés seront déposés dans :

```txt
data/collecte/
```

Ils seront ensuite contrôlés et convertis vers les fichiers techniques par :

```bash
python scripts/outils/collecte.py verifier
python scripts/outils/collecte.py convertir
```

La couche de collecte est opérationnelle. Les fichiers placés dans `data/collecte/` sont contrôlés puis convertis vers les fichiers techniques de `data/imports/` et `data/directives/`.

Une collecte vide ne remplace pas les fichiers techniques existants.

## Principe de sécurité

L’outil ne doit pas masquer les incohérences.

Il doit notamment :

```txt
signaler les élèves non rapprochés ;
signaler les options inconnues ;
bloquer l’export en cas d’erreur ;
autoriser l’export en cas d’alerte seulement ;
conserver des rapports lisibles dans logs/ et build/.
```

## Statut

Version validée :

```txt
Précontrôle capacités / incompatibilités : validé
Manifeste d’import ProNote : validé
Normalisation centralisée des options : validé
Rapport des combinaisons d’options : validé
Traçabilité des ajustements manuels : validé
Pilotage multi-projets : validé
```


## Jeu de démonstration

Un projet synthétique et anonyme peut être généré avec :

```bash
python scripts/outils/projets.py sync
python scripts/outils/demo.py creer DEMO
python scripts/outils/projets.py run DEMO
```

Résultat attendu :

```txt
Élèves exportés : 24
Classes exportées : 3
Erreurs : 0
Alertes : 0
```

Voir :

```txt
docs/09_jeu_de_demonstration.md
```

