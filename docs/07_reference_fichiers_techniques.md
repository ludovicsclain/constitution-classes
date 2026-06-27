# Référence des fichiers techniques

## Objectif

Ce document décrit les fichiers techniques utilisés par le projet de constitution des classes.

Il complète :

```txt
docs/02_mode_operatoire_annuel.md
docs/03_donnees_a_collecter.md
docs/04_fichiers_de_collecte.md
docs/06_depannage.md
docs/08_reference_pipeline_actuelle.md
```

Il distingue :

```txt
les fichiers de collecte ;
les fichiers d’import ;
les fichiers de directives ;
les fichiers intermédiaires produits dans build/ ;
les rapports produits dans logs/ ;
les exports finaux produits dans sorties/.
```

## 1. Organisation générale

Arborescence fonctionnelle simplifiée :

```txt
data/
  collecte/
  imports/
  directives/
  pronote/
    classes/
    resultats/
  projets/

build/
logs/
sorties/
  classes/

modeles_a_transmettre/
scripts/
docs/
```

Rôle des principaux dossiers :

```txt
data/collecte/
→ fichiers CSV user friendly complétés par les services

modeles_a_transmettre/
→ modèles CSV vierges à transmettre aux services

data/imports/
→ fichiers d’entrée technique, souvent issus d’une conversion

data/directives/
→ paramètres et contraintes utilisés par le pipeline

data/pronote/classes/
→ exports ProNote de listes d’élèves

data/pronote/resultats/
→ exports ProNote de résultats

build/
→ fichiers intermédiaires et contrôles CSV

logs/
→ rapports lisibles en Markdown

sorties/
→ répartition finale et exports par classe
```

## 2. Encodage et séparateur CSV

Tous les fichiers CSV du projet utilisent le séparateur :

```txt
;
```

L’encodage recommandé est :

```txt
utf-8-sig
```

Les fonctions internes acceptent généralement aussi :

```txt
utf-8
cp1252
latin1
```

Les fichiers CSV doivent conserver leurs en-têtes.

## 3. `data/collecte/`

Ce dossier contient les fichiers de collecte complétés par les services.

Ils sont vérifiés et convertis par :

```bash
python scripts/outils/collecte.py verifier
python scripts/outils/collecte.py convertir
```

Les fichiers attendus sont :

```txt
direction_manifest_imports.csv
direction_structure_classes.csv
direction_options_ouvertes.csv
direction_choix_options_eleves.csv
vie_scolaire_mouvements_eleves.csv
vie_scolaire_separer_regrouper.csv
suivis_ulis_notifies.csv
```

Ces fichiers ne sont pas directement utilisés par le pipeline principal.

Ils alimentent les fichiers techniques de `data/imports/` et `data/directives/`.

## 4. `modeles_a_transmettre/`

Ce dossier contient les mêmes fichiers que `data/collecte/`, mais vides.

Ils servent de modèles à envoyer aux services.

Commande de création ou de complétion :

```bash
python scripts/outils/collecte.py init-modeles
```

Fichiers :

```txt
direction_manifest_imports.csv
direction_structure_classes.csv
direction_options_ouvertes.csv
direction_choix_options_eleves.csv
vie_scolaire_mouvements_eleves.csv
vie_scolaire_separer_regrouper.csv
suivis_ulis_notifies.csv
```

Ces fichiers ne doivent contenir que les en-têtes, sauf si l’on veut fournir un exemple volontairement.

## 5. `data/imports/`

Ce dossier contient des fichiers d’entrée technique.

### `manifest_imports.csv`

Rôle :

```txt
déclarer explicitement les exports ProNote à utiliser ;
associer chaque fichier à un type d’export ;
indiquer la classe source ;
indiquer la période pour les résultats.
```

Colonnes :

```csv
Type;Fichier;Classe source;Période;Actif;Commentaire
```

Origine possible :

```txt
data/collecte/direction_manifest_imports.csv
```

Conversion :

```bash
python scripts/outils/collecte.py convertir
```

Utilisé par :

```txt
scripts/01_import_pronote.py
scripts/02_calcul_moyennes.py
```

Si le fichier est absent ou vide, les scripts utilisent l’inférence historique par nom de fichier lorsque c’est possible.

### `choix_options_source.csv`

Rôle :

```txt
stocker les choix d’options nominatifs avant normalisation ;
servir d’entrée à 00_convertir_choix_options.py.
```

Colonnes techniques actuelles :

```csv
Nom;Prénom;Classe;Options;Classe imposée;Classes interdites;Commentaire
```

Origine possible :

```txt
data/collecte/direction_choix_options_eleves.csv
```

