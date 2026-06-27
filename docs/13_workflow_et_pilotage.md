# Workflow et pilotage d’une campagne

## Objectif

Ce document sert à piloter une campagne de constitution des classes.

Il répond aux questions suivantes :

```txt
où en est-on ?
quelle étape vient ensuite ?
quels fichiers doivent être présents ?
quels contrôles doivent être lus ?
qu’est-ce qui bloque ?
quand peut-on passer à l’étape suivante ?
```

Il complète :

```txt
docs/02_mode_operatoire_annuel.md
docs/10_dictionnaire_colonnes_collecte.md
docs/12_dictionnaire_fichiers_techniques.md
```

## Principe général

Une campagne suit quatre grands blocs :

```txt
1. Préparer
2. Collecter
3. Produire
4. Valider
```

Vue synthétique :

```txt
Préparer
→ créer ou synchroniser le projet
→ vérifier les modèles
→ demander les exports et les fichiers aux services

Collecter
→ déposer les exports ProNote
→ déposer les fichiers de collecte complétés
→ vérifier la collecte
→ convertir la collecte

Produire
→ lancer le pipeline
→ lire les contrôles
→ corriger les erreurs
→ relancer si nécessaire

Valider
→ lire les alertes
→ appliquer les ajustements manuels si besoin
→ exporter
→ archiver
```

## Workflow global

```txt
[Début]
   |
   v
[Projet déclaré et synchronisé]
   |
   v
[Modèles transmis aux services]
   |
   v
[Exports ProNote reçus]
   |
   v
[Fichiers de collecte reçus]
   |
   v
[Vérification collecte]
   |
   +--> erreurs ? oui --> [Corriger collecte] --> [Vérification collecte]
   |
   non
   |
   v
[Conversion collecte]
   |
   v
[Pipeline run.sh]
   |
   +--> erreurs bloquantes ? oui --> [Corriger données/directives] --> [Pipeline run.sh]
   |
   non
   |
   v
[Lecture alertes]
   |
   +--> ajustements nécessaires ? oui --> [Ajustements manuels] --> [Pipeline run.sh]
   |
   non
   |
   v
[Export final]
   |
   v
[Archivage campagne]
```

## Tableau d’avancement recommandé

À recopier dans un suivi de campagne si nécessaire.

| Phase     | Étape                         | Statut     | Responsable            | Entrées attendues           | Sorties attendues                   | Blocage possible            |
| --------- | ----------------------------- | ---------- | ---------------------- | --------------------------- | ----------------------------------- | --------------------------- |
| Préparer  | Vérifier le projet central    | À faire    | Technicien             | code, venv                  | compilation OK                      | code non compilable         |
| Préparer  | Synchroniser le projet        | À faire    | Technicien             | `data/projets/projets.csv`  | projet à jour                       | chemin projet faux          |
| Préparer  | Transmettre les modèles       | À faire    | Direction / technicien | `modeles_a_transmettre/`    | fichiers envoyés                    | mauvais modèle transmis     |
| Collecter | Recevoir exports ProNote      | À faire    | Secrétariat / ProNote  | exports listes et résultats | fichiers dans `data/pronote/`       | export manquant             |
| Collecter | Recevoir fichiers de collecte | À faire    | Services               | fichiers CSV complétés      | fichiers dans `data/collecte/`      | en-têtes modifiés           |
| Contrôler | Vérifier la collecte          | À faire    | Technicien             | `data/collecte/`            | `collecte_controle.csv`             | erreurs de saisie           |
| Convertir | Convertir la collecte         | À faire    | Technicien             | collecte validée            | `data/imports/`, `data/directives/` | source incohérente          |
| Produire  | Lancer le pipeline            | À faire    | Technicien             | exports + directives        | répartition brouillon               | erreur bloquante            |
| Contrôler | Lire les rapports             | À faire    | Direction / technicien | `logs/`, `build/`           | arbitrages                          | erreurs non corrigées       |
| Ajuster   | Saisir ajustements manuels    | Facultatif | Direction              | répartition initiale        | ajustements tracés                  | classe attendue incohérente |
| Valider   | Relancer le pipeline          | Facultatif | Technicien             | ajustements actifs          | répartition finale                  | ajustement refusé           |
| Exporter  | Produire les sorties finales  | À faire    | Technicien             | contrôle final OK           | `sorties/`                          | erreur finale               |
| Archiver  | Archiver la campagne          | À faire    | Technicien             | sorties validées            | archive propre                      | fichiers temporaires        |

