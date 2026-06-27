# Données à collecter

## Objectif

Ce document liste les informations à réunir avant de lancer une campagne de constitution de classes.

Il complète :

```txt
docs/02_mode_operatoire_annuel.md
docs/04_fichiers_de_collecte.md
docs/05_modeles_emails.md
```

Le principe est de séparer clairement :

```txt
les exports ProNote ;
les décisions de structure ;
les choix d’options ;
les mouvements d’élèves ;
les contraintes vie scolaire ;
les suivis particuliers ;
les ajustements manuels après première répartition.
```

## Vue d’ensemble

| Donnée                          | Source principale               | Fichier de collecte ou dossier         | Obligatoire                          |
| ------------------------------- | ------------------------------- | -------------------------------------- | ------------------------------------ |
| Listes d’élèves ProNote         | ProNote / secrétariat           | `data/pronote/classes/`                | Oui                                  |
| Résultats ProNote               | ProNote / secrétariat           | `data/pronote/resultats/`              | Fortement recommandé                 |
| Manifest des exports            | Direction / secrétariat         | `direction_manifest_imports.csv`       | Recommandé si noms ambigus           |
| Structure des classes           | Direction                       | `direction_structure_classes.csv`      | Oui                                  |
| Options ouvertes                | Direction                       | `direction_options_ouvertes.csv`       | Oui si options contraignantes        |
| Choix d’options nominatifs      | Direction / secrétariat         | `direction_choix_options_eleves.csv`   | Seulement si données nominatives     |
| Entrants / sortants / maintenus | Vie scolaire / direction        | `vie_scolaire_mouvements_eleves.csv`   | Recommandé                           |
| Élèves à séparer / regrouper    | Vie scolaire / équipes          | `vie_scolaire_separer_regrouper.csv`   | Selon besoin                         |
| ULIS / notifiés / suivis        | ULIS / direction / vie scolaire | `suivis_ulis_notifies.csv`             | Recommandé                           |
| Ajustements manuels             | Responsable de la répartition   | `data/imports/ajustements_manuels.csv` | Après première répartition seulement |

## 1. Exports ProNote — listes d’élèves

À demander au secrétariat ou à la personne qui extrait les données ProNote.

Dossier cible :

```txt
data/pronote/classes/
```

Contenu attendu :

```txt
un fichier CSV par classe source ;
un élève par ligne ;
nom ;
prénom ;
classe actuelle ;
options ou groupes si présents dans l’export.
```

Exemples :

```txt
5_CASSIOPEE.csv
5_JUPITER.csv
5_MARS.csv
```

Points de vigilance :

```txt
exporter toutes les classes sources du niveau ;
vérifier que les élèves sortants connus ne restent pas sans indication ;
éviter les fichiers Excel si possible, préférer CSV ;
ne pas modifier manuellement les exports ProNote sauf nécessité.
```

## 2. Exports ProNote — résultats

À demander au secrétariat ou à la personne qui extrait les résultats.

Dossier cible :

```txt
data/pronote/resultats/
```

Contenu attendu :

```txt
exports de résultats par classe et par période ;
moyennes ou résultats par matière ;
identité élève permettant le rapprochement avec les listes de classe.
```

Exemples :

```txt
resultats_5_CASSIOPEE_S1.csv
resultats_5_CASSIOPEE_S2.csv
```

Les résultats permettent d’équilibrer les classes par profils scolaires.

Si certains résultats manquent, le pipeline peut continuer, mais il signalera les élèves sans moyenne annuelle.

## 3. Manifest des imports ProNote

Fichier de collecte :

```txt
data/collecte/direction_manifest_imports.csv
```

Modèle à transmettre :

```txt
modeles_a_transmettre/direction_manifest_imports.csv
```

À utiliser si les noms des fichiers ProNote sont ambigus ou non normalisés.

Colonnes :

```csv
Type export;Nom fichier;Classe source;Période;Actif;Commentaire
```

À collecter :

```txt
type d’export : classe ou resultats ;
nom exact du fichier CSV ;
classe source ;
période pour les résultats ;
statut actif oui/non.
```

Exemple :

```csv
Type export;Nom fichier;Classe source;Période;Actif;Commentaire
classe;export_liste_001.csv;5 CASSIOPEE;;oui;
resultats;export_resultats_001.csv;5 CASSIOPEE;S1;oui;
```

Si ce fichier est vide, le pipeline utilise l’inférence historique par nom de fichier lorsque c’est possible.

## 4. Structure des classes à constituer

Fichier de collecte :

```txt
data/collecte/direction_structure_classes.csv
```

Modèle à transmettre :

```txt
modeles_a_transmettre/direction_structure_classes.csv
```

À demander à la direction.

Colonnes :

```csv
Niveau;Classe cible;Effectif cible;Effectif max;Commentaire
```

À collecter :

```txt
nom exact de chaque classe cible ;
effectif cible ;
effectif maximum accepté ;
commentaire éventuel.
```

Exemple :