Le fichier de collecte contient des colonnes `Option 1`, `Option 2`, `Option 3`, `Option 4`.

La conversion regroupe ces colonnes dans la colonne technique :

```txt
Options
```

avec le séparateur :

```txt
|
```

Utilisé par :

```txt
scripts/00_convertir_choix_options.py
```

Produit ensuite :

```txt
data/directives/choix_options_cible.csv
```

Ce fichier peut rester vide si aucun choix d’options nominatif n’est disponible.

### `ajustements_manuels.csv`

Rôle :

```txt
tracer les déplacements manuels après première répartition ;
sécuriser les ajustements grâce à la classe automatique attendue.
```

Colonnes :

```csv
Nom;Prénom;Nom complet;Classe automatique attendue;Classe demandée;Motif;Auteur;Actif;Commentaire
```

Utilisé par :

```txt
scripts/04b_tracer_ajustements.py
```

Règle importante :

```txt
si Classe automatique attendue ne correspond plus à la classe calculée,
l’ajustement est refusé.
```

Ce fichier n’est pas généré par la collecte user friendly.

Il est généralement vide avant la première répartition.

## 6. `data/directives/`

Ce dossier contient les paramètres et contraintes du pipeline.

### `classes_cibles.csv`

Rôle :

```txt
définir les classes à constituer ;
fixer l’effectif cible ;
fixer l’effectif maximum.
```

Colonnes usuelles :

```csv
Classe cible;Effectif cible;Effectif max;Commentaire
```

ou structure équivalente selon l’en-tête technique existant.

Origine possible :

```txt
data/collecte/direction_structure_classes.csv
```

Utilisé par :

```txt
scripts/03b_precontrole.py
scripts/04_repartition.py
scripts/05_controles.py
```

Ce fichier est nécessaire pour une campagne réelle.

### `options_par_classe.csv`

Rôle :

```txt
définir les options contraignantes ;
indiquer les classes compatibles ;
identifier les barrettes ;
indiquer le type de contrainte.
```

Colonnes :

```csv
Option;Classes compatibles;Barrette;Contrainte;Commentaire
```

Exemple :

```csv
LCA LATIN;4 DUMAS|4 MOLIERE|4 ROSTAND;LCA;dure;
FOOTBALL;4 HUGO|4 VERNE;FOOT;dure;
```

Origine possible :

```txt
data/collecte/direction_options_ouvertes.csv
```

Utilisé par :

```txt
scripts/03a_normaliser_options.py
scripts/03a2_combinaisons_options.py
scripts/03b_precontrole.py
scripts/04_repartition.py
scripts/05_controles.py
```

Ce fichier est généralement nécessaire si des options contraignent la répartition.

### `choix_options_cible.csv`

Rôle :

```txt
stocker les choix d’options nominatifs normalisés ;
associer un élève à une ou plusieurs options cibles.
```

Produit par :

```txt
scripts/00_convertir_choix_options.py
```

À partir de :

```txt
data/imports/choix_options_source.csv
```

Utilisé par :

```txt
scripts/03_prepare_vivier.py
scripts/03a_normaliser_options.py
```

Ce fichier peut être vide si aucun choix nominatif n’est disponible.

### `mapping_options.csv`

Rôle :

```txt
reconnaître les variantes de libellés d’options ;
convertir les libellés source vers des options canoniques ;
ignorer certaines options communes non contraignantes.
```

Colonnes :

```csv
Libellé source;Option canonique;Actif;Commentaire
```

Exemple :

```csv
LLC CRÉOLE;LLC CREOLE;oui;
BILANGUE ESPAGNOL;LV1 ESPAGNOL;oui;
ANGLAIS LV1;LV1 ANGLAIS;oui;Option commune non contraignante
```

Utilisé par :

```txt
scripts/00_convertir_choix_options.py
scripts/03a_normaliser_options.py
scripts/lib/options_normalisation.py
```

Ce fichier est permanent.

Il ne doit pas être remis à vide.

### `matieres_base.csv`

Rôle :

```txt
définir les matières prises en compte pour les moyennes ;
normaliser les libellés de matières ;
éviter que des matières parasites perturbent les équilibres.
```

Utilisé par :

```txt
scripts/02_calcul_moyennes.py
```

Ce fichier est permanent.

Il ne doit pas être remis à vide.

### `entrants_sortants.csv`

Rôle :

```txt
déclarer les élèves entrants ;
déclarer les élèves sortants ;
indiquer certains mouvements ou situations particulières.
```

Origine possible :

```txt
data/collecte/vie_scolaire_mouvements_eleves.csv
```

Utilisé par :