## Statuts recommandés

Utiliser des statuts simples :

| Statut       | Signification                           |
| ------------ | --------------------------------------- |
| `À faire`    | étape non commencée                     |
| `En cours`   | étape commencée                         |
| `Bloqué`     | impossible de continuer sans correction |
| `Fait`       | étape validée                           |
| `Facultatif` | étape à faire seulement si nécessaire   |

## Étapes détaillées

### 1. Vérifier le projet central

Commande :

```bash
python scripts/outils/projets.py compile
```

Critère de passage :

```txt
OK - Compilation réussie
```

Si la compilation échoue, ne pas lancer de campagne.

### 2. Vérifier les projets déclarés

Commande :

```bash
python scripts/outils/projets.py list
```

À contrôler :

```txt
nom du projet ;
niveau ;
chemin ;
actif oui/non ;
commentaire.
```

Fichier concerné :

```txt
data/projets/projets.csv
```

### 3. Synchroniser le projet de travail

Commande générale :

```bash
python scripts/outils/projets.py sync
```

Commande pour un projet précis :

```bash
python scripts/outils/projets.py sync NOM_DU_PROJET
```

La synchronisation copie :

```txt
scripts/
run.sh
data/directives/mapping_options.csv
data/directives/matieres_base.csv
modeles_a_transmettre/
```

Elle ne doit pas écraser :

```txt
exports ProNote ;
fichiers de collecte complétés ;
directives propres au niveau ;
logs ;
build ;
sorties.
```

Critère de passage :

```txt
Projet synchronisé
Scripts copiés
Directives partagées copiées
Modèles de collecte copiés
```

### 4. Transmettre les modèles aux services

Dossier source :

```txt
modeles_a_transmettre/
```

Fichiers à transmettre :

```txt
direction_manifest_imports.csv
direction_structure_classes.csv
direction_options_ouvertes.csv
direction_choix_options_eleves.csv
vie_scolaire_mouvements_eleves.csv
vie_scolaire_separer_regrouper.csv
suivis_ulis_notifies.csv
```

Critère de passage :

```txt
tous les services concernés ont reçu les bons fichiers ;
les en-têtes n’ont pas été modifiés ;
le séparateur CSV attendu est rappelé.
```

Documentation utile :

```txt
docs/10_dictionnaire_colonnes_collecte.md
docs/11_lexique.md
```

### 5. Déposer les exports ProNote

Dans le projet de travail :

```txt
data/pronote/classes/
data/pronote/resultats/
```

Critère de passage :

```txt
les listes élèves sont présentes ;
les résultats attendus sont présents ;
le manifest d’import peut les identifier si nécessaire.
```

### 6. Déposer les fichiers de collecte complétés

Dans le projet de travail :

```txt
data/collecte/
```

Critère de passage :

```txt
les fichiers nécessaires sont présents ;
les en-têtes sont inchangés ;
les lignes inutiles sont vides ou désactivées avec Actif = non.
```

### 7. Vérifier la collecte

Commande :

```bash
python scripts/outils/collecte.py verifier
```

Sorties :

```txt
build/collecte_controle.csv
logs/collecte_rapport.md
```

Critère de passage :

```txt
Erreurs : 0
```

Si des alertes existent, les lire avant conversion.

### 8. Simuler la conversion

Commande :

```bash
python scripts/outils/collecte.py convertir --dry-run
```

Sortie :

```txt
build/collecte_conversion_resume.csv
```

Critère de passage :

```txt
aucune erreur ;
les fichiers qui doivent être convertis sont bien annoncés ;
les sources vides sont bien ignorées.
```

### 9. Convertir la collecte

Commande :

