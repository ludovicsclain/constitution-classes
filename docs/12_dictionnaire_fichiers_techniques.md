# Dictionnaire des fichiers techniques

## Objectif

Ce document explique les fichiers techniques utilisés par le pipeline.

Il complète :

```txt
docs/10_dictionnaire_colonnes_collecte.md
```

Le document `10` décrit les fichiers simples à remplir dans :

```txt
modeles_a_transmettre/
data/collecte/
```

Le présent document décrit les fichiers utilisés directement par les scripts dans :

```txt
data/imports/
data/directives/
data/projets/
```

## Principe général

Tous les fichiers techniques ne sont pas à modifier manuellement.

Il faut distinguer quatre familles :

| Famille                          | Description                                               | Modification manuelle   |
| -------------------------------- | --------------------------------------------------------- | ----------------------- |
| fichiers générés par la collecte | produits par `scripts/outils/collecte.py convertir`       | non, sauf cas avancé    |
| fichiers générés par le pipeline | produits par un script du pipeline                        | non                     |
| référentiels partagés            | fichiers permanents communs à tous les projets            | oui, par administrateur |
| fichiers manuels avancés         | fichiers à compléter directement pour certains arbitrages | oui, avec prudence      |

## Règle de prudence

En usage normal, il faut remplir :

```txt
data/collecte/
```

puis lancer :

```bash
python scripts/outils/collecte.py verifier
python scripts/outils/collecte.py convertir
```

Il ne faut ouvrir directement `data/directives/` ou `data/imports/` que dans les cas suivants :

```txt
contrôle technique ;
référentiel partagé ;
ajustement manuel ;
correction avancée ;
audit.
```

## Vue d’ensemble des fichiers

### Fichiers `data/imports/`

| Fichier                    | Source principale | Usage                                            | À modifier manuellement ?       |
| -------------------------- | ----------------- | ------------------------------------------------ | ------------------------------- |
| `manifest_imports.csv`     | collecte          | déclare les exports ProNote à importer           | normalement non                 |
| `choix_options_source.csv` | collecte          | contient les choix d’options avant normalisation | normalement non                 |
| `ajustements_manuels.csv`  | saisie directe    | force et trace des ajustements après répartition | oui, après première répartition |

### Fichiers `data/directives/`

| Fichier                   | Source principale            | Usage                                   | À modifier manuellement ? |
| ------------------------- | ---------------------------- | --------------------------------------- | ------------------------- |
| `classes_cibles.csv`      | collecte                     | classes à constituer et capacités       | normalement non           |
| `options_par_classe.csv`  | collecte                     | options ouvertes et classes compatibles | normalement non           |
| `choix_options_cible.csv` | pipeline étape `00`          | choix d’options normalisés              | non                       |
| `entrants_sortants.csv`   | collecte                     | élèves entrants, sortants ou maintenus  | normalement non           |
| `contraintes_eleves.csv`  | collecte                     | classes imposées ou interdites          | normalement non           |
| `eleves_a_separer.csv`    | collecte                     | paires d’élèves à séparer               | normalement non           |
| `eleves_a_regrouper.csv`  | collecte                     | paires d’élèves à regrouper             | normalement non           |
| `ulis_notifies.csv`       | collecte                     | suivis, notifications, préconisations   | normalement non           |
| `commentaires_eleves.csv` | fichier technique facultatif | commentaires internes par élève         | usage avancé              |
| `mapping_options.csv`     | référentiel partagé          | normalisation des libellés d’options    | oui, administrateur       |
| `matieres_base.csv`       | référentiel partagé          | matières utilisées pour les moyennes    | oui, administrateur       |

### Fichier `data/projets/`

| Fichier       | Source principale | Usage                       | À modifier manuellement ? |
| ------------- | ----------------- | --------------------------- | ------------------------- |
| `projets.csv` | saisie directe    | registre des projets connus | oui, administrateur       |

## 1. `data/imports/manifest_imports.csv`

### Rôle

Déclarer explicitement les exports ProNote à importer.

Ce fichier évite de dépendre uniquement du nom des fichiers exportés.

### Source

Produit normalement depuis :

```txt
data/collecte/direction_manifest_imports.csv
```

par :

```bash
python scripts/outils/collecte.py convertir
```

### Colonnes attendues

```csv
Type;Fichier;Classe source;Période;Actif;Commentaire
```

### Valeurs