```txt
scripts/01_import_pronote.py
scripts/03_prepare_vivier.py
```

Ce fichier peut rester vide hors campagne réelle.

### `contraintes_eleves.csv`

Rôle :

```txt
déclarer les classes imposées ;
déclarer les classes interdites ;
porter certaines contraintes individuelles.
```

Origine possible :

```txt
data/collecte/vie_scolaire_mouvements_eleves.csv
```

Utilisé par :

```txt
scripts/03b_precontrole.py
scripts/04_repartition.py
scripts/05_controles.py
```

Ce fichier peut rester vide hors campagne réelle.

### `eleves_a_separer.csv`

Rôle :

```txt
déclarer les paires d’élèves à ne pas placer ensemble.
```

Colonnes actuellement utilisées :

```csv
Nom 1;Prénom 1;Nom 2;Prénom 2;Contrainte;Commentaire
```

Origine possible :

```txt
data/collecte/vie_scolaire_separer_regrouper.csv
```

Utilisé par :

```txt
scripts/04_repartition.py
scripts/05_controles.py
```

Ce fichier peut rester vide hors campagne réelle.

### `eleves_a_regrouper.csv`

Rôle :

```txt
déclarer les paires d’élèves à placer ensemble si possible.
```

Colonnes actuellement utilisées :

```csv
Nom 1;Prénom 1;Nom 2;Prénom 2;Contrainte;Commentaire
```

Origine possible :

```txt
data/collecte/vie_scolaire_separer_regrouper.csv
```

Utilisé par :

```txt
scripts/04_repartition.py
scripts/05_controles.py
```

Ce fichier peut rester vide hors campagne réelle.

### `ulis_notifies.csv`

Rôle :

```txt
déclarer les élèves ULIS, notifiés ou suivis ;
porter une classe préconisée ;
porter une vigilance dans le commentaire.
```

Colonnes actuellement utilisées :

```csv
Nom;Prénom;Classe préconisée;Commentaire
```

Origine possible :

```txt
data/collecte/suivis_ulis_notifies.csv
```

Utilisé par :

```txt
scripts/03_prepare_vivier.py
scripts/04_repartition.py
scripts/05_controles.py
```

Ce fichier peut rester vide hors campagne réelle.

### `commentaires_eleves.csv`

Rôle :

```txt
porter des commentaires individuels complémentaires ;
enrichir les contrôles ou exports selon les besoins.
```

Ce fichier peut rester vide.

### Fichiers généralement vides hors campagne réelle

```txt
classes_cibles.csv
options_par_classe.csv
choix_options_cible.csv
entrants_sortants.csv
contraintes_eleves.csv
eleves_a_separer.csv
eleves_a_regrouper.csv
ulis_notifies.csv
commentaires_eleves.csv
```

### Fichiers permanents à conserver avec contenu

```txt
mapping_options.csv
matieres_base.csv
```

## 7. `data/pronote/`

### `data/pronote/classes/`

Rôle :

```txt
contenir les exports ProNote de listes d’élèves ;
servir de source à l’import initial.
```

Utilisé par :

```txt
scripts/01_import_pronote.py
```

Si `manifest_imports.csv` contient des entrées de type `classe`, ces entrées pilotent l’import.

Sinon, les fichiers CSV du dossier sont parcourus.

### `data/pronote/resultats/`

Rôle :

```txt
contenir les exports ProNote de résultats ;
servir au calcul des moyennes annuelles.
```

Utilisé par :

```txt
scripts/02_calcul_moyennes.py
```

Si `manifest_imports.csv` contient des entrées de type `resultats`, ces entrées pilotent l’import.

Sinon, les fichiers CSV du dossier sont parcourus.

## 8. `data/projets/`

### `projets.csv`

Rôle :

```txt
déclarer les projets de niveau gérés depuis le projet central.
```

Colonnes :

```csv
Projet;Niveau;Chemin;Actif;Commentaire
```

Exemple :

```csv
4e;4e;../constitution-classes-4e;oui;Jeu de validation 4e
5e_VALIDE;5e;../constitution-classes-5e_VALIDE;oui;Jeu de validation 5e
```

Utilisé par :

```txt
scripts/outils/projets.py
```

Commandes liées :

```bash
python scripts/outils/projets.py list
python scripts/outils/projets.py sync
python scripts/outils/projets.py run 4e
```

La synchronisation copie depuis le projet central vers les projets déclarés :

```txt
scripts/
run.sh
data/directives/mapping_options.csv
data/directives/matieres_base.csv
modeles_a_transmettre/
```

Elle synchronise donc :