```bash
python scripts/outils/collecte.py convertir
```

Fichiers produits ou mis à jour :

```txt
data/imports/manifest_imports.csv
data/imports/choix_options_source.csv
data/directives/classes_cibles.csv
data/directives/options_par_classe.csv
data/directives/entrants_sortants.csv
data/directives/contraintes_eleves.csv
data/directives/eleves_a_separer.csv
data/directives/eleves_a_regrouper.csv
data/directives/ulis_notifies.csv
```

Critère de passage :

```txt
conversion terminée ;
sauvegarde créée si des fichiers techniques ont été modifiés ;
aucune erreur.
```

### 10. Lancer le pipeline

Depuis le projet de travail :

```bash
./run.sh
```

Ou depuis le projet central :

```bash
python scripts/outils/projets.py run NOM_DU_PROJET
```

Critère de passage :

```txt
élèves non placés : 0 ;
erreurs finales : 0.
```

### 11. Lire les contrôles

Ordre conseillé :

```txt
logs/01_rapport_import.md
logs/02_rapport_moyennes.md
logs/03_rapport_vivier.md
logs/03a_rapport_normalisation_options.md
logs/03a2_rapport_combinaisons_options.md
logs/03b_rapport_precontrole.md
logs/04_rapport_repartition.md
logs/04b_rapport_ajustements_manuels.md
logs/05_rapport_controle.md
```

Fichiers de contrôle complémentaires à consulter si des anomalies sont suspectées :

```txt
build/03_contraintes_eleves_non_rapproches.csv
→ contraintes nominatives non rapprochées à un élève du vivier ;
  un nom mal saisi ou absent du vivier apparaît ici.

build/03a_options_non_reconnues.csv
→ options portées par des élèves mais absentes du mapping_options.csv.

build/03b_precontrole_eleves.csv
→ élèves concernés par des anomalies de précontrôle.

build/04b_controle_ajustements_manuels.csv
→ statut de chaque ajustement manuel demandé.
```

Priorité :

```txt
1. erreurs ;
2. élèves non placés ;
3. options non reconnues ;
4. alertes fortes ;
5. alertes acceptables.
```

### 12. Appliquer des ajustements manuels si nécessaire

Fichier :

```txt
data/imports/ajustements_manuels.csv
```

À utiliser uniquement après une première répartition.

Colonne de sécurité :

```txt
Classe automatique attendue
```

Sens :

```txt
classe dans laquelle l’élève a été placé automatiquement avant l’ajustement.
```

Si cette classe ne correspond plus à la répartition automatique courante, l’ajustement est refusé.

Documentation utile :

```txt
docs/12_dictionnaire_fichiers_techniques.md
```

### 13. Relancer après ajustement

Commande :

```bash
python scripts/outils/projets.py run NOM_DU_PROJET
```

À lire :

```txt
logs/04b_rapport_ajustements_manuels.md
build/04b_controle_ajustements_manuels.csv
build/04b_diff_ajustements_manuels.csv
```

Critère de passage :

```txt
ajustements appliqués ou refusés explicitement ;
erreurs : 0 ;
contrôle final sans erreur.
```

### 14. Valider l’export final

Fichiers :

```txt
sorties/repartition_complete.csv
sorties/classes/
sorties/manifest.md
```

Critère de passage :

```txt
Élèves exportés : nombre attendu
Classes exportées : nombre attendu
Erreurs : 0
Alertes : lues et acceptées
```

### 15. Archiver la campagne

À conserver :

```txt
exports ProNote utilisés ;
fichiers de collecte complétés ;
fichiers techniques finaux ;
logs ;
build de contrôle ;
sorties ;
manifest ;
version du projet.
```

À nettoyer si nécessaire :

```txt
.DS_Store
._*
__pycache__/
build/backup_collecte/
dossiers de test temporaires.
```

## Où en suis-je ?

### Si je viens de créer le projet

Prochaine étape :

```bash
python scripts/outils/projets.py compile
python scripts/outils/projets.py sync NOM_DU_PROJET
```

### Si j’ai reçu les fichiers des services

