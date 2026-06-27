# Installation et première utilisation

## Public visé

Ce document s’adresse à une personne qui reçoit le dossier `constitution-classes` pour la première fois.

## Objectif

Installer l’environnement Python, vérifier que les scripts compilent, puis comprendre comment lancer le pipeline.

## Prérequis

- **Système d’exploitation** : macOS, Terminal, zsh.
- **Python** : version 3.10 ou supérieure recommandée. Vérifier avec `python3 --version`.
- **Accès au Terminal** : l’outil s’utilise exclusivement en ligne de commande.
- **Éditeur CSV** : un éditeur compatible avec le séparateur `;` est recommandé (ex. LibreOffice Calc, ou Excel en configurant le séparateur).
- **Emplacement recommandé** : déposer le dossier `constitution-classes` dans un emplacement fixe sur le disque. Le chemin complet sera utilisé dans les commandes.

## Installation

Se placer dans le dossier du projet :

```bash
cd /chemin/vers/constitution-classes
```

Créer un environnement virtuel Python à l’intérieur du projet :

```bash
python3 -m venv .venv
```

Activer l’environnement :

```bash
source .venv/bin/activate
```

Installer les dépendances :

```bash
pip install -r requirements.txt
```

L’environnement virtuel doit être activé à chaque nouvelle session Terminal avant d’utiliser le projet.

## Vérification initiale

Vérifier que tous les scripts compilent sans erreur :

```bash
python scripts/outils/projets.py compile
```

Résultat attendu :

```txt
Compilation OK : 23 fichiers
```

Si des erreurs apparaissent, vérifier que l’environnement virtuel est bien activé et que `requirements.txt` a été installé.

## Première exécution

Générer le jeu de démonstration synthétique :

```bash
python scripts/outils/demo.py creer DEMO
```

Lancer le pipeline sur la démonstration :

```bash
python scripts/outils/projets.py run DEMO
```

Résultat attendu :

```txt
Élèves exportés : 24
Classes exportées : 3
Erreurs : 0
Alertes : 0
```

Les sorties sont disponibles dans le dossier du projet DEMO :

```txt
sorties/repartition_complete.csv
sorties/classes/
```

## Points d’attention

- **L’environnement virtuel doit être activé** avant toute commande. Si une commande échoue avec `ModuleNotFoundError`, c’est la première cause à vérifier.
- **Les fichiers CSV doivent utiliser le séparateur `;`**. Un fichier exporté avec `,` sera rejeté ou mal lu.
- **Ne pas modifier manuellement** les fichiers dans `data/directives/` ou `data/imports/` en usage normal. Ces fichiers sont produits par `collecte.py convertir`. Voir `docs/12_dictionnaire_fichiers_techniques.md` pour les exceptions.
- **Le dossier `build/`** contient des fichiers intermédiaires générés à chaque exécution. Il n’est pas nécessaire de les archiver, mais ils sont utiles pour le diagnostic en cas d’anomalie.
- Pour un projet réel, lire `docs/02_mode_operatoire_annuel.md` avant de commencer la campagne.