| Colonne         | Type             | Attendu                        |
| --------------- | ---------------- | ------------------------------ |
| `Type`          | valeur contrôlée | `classe` ou `resultats`        |
| `Fichier`       | nom de fichier   | nom exact du CSV ProNote       |
| `Classe source` | texte contrôlé   | classe d’origine               |
| `Période`       | texte court      | période du relevé de résultats |
| `Actif`         | valeur contrôlée | `oui` ou `non`                 |
| `Commentaire`   | libre            | précision humaine              |

### Note de transformation des colonnes

Le fichier source `data/collecte/direction_manifest_imports.csv` utilise des colonnes user-friendly :

```csv
Type export;Nom fichier;Classe source;Période;Actif;Commentaire
```

Lors de la conversion, les noms de colonnes changent intentionnellement pour produire le fichier technique :

```csv
Type;Fichier;Classe source;Période;Actif;Commentaire
```

Cette transformation est normale. Voir `docs/04_fichiers_de_collecte.md` pour le détail de la conversion.

### Modification manuelle

Normalement non.

Exception : possible pour un administrateur si la collecte n’est pas utilisée.

### Rôle

Contenir les choix d’options avant normalisation.

Ce fichier est lu par :

```bash
python scripts/00_convertir_choix_options.py
```

qui produit ensuite :

```txt
data/directives/choix_options_cible.csv
```

### Source

Produit normalement depuis :

```txt
data/collecte/direction_choix_options_eleves.csv
```

### Colonnes attendues

```csv
Nom;Prénom;Classe;Options;Classe imposée;Classes interdites;Commentaire
```

### Valeurs

| Colonne              | Type                    | Attendu                           |   |
| -------------------- | ----------------------- | --------------------------------- | - |
| `Nom`                | texte contrôlé          | nom de l’élève                    |   |
| `Prénom`             | texte contrôlé          | prénom de l’élève                 |   |
| `Classe`             | classe source           | classe actuelle                   |   |
| `Options`            | liste d’options         | options séparées par `            | ` |
| `Classe imposée`     | classe cible            | classe obligatoire, si nécessaire |   |
| `Classes interdites` | liste de classes cibles | classes séparées par `            | ` |
| `Commentaire`        | libre                   | précision humaine                 |   |

### Modification manuelle

Normalement non.

Il faut privilégier :

```txt
data/collecte/direction_choix_options_eleves.csv
```

puis relancer la conversion.

## 3. `data/imports/ajustements_manuels.csv`

### Rôle

Appliquer un ajustement manuel après une première répartition automatique.

Ce fichier sert à déplacer un élève vers une autre classe tout en conservant une trace de la décision.

Il est traité par :

```bash
python scripts/04b_tracer_ajustements.py
```

### Source

Ce fichier n’est pas produit par la collecte.

Il est rempli directement par la personne qui arbitre la répartition, après lecture de la première répartition.

### Colonnes attendues

```csv
Nom;Prénom;Nom complet;Classe automatique attendue;Classe demandée;Motif;Auteur;Actif;Commentaire
```

### Valeurs

| Colonne                       | Type                  | Attendu                                       |
| ----------------------------- | --------------------- | --------------------------------------------- |
| `Nom`                         | texte contrôlé        | nom de l’élève                                |
| `Prénom`                      | texte contrôlé        | prénom de l’élève                             |
| `Nom complet`                 | texte contrôlé        | facultatif si nom et prénom sont renseignés   |
| `Classe automatique attendue` | classe cible exacte   | classe où l’algorithme avait placé l’élève    |
| `Classe demandée`             | classe cible exacte   | nouvelle classe demandée                      |
| `Motif`                       | libre mais recommandé | justification de l’ajustement                 |
| `Auteur`                      | libre mais recommandé | personne ayant demandé ou validé l’ajustement |
| `Actif`                       | valeur contrôlée      | `oui` ou `non`                                |
| `Commentaire`                 | libre                 | précision humaine                             |

### Sens de `Classe automatique attendue`

La colonne :

```txt
Classe automatique attendue
```

est une sécurité.

Elle correspond à la classe dans laquelle l’élève a été placé automatiquement avant l’ajustement manuel.

Exemple :

```csv
Nom;Prénom;Classe automatique attendue;Classe demandée;Motif;Auteur;Actif
DUPONT;Lina;5 CASSIOPEE;5 JUPITER;Équilibre pédagogique;Direction;oui
```