```txt
le socle technique ;
les référentiels partagés ;
les modèles vierges à transmettre aux services.
```

Elle ne doit pas remplacer les données propres au niveau, notamment :

```txt
exports ProNote ;
fichiers de collecte complétés ;
classes_cibles.csv ;
options_par_classe.csv ;
résultats intermédiaires ;
logs ;
sorties finales.
```

## 9. `build/` — fichiers intermédiaires

Le dossier `build/` contient les fichiers CSV générés par les scripts.

Ils servent au contrôle et au diagnostic.

Ils peuvent être supprimés et régénérés.

### Collecte

```txt
collecte_controle.csv
collecte_conversion_resume.csv
```

Produits par :

```txt
scripts/outils/collecte.py
```

### Étape 00 — choix d’options

```txt
00_choix_options_colonnes_non_reconnues.csv
00_choix_options_lignes_sans_option.csv
00_choix_options_fragments_non_reconnus.csv
```

Produit principal :

```txt
data/directives/choix_options_cible.csv
```

### Étape 01 — import ProNote

```txt
01_classes_compilees.csv
01_controle_import.csv
01_doublons_eleves.csv
01_eleves_avec_sortie.csv
```

### Étape 02 — moyennes

```txt
02_resultats_par_periode.csv
02_controle_resultats.csv
02_moyennes_annuelles.csv
02_classes_avec_moyennes.csv
02_resultats_non_rapproches.csv
02_classes_sans_moyenne.csv
```

### Étape 03 — vivier

```txt
03_eleves_a_repartir.csv
03_eleves_exclus.csv
03_controle_vivier.csv
03_entrants_ignores.csv
03_choix_options_non_rapproches.csv
```

### Étape 03a — normalisation des options

```txt
03a_options_normalisation.csv
03a_options_non_reconnues.csv
```

Le fichier suivant est aussi réécrit :

```txt
03_eleves_a_repartir.csv
```

### Étape 03a2 — combinaisons d’options

```txt
03a2_profils_options.csv
03a2_paires_options.csv
03a2_options_capacites.csv
```

### Étape 03b — précontrôle

```txt
03b_precontrole.csv
03b_precontrole_eleves.csv
03b_precontrole_profils_options.csv
```

### Étape 04 — répartition

```txt
04_repartition_brouillon.csv
04_eleves_non_places.csv
04_controle_repartition.csv
04_controle_options.csv
```

### Étape 04b — ajustements manuels

```txt
04b_repartition_automatique_initiale.csv
04b_repartition_apres_ajustements.csv
04b_diff_ajustements_manuels.csv
04b_controle_ajustements_manuels.csv
```

Le fichier suivant est réécrit après ajustements :

```txt
04_repartition_brouillon.csv
```

### Étape 05 — contrôles finaux

```txt
05_controle_general.csv
05_controle_classes.csv
05_controle_options.csv
05_erreurs_alertes.csv
```

## 10. `logs/` — rapports Markdown

Le dossier `logs/` contient des rapports lisibles.

Ils peuvent être supprimés et régénérés.

Rapports principaux :

```txt
collecte_rapport.md
00_rapport_conversion_choix_options.md
01_rapport_import.md
02_rapport_moyennes.md
03_rapport_vivier.md
03a_rapport_normalisation_options.md
03a2_rapport_combinaisons_options.md
03b_rapport_precontrole.md
04_rapport_repartition.md
04b_rapport_ajustements_manuels.md
05_rapport_controle.md
```

Usage recommandé :

```txt
lire les rapports logs/ pour comprendre ;
ouvrir les CSV build/ pour filtrer, trier ou diagnostiquer précisément.
```

## 11. `sorties/` — exports finaux

Le dossier `sorties/` contient le résultat final.

Fichiers principaux :

```txt
sorties/repartition_complete.csv
sorties/manifest.md
sorties/classes/
```

### `sorties/repartition_complete.csv`

Rôle :

```txt
fichier complet de la répartition finale ;
une ligne par élève ;
classe attribuée ;
informations utiles au contrôle.
```

### `sorties/classes/`

Rôle :

```txt
un fichier CSV par classe finale ;
fichiers destinés à la transmission ou à l’exploitation administrative.
```

### `sorties/manifest.md`

Rôle :

```txt
résumer les exports produits ;
indiquer les fichiers disponibles ;
servir de point de contrôle final.
```

## 12. Fichiers temporaires et sauvegardes

### `build/backup_collecte/`

Créé par :

```bash
python scripts/outils/collecte.py convertir
```

Rôle :

```txt
sauvegarder les fichiers techniques avant écriture ;
permettre une restauration après test ou erreur.
```

