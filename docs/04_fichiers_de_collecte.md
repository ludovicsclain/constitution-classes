# Fichiers de collecte user friendly

## Objectif

Ce document décrit les fichiers CSV simples destinés aux services du collège.

Ces fichiers ne sont pas utilisés directement par le pipeline principal. Ils sont d’abord déposés dans `data/collecte/`, puis contrôlés et convertis par :

```bash
python scripts/outils/collecte.py verifier
python scripts/outils/collecte.py convertir
```

Le convertisseur produit ensuite les fichiers techniques attendus dans :

```txt
data/imports/
data/directives/
```



Pour le détail exhaustif des colonnes, valeurs autorisées, exemples et erreurs fréquentes, voir :

```txt
docs/10_dictionnaire_colonnes_collecte.md
```

Pour le vocabulaire métier et technique, voir :

```txt
docs/11_lexique.md
```

## Principe général

```txt
modeles_a_transmettre/
→ fichiers vierges à envoyer aux services

data/collecte/
→ fichiers complétés récupérés auprès des services

scripts/outils/collecte.py
→ vérification et conversion

data/imports/ et data/directives/
→ fichiers techniques utilisés par le pipeline
```

## Règles générales

Tous les fichiers doivent être des CSV au séparateur `;`.

Les en-têtes ne doivent pas être modifiés.

Une ligne vide est ignorée.

La colonne `Actif`, lorsqu’elle existe, permet d’activer ou désactiver une ligne.

Valeurs considérées comme actives :

```txt
oui
o
yes
true
1
actif
```

Si la colonne `Actif` est vide, la ligne est considérée comme active.

Une ligne avec `Actif` à `non` est ignorée par la conversion.

## Commandes utiles

Créer ou recréer les modèles :

```bash
python scripts/outils/collecte.py init-modeles
```

Vérifier les fichiers de collecte sans rien convertir :

```bash
python scripts/outils/collecte.py verifier
```

Convertir la collecte vers les fichiers techniques :

```bash
python scripts/outils/collecte.py convertir
```

Simuler la conversion sans écrire les fichiers techniques :

```bash
python scripts/outils/collecte.py convertir --dry-run
```

La conversion bloque s’il reste au moins une erreur dans la collecte.

Les rapports générés sont :

```txt
build/collecte_controle.csv
build/collecte_conversion_resume.csv
logs/collecte_rapport.md
```

## Fichiers de collecte

### `direction_manifest_imports.csv`

Service concerné : direction, secrétariat ou technicien ProNote.

Objectif : déclarer explicitement les exports ProNote utilisés, sans dépendre du nom exact des fichiers.

Colonnes :

```csv
Type export;Nom fichier;Classe source;Période;Actif;Commentaire
```

Valeurs attendues :

```txt
Type export : classe ou resultats
Nom fichier : nom exact du fichier CSV déposé
Classe source : classe ProNote d’origine
Période : vide pour une liste de classe, renseignée pour les résultats
Actif : oui ou non
```

Exemple :

```csv
Type export;Nom fichier;Classe source;Période;Actif;Commentaire
classe;liste_5_cassiopee.csv;5 CASSIOPEE;;oui;
resultats;resultats_5_cassiopee_s1.csv;5 CASSIOPEE;S1;oui;
```

Fichier technique généré :

```txt
data/imports/manifest_imports.csv
```

Colonnes techniques :

```csv
Type;Fichier;Classe source;Période;Actif;Commentaire
```

Si le fichier de collecte est vide, le fichier technique existant n’est pas modifié.

### `direction_structure_classes.csv`

Service concerné : direction ou principal-adjoint.

Objectif : déclarer les classes à constituer, avec leurs effectifs cibles et maximums.

Colonnes :

```csv
Niveau;Classe cible;Effectif cible;Effectif max;Commentaire
```

Exemple :

```csv
Niveau;Classe cible;Effectif cible;Effectif max;Commentaire
4e;4 HUGO;24;25;
4e;4 VERNE;24;25;
```

Fichier technique généré :

```txt
data/directives/classes_cibles.csv
```

Contrôles effectués :

```txt
classe cible manquante ;
doublon de classe cible ;
effectif cible non entier ;
effectif max non entier ;
effectif cible supérieur à l’effectif max.
```

Si le fichier de collecte est vide, le fichier technique existant n’est pas modifié.

### `direction_options_ouvertes.csv`

Service concerné : direction ou principal-adjoint.

Objectif : déclarer les options ouvertes et les classes compatibles, avec une ligne par option et par classe.

Colonnes :

```csv
Niveau;Option;Classe compatible;Barrette;Contrainte;Actif;Commentaire
```

Exemple :

```csv
Niveau;Option;Classe compatible;Barrette;Contrainte;Actif;Commentaire
4e;LCA LATIN;4 DUMAS;LCA;dure;oui;
4e;LCA LATIN;4 MOLIERE;LCA;dure;oui;
4e;LCA LATIN;4 ROSTAND;LCA;dure;oui;
4e;FOOTBALL;4 HUGO;FOOT;dure;oui;
```

Fichier technique généré :

```txt
data/directives/options_par_classe.csv
```

Sortie technique produite :

```csv
Option;Classes compatibles;Barrette;Contrainte;Commentaire
FOOTBALL;4 HUGO;FOOT;dure;
LCA LATIN;4 DUMAS|4 MOLIERE|4 ROSTAND;LCA;dure;
```