L’ajustement signifie :

```txt
Si DUPONT Lina est encore automatiquement en 5 CASSIOPEE,
alors la déplacer vers 5 JUPITER.
```

Si une modification ultérieure du vivier, des options ou des contraintes fait que l’élève n’est plus automatiquement en `5 CASSIOPEE`, l’ajustement doit être refusé ou signalé.

Cette sécurité évite d’appliquer un ancien ajustement devenu incohérent.

### Procédure recommandée

1. Lancer le pipeline une première fois sans ajustement manuel.
2. Lire la répartition automatique.
3. Repérer la classe automatique de l’élève.
4. Renseigner `Classe automatique attendue`.
5. Renseigner `Classe demandée`.
6. Ajouter un motif et un auteur.
7. Relancer le pipeline.
8. Lire le rapport d’ajustements manuels.

Fichiers à consulter après relance :

```txt
build/04b_controle_ajustements_manuels.csv
build/04b_diff_ajustements_manuels.csv
logs/04b_rapport_ajustements_manuels.md
```

### Modification manuelle

Oui.

C’est le principal fichier technique à ouvrir directement pendant une campagne.

## 4. `data/directives/classes_cibles.csv`

### Rôle

Définir les classes à constituer et leurs capacités.

### Source

Produit normalement depuis :

```txt
data/collecte/direction_structure_classes.csv
```

### Colonnes courantes

```csv
Classe cible;Effectif cible;Effectif max;Commentaire
```

### Valeurs

| Colonne          | Type             | Attendu                             |
| ---------------- | ---------------- | ----------------------------------- |
| `Classe cible`   | valeur contrôlée | nom exact de la classe à constituer |
| `Effectif cible` | entier           | effectif souhaité                   |
| `Effectif max`   | entier           | effectif maximum autorisé           |
| `Commentaire`    | libre            | précision humaine                   |

### Modification manuelle

Normalement non.

Corriger plutôt :

```txt
data/collecte/direction_structure_classes.csv
```

puis relancer la conversion.

## 5. `data/directives/options_par_classe.csv`

### Rôle

Déclarer les options ouvertes et les classes compatibles.

### Source

Produit normalement depuis :

```txt
data/collecte/direction_options_ouvertes.csv
```

### Colonnes attendues

```csv
Option;Classes compatibles;Barrette;Contrainte;Commentaire
```

### Valeurs

| Colonne               | Type                    | Attendu                |   |
| --------------------- | ----------------------- | ---------------------- | - |
| `Option`              | option canonique        | nom de l’option        |   |
| `Classes compatibles` | liste de classes cibles | classes séparées par ` | ` |
| `Barrette`            | code court              | groupe organisationnel |   |
| `Contrainte`          | valeur contrôlée        | généralement `dure`    |   |
| `Commentaire`         | libre                   | précision humaine      |   |

### Modification manuelle

Normalement non.

Corriger plutôt :

```txt
data/collecte/direction_options_ouvertes.csv
```

puis relancer la conversion.

## 6. `data/directives/choix_options_cible.csv`

### Rôle

Contenir les choix d’options normalisés.

Ce fichier est généré par :

```bash
python scripts/00_convertir_choix_options.py
```

à partir de :

```txt
data/imports/choix_options_source.csv
```

### Modification manuelle

Non.

Il faut corriger la source :

```txt
data/collecte/direction_choix_options_eleves.csv
```

ou, en usage avancé :

```txt
data/imports/choix_options_source.csv
```

puis relancer le pipeline.

## 7. `data/directives/entrants_sortants.csv`

### Rôle

Déclarer les élèves qui entrent ou sortent du vivier.

### Source

Produit normalement depuis :

```txt
data/collecte/vie_scolaire_mouvements_eleves.csv
```

### Valeurs fréquentes

| Information    | Attendu                                        |
| -------------- | ---------------------------------------------- |
| élève entrant  | élève à ajouter au vivier                      |
| élève sortant  | élève à retirer du vivier                      |
| élève maintenu | élève conservé avec information complémentaire |

### Modification manuelle

Normalement non.

Corriger plutôt :

```txt
data/collecte/vie_scolaire_mouvements_eleves.csv
```

## 8. `data/directives/contraintes_eleves.csv`

### Rôle

Porter les contraintes individuelles de classe.

Exemples :

```txt
classe imposée ;
classe interdite.
```

### Source

Produit normalement depuis :