Ce dossier peut être supprimé après validation.

### `build/tests_collecte_*`

Créé manuellement pendant les tests.

Rôle :

```txt
sauvegarder temporairement les fichiers de collecte avant injection de données de test.
```

Ces dossiers peuvent être supprimés après validation.

## 13. Fichiers à ne pas versionner ou conserver inutilement

Fichiers parasites macOS :

```txt
.DS_Store
._*
```

Dossiers Python :

```txt
__pycache__/
```

Nettoyage :

```bash
find . -name "._*" -delete
find . -name ".DS_Store" -delete
find . -type d -name "__pycache__" -prune -exec rm -rf {} +
```

## 14. Ordre de lecture des fichiers en cas de problème

### Problème de collecte

```txt
logs/collecte_rapport.md
build/collecte_controle.csv
build/collecte_conversion_resume.csv
```

### Problème d’import ProNote

```txt
logs/01_rapport_import.md
build/01_controle_import.csv
build/01_doublons_eleves.csv
build/01_eleves_avec_sortie.csv
```

### Problème de résultats

```txt
logs/02_rapport_moyennes.md
build/02_resultats_non_rapproches.csv
build/02_classes_sans_moyenne.csv
```

### Problème d’options

```txt
logs/03a_rapport_normalisation_options.md
build/03a_options_non_reconnues.csv
logs/03a2_rapport_combinaisons_options.md
build/03a2_profils_options.csv
build/03a2_paires_options.csv
```

### Problème bloquant avant répartition

```txt
logs/03b_rapport_precontrole.md
build/03b_precontrole.csv
build/03b_precontrole_eleves.csv
```

### Problème de répartition

```txt
logs/04_rapport_repartition.md
build/04_eleves_non_places.csv
build/04_controle_repartition.csv
```

### Problème d’ajustement manuel

```txt
logs/04b_rapport_ajustements_manuels.md
build/04b_controle_ajustements_manuels.csv
build/04b_diff_ajustements_manuels.csv
```

### Problème final

```txt
logs/05_rapport_controle.md
build/05_erreurs_alertes.csv
sorties/manifest.md
sorties/repartition_complete.csv
```

## 15. État attendu d’un projet principal propre hors campagne

Hors campagne réelle, le projet principal peut avoir :

```txt
data/collecte/*.csv
→ en-têtes uniquement

data/directives/classes_cibles.csv
data/directives/options_par_classe.csv
data/directives/entrants_sortants.csv
data/directives/contraintes_eleves.csv
data/directives/eleves_a_separer.csv
data/directives/eleves_a_regrouper.csv
data/directives/ulis_notifies.csv
data/imports/choix_options_source.csv
data/imports/manifest_imports.csv
data/imports/ajustements_manuels.csv
→ en-têtes uniquement

data/directives/mapping_options.csv
data/directives/matieres_base.csv
→ données permanentes conservées
```

Les dossiers ProNote du projet principal peuvent rester vides :

```txt
data/pronote/classes/
data/pronote/resultats/
```

Les projets de validation peuvent conserver leurs exports ProNote.

## 16. Commandes de contrôle rapide

```bash
python scripts/outils/projets.py compile
python scripts/outils/collecte.py verifier
python scripts/outils/collecte.py convertir --dry-run
```

Recherche de données de test :

```bash
grep -R "Test dry-run\|DUPONT\|MARTIN\|DURAND\|PETIT" \
  data/directives data/imports data/collecte modeles_a_transmettre \
  || echo "OK - aucune donnée de test détectée."
```

Mise à jour de l’arborescence :

```bash
find . \
  -path "./.venv" -prune -o \
  -path "./.git" -prune -o \
  -path "*/__pycache__" -prune -o \
  -name "._*" -prune -o \
  -name ".DS_Store" -prune -o \
  -print | sort > arborescence.txt
```



## Dictionnaire opérationnel des fichiers techniques

Pour le détail fichier par fichier des colonnes, sources, règles de modification et valeurs attendues, consulter :

```txt
docs/12_dictionnaire_fichiers_techniques.md
```

Ce complément précise notamment :

```txt
quels fichiers sont générés par la collecte ;
quels fichiers sont générés par le pipeline ;
quels fichiers sont des référentiels partagés ;
quels fichiers peuvent être modifiés manuellement ;
quels fichiers ne doivent pas être ouverts en usage normal.
```

Cas à consulter en priorité :

```txt
data/imports/ajustements_manuels.csv
```

La colonne :

```txt
Classe automatique attendue
```

y est expliquée comme une sécurité permettant d’éviter d’appliquer un ajustement manuel devenu obsolète.
