# Roadmap

Ce fichier liste les évolutions envisagées.

Il distingue :

```txt
ce qui est réalisé ;
ce qui est possible avec l’existant ;
ce qui est prévu mais non implémenté ;
ce qui reste à arbitrer.
```

## Réalisé récemment

### Dictionnaire des fichiers techniques

Statut : réalisé.

Livrable :

```txt
docs/12_dictionnaire_fichiers_techniques.md
```

Ce document couvre notamment :

```txt
data/imports/
data/directives/
data/projets/
fichiers générés ;
fichiers manuels ;
référentiels partagés ;
valeurs libres ou imposées ;
risques d’écrasement par conversion.
```

Cas clarifié :

```txt
data/imports/ajustements_manuels.csv
Classe automatique attendue
```

### Workflow de pilotage

Statut : réalisé.

Livrable :

```txt
docs/13_workflow_et_pilotage.md
```

Ce document couvre notamment :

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

### Audit documentaire renforcé

Statut : réalisé.

L’audit documentaire contrôle désormais :

```txt
CHANGELOG.md ;
ROADMAP.md ;
docs/12_dictionnaire_fichiers_techniques.md ;
docs/13_workflow_et_pilotage.md ;
présence de la notice dédiée dans le sommaire ;
absence de clôture Markdown invalide dans docs/13.
```

### DEMO de bout en bout par la collecte

Statut : réalisé.

Le projet `constitution-classes-DEMO` illustre désormais toute la chaîne :

```txt
modeles_a_transmettre/
→ modèles vierges à envoyer aux services

data/collecte/
→ fichiers fictifs remplis comme s’ils avaient été retournés par les services

scripts/outils/collecte.py verifier
scripts/outils/collecte.py convertir

data/imports/
data/directives/
→ fichiers techniques produits par conversion

run.sh
→ pipeline complet
```

Validation :

```txt
collecte vérifiée : 0 erreur, 0 alerte ;
conversion collecte : fichiers techniques écrits ;
pipeline DEMO : 24 élèves, 3 classes, 0 erreur, 0 alerte ;
docs/09_jeu_de_demonstration.md explique la distinction entre modèles vierges et collecte remplie.
```

Correction associée :

```txt
03_prepare_vivier.py applique désormais data/directives/contraintes_eleves.csv.
```

## À court terme

Aucun point bloquant prioritaire n’est identifié dans le palier stabilisé actuel.

Les prochains travaux doivent repartir des sections moyen terme et long terme ci-dessous.

### Centralisation options / compatibilités (dette technique)

Constat : les fonctions `items_options()`, `detecter_options()`, `charger_classes()` et `charger_options()` sont dupliquées à l’identique dans `04_repartition.py` et `05_controles.py`. Les fonctions `contient_motif_option()` et `contient_bilangue()` sont dupliquées entre `03b_precontrole.py` et `scripts/lib/options_normalisation.py`.

Action à mener :

```txt
extraire ces fonctions vers scripts/lib/options_compatibilite.py
importer depuis lib/ dans 03b, 04 et 05
valider avec non-régression 4e, 5e_VALIDE, DEMO
```

Prérequis : suite de non-régression complète avant et après refactoring.

### audit_pipeline.py (outil de contrôle automatique du pipeline)

Constat : `audit_docs.py` vérifie la présence documentaire de marqueurs clés mais ne compare pas automatiquement le pipeline exécuté (étapes réelles de `run.sh`) à la documentation de `docs/08`.

Action à mener : créer `scripts/outils/audit_pipeline.py` comparant automatiquement :

```txt
run.sh
→ scripts appelés

chaque script
→ fichiers build/logs/sorties écrits

docs/08_reference_pipeline_actuelle.md
→ étapes et sorties documentées
```

Cet outil remplacerait à terme les contrôles manuels de marqueurs dans `audit_docs.py`.

## À moyen terme

### Groupes à disperser

Constat actuel : les séparations fonctionnent par paires.

Pour séparer complètement un groupe de `n` élèves, il faut actuellement déclarer toutes les paires :

```txt
nombre de paires = n × (n - 1) / 2
```

Exemple pour 4 élèves A, B, C, D :

```txt
A / B
A / C
A / D
B / C
B / D
C / D
```

Soit 6 lignes dans `vie_scolaire_separer_regrouper.csv`.

Limite : ce modèle devient lourd pour les groupes nombreux et ne permet pas d’exprimer une dispersion souple.

Évolution envisagée : créer un fichier de collecte dédié, par exemple :

```txt
vie_scolaire_groupes_a_disperser.csv
```

Structure possible :

```csv
Groupe;Nom;Prénom;Maximum par classe;Priorité;Actif;Commentaire
GROUPE_1;DUPONT;Lina;1;dure;oui;Groupe à disperser
GROUPE_1;MARTIN;Noé;1;dure;oui;Groupe à disperser
GROUPE_1;DURAND;Emma;1;dure;oui;Groupe à disperser
GROUPE_1;PETIT;Ilyes;1;dure;oui;Groupe à disperser
```

Interprétation :

```txt
Maximum par classe = 1
→ aucun élève du groupe ne doit être avec un autre élève du même groupe.

Maximum par classe = 2
→ au maximum deux élèves du groupe dans une même classe.
```

Points techniques à prévoir :

```txt
contrôle des groupes ;
précontrôle des impossibilités ;
prise en compte dans la répartition ;
rapport de dispersion ;
documentation dans le dictionnaire des colonnes ;
jeu de démonstration enrichi.
```

### Générateur automatique de paires

Alternative intermédiaire avant un vrai moteur de groupes.

Objectif : permettre de déclarer un groupe, puis générer automatiquement toutes les paires nécessaires dans `eleves_a_separer.csv`.

Avantage :

```txt
moins de saisie manuelle ;
compatible avec le moteur actuel.
```

Limite :

```txt
ne permet que la séparation stricte ;
ne permet pas le maximum par classe supérieur à 1.
```

## À plus long terme

### Interface de pilotage

Objectif : produire automatiquement un état d’avancement d’un projet.

Commande envisagée :

```bash
python scripts/outils/pilotage.py statut NOM_DU_PROJET
```

Informations possibles :

```txt
projet déclaré ;
code synchronisé ;
modèles présents ;
exports ProNote présents ;
collecte vérifiée ;
conversion réalisée ;
pipeline exécuté ;
export final disponible ;
erreurs ou alertes.
```

### Audit technique complet

Objectif : compléter l’audit documentaire par un audit technique de cohérence.

Contrôles possibles :

```txt
en-têtes CSV ;
présence des fichiers obligatoires ;
absence de données de test ;
absence de fichiers temporaires ;
cohérence entre docs et scripts ;
cohérence entre modèles et convertisseur ;
cohérence entre DEMO et workflow de collecte.
```