```txt
data/collecte/vie_scolaire_mouvements_eleves.csv
```

### Valeurs

| Information      | Attendu             |
| ---------------- | ------------------- |
| classe imposée   | classe cible exacte |
| classe interdite | classe cible exacte |

### Modification manuelle

Normalement non.

Corriger plutôt la collecte.

## 9. `data/directives/eleves_a_separer.csv`

### Rôle

Déclarer les paires d’élèves à ne pas mettre ensemble.

### Source

Produit normalement depuis :

```txt
data/collecte/vie_scolaire_separer_regrouper.csv
```

### Principe

Le système fonctionne par paires.

Pour séparer complètement un groupe de plusieurs élèves, il faut déclarer toutes les paires.

Exemple avec 4 élèves :

```txt
A / B
A / C
A / D
B / C
B / D
C / D
```

Soit 6 contraintes.

### Modification manuelle

Normalement non.

Corriger plutôt :

```txt
data/collecte/vie_scolaire_separer_regrouper.csv
```

## 10. `data/directives/eleves_a_regrouper.csv`

### Rôle

Déclarer les paires d’élèves à placer ensemble.

### Source

Produit normalement depuis :

```txt
data/collecte/vie_scolaire_separer_regrouper.csv
```

### Principe

Le système fonctionne par paires.

Si trois élèves doivent être ensemble, il est préférable de documenter clairement le besoin, car les paires peuvent créer des contraintes fortes.

### Modification manuelle

Normalement non.

Corriger plutôt la collecte.

## 11. `data/directives/ulis_notifies.csv`

### Rôle

Signaler les élèves avec suivi, notification ou vigilance.

### Source

Produit normalement depuis :

```txt
data/collecte/suivis_ulis_notifies.csv
```

### Valeurs

| Information       | Attendu                              |
| ----------------- | ------------------------------------ |
| nom et prénom     | élève concerné                       |
| classe préconisée | classe cible, si nécessaire          |
| commentaire       | synthèse du suivi ou de la vigilance |

### Modification manuelle

Normalement non.

Corriger plutôt :

```txt
data/collecte/suivis_ulis_notifies.csv
```

## 12. `data/directives/commentaires_eleves.csv`

### Rôle

Porter des commentaires internes par élève.

### Source

Fichier technique facultatif.

Il n’est pas issu des modèles de collecte principaux.

### Modification manuelle

Usage avancé.

À ne pas utiliser pour porter une contrainte structurante.

Exemple incorrect :

```txt
Commentaire = Ne pas mettre avec MARTIN
```

Exemple correct :

```txt
eleves_a_separer.csv
→ contrainte structurée

commentaires_eleves.csv
→ justification ou note de lecture
```

## 13. `data/directives/mapping_options.csv`

### Rôle

Définir les correspondances entre libellés d’options et options canoniques.

Exemple :

```txt
latin
LAT
LCA
```

peuvent être rattachés à :

```txt
LCA LATIN
```

### Source

Référentiel partagé.

Synchronisé depuis le projet central vers les projets de travail.

### Modification manuelle

Oui, par administrateur.

Il faut le modifier quand un nouveau libellé ProNote ou une nouvelle variante de saisie doit être reconnue.

### Prudence

Ne pas ajouter de règle trop large.

Exemple de risque :

```txt
ESPAGNOL
```

peut être ambigu entre :

```txt
LV1 ESPAGNOL
LV2 ESPAGNOL
LLC ESPAGNOL
```

## 14. `data/directives/matieres_base.csv`

### Rôle

Définir les matières utilisées pour calculer les moyennes.

### Source

Référentiel partagé.

Synchronisé depuis le projet central vers les projets de travail.

### Modification manuelle

Oui, par administrateur.

À modifier seulement si les exports ProNote changent de libellés de matières ou si la règle de calcul évolue.

## 15. `data/projets/projets.csv`

### Rôle

Déclarer les projets connus par l’outil multi-projets.

### Colonnes attendues

```csv
Projet;Niveau;Chemin;Actif;Commentaire
```

### Valeurs

| Colonne       | Type                     | Attendu                        |
| ------------- | ------------------------ | ------------------------------ |
| `Projet`      | identifiant court        | nom utilisé dans les commandes |
| `Niveau`      | texte                    | niveau ou nature du projet     |
| `Chemin`      | chemin relatif ou absolu | dossier du projet              |
| `Actif`       | valeur contrôlée         | `oui` ou `non`                 |
| `Commentaire` | libre                    | précision humaine              |