```csv
Niveau;Classe cible;Effectif cible;Effectif max;Commentaire
4e;4 DUMAS;24;25;
4e;4 HUGO;24;25;
4e;4 MOLIERE;26;27;
```

Points de vigilance :

```txt
la somme des effectifs cibles doit être cohérente avec le vivier ;
l’effectif cible ne doit pas dépasser l’effectif max ;
les noms de classes doivent être stables et identiques dans tous les fichiers.
```

## 5. Options ouvertes et classes compatibles

Fichier de collecte :

```txt
data/collecte/direction_options_ouvertes.csv
```

Modèle à transmettre :

```txt
modeles_a_transmettre/direction_options_ouvertes.csv
```

À demander à la direction.

Colonnes :

```csv
Niveau;Option;Classe compatible;Barrette;Contrainte;Actif;Commentaire
```

À collecter :

```txt
option ouverte ;
classes compatibles ;
barrette éventuelle ;
niveau de contrainte ;
statut actif oui/non.
```

Exemple :

```csv
Niveau;Option;Classe compatible;Barrette;Contrainte;Actif;Commentaire
4e;LCA LATIN;4 DUMAS;LCA;dure;oui;
4e;LCA LATIN;4 MOLIERE;LCA;dure;oui;
4e;FOOTBALL;4 HUGO;FOOT;dure;oui;
```

Règle importante :

```txt
une ligne = une option compatible avec une classe.
```

Le convertisseur regroupe ensuite les lignes par option.

## 6. Choix d’options nominatifs

Fichier de collecte :

```txt
data/collecte/direction_choix_options_eleves.csv
```

Modèle à transmettre :

```txt
modeles_a_transmettre/direction_choix_options_eleves.csv
```

À demander seulement si l’établissement dispose d’un document nominatif élève par élève.

Colonnes :

```csv
Nom;Prénom;Classe actuelle;Option 1;Option 2;Option 3;Option 4;Commentaire
```

Exemple :

```csv
Nom;Prénom;Classe actuelle;Option 1;Option 2;Option 3;Option 4;Commentaire
DUPONT;Lina;5 CASSIOPEE;LCA LATIN;;;;
MARTIN;Noé;5 MARS;FOOTBALL;;;;
DURAND;Emma;5 VENUS;LV1 ESPAGNOL;LLC ESPAGNOL;;;
```

Règle importante :

```txt
ce fichier ne doit être rempli que s’il existe une information nominative.
```

S’il n’existe qu’un tableau global ou une matrice de répartition des options, il faut plutôt renseigner :

```txt
direction_options_ouvertes.csv
```

Le fichier nominatif produit ensuite :

```txt
data/imports/choix_options_source.csv
```

puis le script suivant normalise les choix :

```bash
python scripts/00_convertir_choix_options.py
```

## 7. Mouvements d’élèves

Fichier de collecte :

```txt
data/collecte/vie_scolaire_mouvements_eleves.csv
```

Modèle à transmettre :

```txt
modeles_a_transmettre/vie_scolaire_mouvements_eleves.csv
```

À demander à la vie scolaire, aux CPE ou à la direction.

Colonnes :

```csv
Nom;Prénom;Classe actuelle;Statut;Classe demandée;Classe imposée;Classe interdite;Motif;Actif;Commentaire
```

À collecter :

```txt
élèves sortants ;
élèves entrants ;
élèves maintenus ;
classe demandée si connue ;
classe imposée si décision ferme ;
classe interdite si incompatibilité forte ;
motif.
```

Valeurs attendues pour `Statut` :

```txt
sortant
entrant
maintenu
```

Exemple :

```csv
Nom;Prénom;Classe actuelle;Statut;Classe demandée;Classe imposée;Classe interdite;Motif;Actif;Commentaire
DUPONT;Lina;5 CASSIOPEE;sortant;;;;Départ établissement;oui;
MARTIN;Noé;5 MARS;entrant;4 HUGO;;;Arrivée confirmée;oui;
DURAND;Emma;5 VENUS;maintenu;;4 VERNE;4 DUMAS;Contrainte vie scolaire;oui;
```

Différence entre les colonnes :

```txt
Classe demandée : préférence ou demande à examiner ;
Classe imposée : contrainte forte ;
Classe interdite : classe à éviter impérativement.
```

## 8. Élèves à séparer ou à regrouper

Fichier de collecte :

```txt
data/collecte/vie_scolaire_separer_regrouper.csv
```

Modèle à transmettre :

```txt
modeles_a_transmettre/vie_scolaire_separer_regrouper.csv
```

À demander à la vie scolaire, aux CPE, à la direction ou aux équipes pédagogiques.

Colonnes :

```csv
Type;Nom élève 1;Prénom élève 1;Nom élève 2;Prénom élève 2;Motif;Actif;Commentaire
```

Valeurs attendues pour `Type` :

```txt
séparer
regrouper
```

Exemple :

```csv
Type;Nom élève 1;Prénom élève 1;Nom élève 2;Prénom élève 2;Motif;Actif;Commentaire
séparer;DUPONT;Lina;MARTIN;Noé;Conflit signalé;oui;
regrouper;DURAND;Emma;PETIT;Ilyes;Appui pédagogique;oui;
```