Prochaine étape :

```bash
python scripts/outils/collecte.py verifier
```

### Si la collecte est correcte

Prochaine étape :

```bash
python scripts/outils/collecte.py convertir --dry-run
python scripts/outils/collecte.py convertir
```

### Si les fichiers techniques sont prêts

Prochaine étape :

```bash
python scripts/outils/projets.py run NOM_DU_PROJET
```

### Si le pipeline signale des erreurs

Lire dans cet ordre :

```txt
logs/03b_rapport_precontrole.md
logs/04_rapport_repartition.md
logs/05_rapport_controle.md
```

Puis corriger la source du problème.

### Si la répartition est correcte mais doit être arbitrée

Utiliser :

```txt
data/imports/ajustements_manuels.csv
```

Puis relancer :

```bash
python scripts/outils/projets.py run NOM_DU_PROJET
```

### Si tout est validé

Contrôler :

```txt
sorties/manifest.md
sorties/repartition_complete.csv
sorties/classes/
```

Puis archiver.

## Points bloquants

Les situations suivantes bloquent ou doivent bloquer la validation :

```txt
compilation impossible ;
exports ProNote manquants ;
erreurs de collecte ;
conversion impossible ;
classe cible inconnue ;
option sans classe compatible ;
profil d’options impossible ;
élève non placé ;
erreur finale dans 05_controles.py ;
ajustement manuel refusé non compris.
```

## Alertes acceptables sous réserve de lecture

Les situations suivantes peuvent être acceptables si elles sont comprises :

```txt
élève sans moyenne annuelle ;
profil d’options très contraint ;
classe proche du maximum ;
déséquilibre modéré ;
paire d’options possible dans une seule classe.
```

## Gantt simplifié

Ce planning est indicatif. Il sert à organiser le travail humain.

| Période     | Action                                                | Responsable                       |
| ----------- | ----------------------------------------------------- | --------------------------------- |
| Semaine 1   | Vérifier le projet, synchroniser, envoyer les modèles | Technicien / direction            |
| Semaine 1   | Exporter les listes élèves et résultats ProNote       | Secrétariat / ProNote             |
| Semaine 1-2 | Compléter les fichiers de collecte                    | Direction / vie scolaire / suivis |
| Semaine 2   | Vérifier et convertir la collecte                     | Technicien                        |
| Semaine 2   | Lancer la première répartition                        | Technicien                        |
| Semaine 2-3 | Lire les contrôles et arbitrer                        | Direction / équipes               |
| Semaine 3   | Appliquer les ajustements manuels                     | Direction / technicien            |
| Semaine 3   | Relancer et contrôler                                 | Technicien                        |
| Semaine 3-4 | Valider les exports finaux                            | Direction                         |
| Semaine 4   | Archiver la campagne                                  | Technicien                        |

## Diagramme Mermaid optionnel

Si l’outil de lecture Markdown supporte Mermaid, le diagramme suivant peut être rendu graphiquement.

```mermaid
flowchart TD
    A[Projet central prêt] --> B[Projet synchronisé]
    B --> C[Modèles transmis]
    C --> D[Exports ProNote déposés]
    D --> E[Fichiers de collecte déposés]
    E --> F[Vérification collecte]
    F -->|Erreurs| G[Correction collecte]
    G --> F
    F -->|OK| H[Conversion collecte]
    H --> I[Lancement pipeline]
    I --> J[Contrôles]
    J -->|Erreurs| K[Correction données ou directives]
    K --> I
    J -->|OK| L[Arbitrage humain]
    L -->|Ajustements| M[Ajustements manuels]
    M --> I
    L -->|Validé| N[Export final]
    N --> O[Archivage]
```

## Checklist finale

Avant diffusion des classes, vérifier :

```txt
compilation OK ;
collecte vérifiée ;
conversion effectuée ;
pipeline terminé ;
élèves non placés = 0 ;
erreurs finales = 0 ;
alertes lues ;
ajustements manuels contrôlés ;
exports par classe générés ;
manifest final présent ;
archive ou copie de campagne réalisée.
```