### Exemple

```csv
Projet;Niveau;Chemin;Actif;Commentaire
4e;4e;../constitution-classes-4e;oui;Jeu de validation 4e
5e_VALIDE;5e;../constitution-classes-5e_VALIDE;oui;Jeu de validation 5e
DEMO;DEMO;../constitution-classes-DEMO;oui;Jeu de démonstration synthétique anonyme
```

### Modification manuelle

Oui, par administrateur.

## Synthèse : que faut-il ouvrir ?

### À ouvrir en priorité

```txt
data/collecte/
```

### À ouvrir seulement pour ajustement manuel

```txt
data/imports/ajustements_manuels.csv
```

### À ouvrir seulement pour maintenance technique

```txt
data/directives/mapping_options.csv
data/directives/matieres_base.csv
data/projets/projets.csv
```

### À ne pas modifier directement en usage normal

```txt
data/directives/classes_cibles.csv
data/directives/options_par_classe.csv
data/directives/choix_options_cible.csv
data/directives/entrants_sortants.csv
data/directives/contraintes_eleves.csv
data/directives/eleves_a_separer.csv
data/directives/eleves_a_regrouper.csv
data/directives/ulis_notifies.csv
data/imports/manifest_imports.csv
data/imports/choix_options_source.csv
```

## Règle finale

Si une information vient d’un service, elle doit idéalement passer par :

```txt
modeles_a_transmettre/
data/collecte/
```

Si une information corrige une répartition déjà produite, elle peut passer par :

```txt
data/imports/ajustements_manuels.csv
```

Si une information concerne le fonctionnement permanent de l’outil, elle relève plutôt des référentiels :

```txt
data/directives/mapping_options.csv
data/directives/matieres_base.csv
data/projets/projets.csv
```

## Fichiers de contrôle générés par le pipeline (`build/`)

Ces fichiers sont produits automatiquement à chaque exécution. Ils ne sont pas à modifier manuellement, mais sont utiles pour le diagnostic.

Le détail de chaque étape et de ses sorties est documenté dans `docs/08_reference_pipeline_actuelle.md`.

### Fichiers de contrôle du vivier (étape 3)

| Fichier | Rôle |
| ------- | ---- |
| `build/03_controle_vivier.csv` | contrôle général du vivier constitué |
| `build/03_entrants_ignores.csv` | entrants déclarés dans `entrants_sortants.csv` non rapprochés à un élève connu |
| `build/03_contraintes_eleves_non_rapproches.csv` | contraintes nominatives de `contraintes_eleves.csv` non rapprochées à un élève du vivier ; un nom mal saisi ou absent du vivier apparaît ici |

### Fichiers de normalisation des options (étape 3a)

| Fichier | Rôle |
| ------- | ---- |
| `build/03a_options_normalisation.csv` | options normalisées pour tous les élèves du vivier |
| `build/03a_options_non_reconnues.csv` | options portées par des élèves mais absentes du mapping ; à corriger dans `data/directives/mapping_options.csv` |

### Fichiers de combinaisons d’options (étape 3a2)

| Fichier | Rôle |
| ------- | ---- |
| `build/03a2_profils_options.csv` | profils de combinaisons d’options observés dans le vivier |
| `build/03a2_paires_options.csv` | paires d’options co-portées par des élèves |
| `build/03a2_options_capacites.csv` | capacité disponible par option selon les classes ouvertes |

### Fichiers de précontrôle (étape 3b)

| Fichier | Rôle |
| ------- | ---- |
| `build/03b_precontrole.csv` | résultat global du précontrôle |
| `build/03b_precontrole_eleves.csv` | élèves concernés par des anomalies de précontrôle |
| `build/03b_precontrole_profils_options.csv` | profils d’options incompatibles avec les classes disponibles |

### Fichiers de traçabilité des ajustements manuels (étape 4b)

| Fichier | Rôle |
| ------- | ---- |
| `build/04b_repartition_automatique_initiale.csv` | copie de la répartition automatique avant ajustements |
| `build/04b_repartition_apres_ajustements.csv` | copie de la répartition après application des ajustements |
| `build/04b_diff_ajustements_manuels.csv` | différentiel : liste des élèves déplacés |
| `build/04b_controle_ajustements_manuels.csv` | contrôle de validité de chaque ajustement demandé |