Règles de saisie :

```txt
ne saisir que les contraintes réellement utiles ;
éviter les demandes de confort non arbitrées ;
renseigner un motif court ;
désactiver une ligne avec Actif = non plutôt que la supprimer si elle doit rester tracée.
```

## 9. ULIS, notifications et suivis particuliers

Fichier de collecte :

```txt
data/collecte/suivis_ulis_notifies.csv
```

Modèle à transmettre :

```txt
modeles_a_transmettre/suivis_ulis_notifies.csv
```

À demander au référent ULIS, à la direction, à la vie scolaire ou aux équipes de suivi.

Colonnes :

```csv
Nom;Prénom;Classe actuelle;Type suivi;Classe préconisée;Préconisation;Actif;Commentaire
```

Valeurs usuelles pour `Type suivi` :

```txt
ULIS
notification
PAP
PAI
PPRE
autre
```

Exemple :

```csv
Nom;Prénom;Classe actuelle;Type suivi;Classe préconisée;Préconisation;Actif;Commentaire
DUPONT;Lina;5 CASSIOPEE;ULIS;4 HUGO;Éviter l’isolement;oui;
MARTIN;Noé;5 MARS;notification;4 VERNE;Vigilance répartition;oui;
DURAND;Emma;5 VENUS;PAP;;Binôme stable conseillé;oui;
```

À collecter :

```txt
type de suivi ;
classe préconisée si elle existe ;
vigilance ou préconisation courte ;
commentaire complémentaire éventuel.
```

## 10. Fichiers permanents à maintenir

Certains fichiers ne sont pas à collecter auprès des services chaque année.

Ils sont maintenus dans le projet.

### `mapping_options.csv`

Chemin :

```txt
data/directives/mapping_options.csv
```

Utilité :

```txt
reconnaître les libellés d’options issus de ProNote ou des fichiers de collecte ;
convertir les variantes vers une option canonique ;
ignorer certaines options communes non contraignantes.
```

Ce fichier doit contenir des données permanentes.

Il ne doit pas être remis à vide.

### `matieres_base.csv`

Chemin :

```txt
data/directives/matieres_base.csv
```

Utilité :

```txt
définir les matières prises en compte dans les moyennes ;
harmoniser les libellés de matières ;
éviter les incohérences entre exports de résultats.
```

Ce fichier doit contenir des données permanentes.

Il ne doit pas être remis à vide.

## 11. Ajustements manuels après répartition

Fichier technique :

```txt
data/imports/ajustements_manuels.csv
```

Ce fichier n’est pas un fichier de collecte initiale.

Il sert après une première répartition automatique, lorsqu’un arbitrage humain impose un déplacement.

Colonnes :

```csv
Nom;Prénom;Nom complet;Classe automatique attendue;Classe demandée;Motif;Auteur;Actif;Commentaire
```

À renseigner :

```txt
élève concerné ;
classe automatique attendue ;
classe demandée ;
motif ;
auteur de l’ajustement ;
actif oui/non.
```

La colonne `Classe automatique attendue` est une sécurité.

Si l’algorithme ne place plus l’élève dans cette classe automatique lors d’un run ultérieur, l’ajustement est refusé.

## 12. Ordre conseillé de collecte

Ordre recommandé :

```txt
1. Structure des classes
2. Options ouvertes
3. Exports ProNote listes de classes
4. Exports ProNote résultats
5. Manifest des imports si nécessaire
6. Choix d’options nominatifs si disponibles
7. Mouvements entrants/sortants
8. Élèves à séparer ou regrouper
9. ULIS, notifiés et suivis particuliers
10. Ajustements manuels après première répartition seulement
```

## 13. Contrôle avant lancement

Avant de lancer le pipeline, vérifier :

```txt
les exports ProNote sont dans les bons dossiers ;
les fichiers de collecte sont dans data/collecte/ ;
les en-têtes CSV n’ont pas été modifiés ;
les classes citées existent dans la structure cible ;
les options citées existent ou sont mappées ;
les lignes de test ont été supprimées ;
les fichiers permanents mapping_options.csv et matieres_base.csv sont conservés.
```

Puis exécuter :

```bash
python scripts/outils/collecte.py verifier
python scripts/outils/collecte.py convertir --dry-run
python scripts/outils/collecte.py convertir
```

## 14. Ce qui peut rester vide

Les fichiers suivants peuvent rester vides si les informations correspondantes n’existent pas :

```txt
direction_manifest_imports.csv
direction_choix_options_eleves.csv
vie_scolaire_mouvements_eleves.csv
vie_scolaire_separer_regrouper.csv
suivis_ulis_notifies.csv
```

Les fichiers suivants sont en revanche généralement nécessaires pour une campagne réelle :

```txt
direction_structure_classes.csv
direction_options_ouvertes.csv
```

Les dossiers ProNote suivants doivent contenir les exports nécessaires :

```txt
data/pronote/classes/
data/pronote/resultats/
```