Règles de conversion :

```txt
les lignes inactives sont ignorées ;
les lignes d’une même option sont regroupées ;
les classes compatibles sont jointes avec le séparateur | ;
les doublons option/classe sont ignorés ou signalés.
```

Si le fichier de collecte est vide, le fichier technique existant n’est pas modifié.

### `direction_choix_options_eleves.csv`

Service concerné : direction, secrétariat ou personne chargée des choix d’options.

Objectif : recueillir les choix d’options nominatifs des élèves.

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

Fichier technique généré :

```txt
data/imports/choix_options_source.csv
```

Ce fichier est ensuite exploité par :

```bash
python scripts/00_convertir_choix_options.py
```

qui produit :

```txt
data/directives/choix_options_cible.csv
```

Ce choix permet de conserver le contrôle existant des options inconnues via :

```txt
data/directives/mapping_options.csv
```

Si le fichier de collecte est vide, le fichier technique existant n’est pas modifié.

### `vie_scolaire_mouvements_eleves.csv`

Service concerné : vie scolaire, CPE, direction.

Objectif : formaliser les élèves entrants, sortants, maintenus, ainsi que les classes demandées, imposées ou interdites.

Colonnes :

```csv
Nom;Prénom;Classe actuelle;Statut;Classe demandée;Classe imposée;Classe interdite;Motif;Actif;Commentaire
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

Fichiers techniques générés :

```txt
data/directives/entrants_sortants.csv
data/directives/contraintes_eleves.csv
```

Règles de conversion :

```txt
une ligne active est transmise à entrants_sortants.csv si elle contient un mouvement ou une classe demandée/imposée ;
une ligne alimente contraintes_eleves.csv si elle contient une classe imposée ou une classe interdite ;
les lignes inactives sont ignorées.
```

Si le fichier de collecte est vide, les fichiers techniques existants ne sont pas modifiés.

### `vie_scolaire_separer_regrouper.csv`

Service concerné : vie scolaire, CPE, direction, équipes pédagogiques.

Objectif : formaliser les élèves à séparer ou à regrouper.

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

Fichiers techniques générés :

```txt
data/directives/eleves_a_separer.csv
data/directives/eleves_a_regrouper.csv
```

Colonnes techniques actuellement utilisées :

```csv
Nom 1;Prénom 1;Nom 2;Prénom 2;Contrainte;Commentaire
```

Règles de conversion :

```txt
Type = séparer → eleves_a_separer.csv ;
Type = regrouper → eleves_a_regrouper.csv ;
Motif → Contrainte ;
Commentaire → Commentaire ;
les lignes inactives sont ignorées.
```

Si le fichier de collecte est vide, les fichiers techniques existants ne sont pas modifiés.

### `suivis_ulis_notifies.csv`

Service concerné : référent ULIS, direction, vie scolaire, équipe de suivi.

Objectif : déclarer les élèves ULIS, notifiés ou suivis, avec une éventuelle classe préconisée et une vigilance à prendre en compte.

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

Fichier technique généré :

```txt
data/directives/ulis_notifies.csv
```

Colonnes techniques actuellement utilisées :

```csv
Nom;Prénom;Classe préconisée;Commentaire
```

Règles de conversion :

```txt
Nom et Prénom sont conservés ;
Classe préconisée est transmise si renseignée ;
Type suivi, Préconisation et Commentaire sont regroupés dans le commentaire technique ;
les lignes inactives sont ignorées.
```

Exemple de sortie technique :

```csv
Nom;Prénom;Classe préconisée;Commentaire
DUPONT;Lina;4 HUGO;ULIS — Éviter l’isolement
MARTIN;Noé;4 VERNE;notification — Vigilance répartition
DURAND;Emma;;PAP — Binôme stable conseillé
```

Si le fichier de collecte est vide, le fichier technique existant n’est pas modifié.

## Comportement en cas de collecte vide

Si tous les fichiers de `data/collecte/` sont vides, la commande :

```bash
python scripts/outils/collecte.py convertir
```

ne modifie aucun fichier technique.

Le résumé attendu est :

```txt
IGNORÉ_SOURCE_VIDE
```

pour chaque conversion.

## Sécurité de conversion

Avant toute écriture réelle, les fichiers techniques existants sont sauvegardés dans :

```txt
build/backup_collecte/
```

Le mode recommandé pour tester une collecte avant écriture est :

```bash
python scripts/outils/collecte.py convertir --dry-run
```

Le mode `--dry-run` vérifie et simule la conversion, mais ne modifie pas les fichiers techniques.

## Erreurs et alertes

La vérification produit des erreurs en cas de problème bloquant, par exemple :

```txt
en-tête modifié ;
ligne sans nom ou prénom ;
statut inconnu ;
type d’export inconnu ;
classe cible inconnue ;
effectif cible non entier ;
effectif cible supérieur à l’effectif max.
```

La conversion est interrompue s’il existe au moins une erreur.

Les alertes signalent des points à vérifier, mais ne bloquent pas nécessairement la conversion.

## Fichiers techniques non concernés

Les fichiers suivants restent des fichiers de référence internes et ne sont pas générés par la collecte user friendly :

```txt
data/directives/mapping_options.csv
data/directives/matieres_base.csv
data/imports/ajustements_manuels.csv
```

Ils peuvent contenir des données permanentes et ne doivent pas être remis à vide automatiquement.
