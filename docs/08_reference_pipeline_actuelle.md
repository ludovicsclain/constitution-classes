# Constitution automatisée des classes

Ce projet permet de produire une première proposition de répartition de classes à partir d’exports ProNote et de fichiers de directives internes.

Le fonctionnement repose sur des fichiers CSV au séparateur `;`.

## Objectif général

Le pipeline automatise les étapes suivantes :

1. convertir éventuellement un fichier de choix d’options du niveau cible ;
2. importer les listes d’élèves ProNote ;
3. importer les résultats ProNote et calculer les moyennes ;
4. préparer le vivier définitif des élèves à répartir ;
5. normaliser les options portées par les élèves ;
6. analyser les combinaisons d’options et les capacités par classe ;
7. précontrôler la faisabilité de la répartition avant de la lancer ;
8. générer une première répartition automatique ;
9. appliquer les ajustements manuels et tracer les modifications ;
10. contrôler les erreurs et alertes ;
11. exporter un CSV global et un CSV par classe.

Le résultat automatique doit être considéré comme un brouillon contrôlé, à ajuster ensuite humainement si nécessaire.

## Commande principale

Depuis le dossier du projet :

```bash
source .venv/bin/activate
./run.sh
```

## Arborescence utile

```txt
data/
  imports/
    choix_options_source.csv
  pronote/
    classes/
    resultats/
  directives/
    classes_cibles.csv
    options_par_classe.csv
    entrants_sortants.csv
    contraintes_eleves.csv
    eleves_a_separer.csv
    eleves_a_regrouper.csv
    ulis_notifies.csv
    choix_options_cible.csv
    mapping_options.csv
    matieres_base.csv

build/
  fichiers intermédiaires générés

logs/
  rapports Markdown générés

sorties/
  fichiers finaux exportés
```

## Étape 0 — Choix d’options du niveau cible

Script :

```bash
python scripts/00_convertir_choix_options.py
```

Entrée :

```txt
data/imports/choix_options_source.csv
```

Sortie :

```txt
data/directives/choix_options_cible.csv
```

Ce fichier est facultatif. S’il est vide, le pipeline utilise les options déjà présentes dans les exports ProNote.

Le mapping des libellés d’options est défini ici :

```txt
data/directives/mapping_options.csv
```

Le script ne devine pas silencieusement les options inconnues. Les anomalies sont listées dans :

```txt
build/00_choix_options_colonnes_non_reconnues.csv
build/00_choix_options_lignes_sans_option.csv
build/00_choix_options_fragments_non_reconnus.csv
```

## Étape 1 — Import des listes ProNote

Script :

```bash
python scripts/01_import_pronote.py
```

Entrée :

```txt
data/pronote/classes/
```

Y déposer les exports ProNote de listes d’élèves par classe, au format CSV.

Sorties principales :

```txt
build/01_classes_compilees.csv
build/01_doublons_eleves.csv
build/01_eleves_avec_sortie.csv
logs/01_rapport_import.md
```

## Étape 2 — Import des résultats et calcul des moyennes

Script :

```bash
python scripts/02_calcul_moyennes.py
```

Entrée :

```txt
data/pronote/resultats/
```

Y déposer les exports ProNote de résultats par période et par classe.

Le fichier suivant définit les matières utilisées dans la moyenne de base :

```txt
data/directives/matieres_base.csv
```

Sorties principales :

```txt
build/02_classes_avec_moyennes.csv
build/02_moyennes_annuelles.csv
build/02_resultats_non_rapproches.csv
build/02_classes_sans_moyenne.csv
logs/02_rapport_moyennes.md
```

## Étape 3 — Préparation du vivier

Script :

```bash
python scripts/03_prepare_vivier.py
```

Entrées principales :

```txt
build/02_classes_avec_moyennes.csv
data/directives/entrants_sortants.csv
data/directives/choix_options_cible.csv
```

Le fichier `entrants_sortants.csv` permet de déclarer :

```txt
sortants
entrants hors ProNote
élèves à classe demandée ou imposée
```

Sorties principales :

```txt
build/03_eleves_a_repartir.csv
build/03_eleves_exclus.csv
build/03_controle_vivier.csv
build/03_entrants_ignores.csv
build/03_choix_options_non_rapproches.csv
build/03_contraintes_eleves_non_rapproches.csv
logs/03_rapport_vivier.md
```

`build/03_contraintes_eleves_non_rapproches.csv` liste les contraintes nominatives déclarées dans `data/directives/contraintes_eleves.csv` qui n’ont pas été rapprochées à un élève du vivier. Ce fichier est utile pour détecter des noms mal saisis ou des élèves absents du vivier.

## Étape 3a — Normalisation des options

Script :

```bash
python scripts/03a_normaliser_options.py
```

Entrée principale :

```txt
build/03_eleves_a_repartir.csv
```

Normalise les libellés d’options portés par les élèves vers les options canoniques définies dans :

```txt
data/directives/mapping_options.csv
```

Sorties principales :

```txt
build/03a_options_normalisation.csv
build/03a_options_non_reconnues.csv
logs/03a_rapport_normalisation_options.md
```

`build/03a_options_non_reconnues.csv` liste les options portées par des élèves qui ne correspondent à aucune option canonique. Une option non reconnue peut indiquer un libellé absent du mapping ou une saisie erronée.

## Étape 3a2 — Combinaisons d’options

Script :

```bash
python scripts/03a2_combinaisons_options.py
```

Entrée principale :

```txt
build/03a_options_normalisation.csv
```

Analyse les combinaisons d’options portées par les élèves et les compare aux capacités des classes déclarées dans :

```txt
data/directives/options_par_classe.csv
```

Sorties principales :

```txt
build/03a2_profils_options.csv
build/03a2_paires_options.csv
build/03a2_options_capacites.csv
logs/03a2_rapport_combinaisons_options.md
```

## Étape 3b — Précontrôle

Script :

```bash
python scripts/03b_precontrole.py
```

Entrées principales :

```txt
build/03a_options_normalisation.csv
build/03a2_profils_options.csv
build/03a2_options_capacites.csv
data/directives/classes_cibles.csv
```

Contrôle la faisabilité de la répartition avant de la lancer. Vérifie notamment que les combinaisons d’options sont compatibles avec les classes ouvertes et que les capacités sont suffisantes.

Sorties principales :

```txt
build/03b_precontrole.csv
build/03b_precontrole_eleves.csv
build/03b_precontrole_profils_options.csv
logs/03b_rapport_precontrole.md
```

Une erreur dans le précontrôle peut indiquer qu’une option est déclarée par des élèves mais qu’aucune classe ne l’ouvre, ou que le nombre d’élèves avec une certaine combinaison d’options dépasse la capacité disponible.

Script :

```bash
python scripts/04_repartition.py
```

Entrées principales :

```txt
build/03_eleves_a_repartir.csv
data/directives/classes_cibles.csv
data/directives/options_par_classe.csv
```

Le script cherche à respecter :

```txt
effectifs cibles
effectifs maximums
options compatibles
classes imposées
classes interdites
équilibre filles / garçons
équilibre des moyennes
répartition des suivis PAP, PAI, PPRE, ULIS
brassage des anciennes classes
```

Sorties principales :

```txt
build/04_repartition_brouillon.csv
build/04_eleves_non_places.csv
build/04_controle_repartition.csv
build/04_controle_options.csv
logs/04_rapport_repartition.md
```

## Étape 4b — Ajustements manuels

Script :

```bash
python scripts/04b_tracer_ajustements.py
```

Entrées principales :

```txt
build/04_repartition_brouillon.csv
data/imports/ajustements_manuels.csv
```

Applique les ajustements manuels déclarés dans `data/imports/ajustements_manuels.csv` et réécrit la répartition. Contrôle que chaque ajustement est valide (l’élève est bien dans la classe automatique attendue avant d’être déplacé).

Si `ajustements_manuels.csv` est vide ou absent, le script recopie simplement la répartition automatique sans modification.

Sorties principales :

```txt
build/04b_repartition_automatique_initiale.csv
build/04b_repartition_apres_ajustements.csv
build/04b_diff_ajustements_manuels.csv
build/04b_controle_ajustements_manuels.csv
logs/04b_rapport_ajustements_manuels.md
```

Le fichier `build/04_repartition_brouillon.csv` est réécrit par `04b` avec la répartition post-ajustements. C’est ce fichier que `05_controles.py` contrôlera.

Script :

```bash
python scripts/05_controles.py
```

Par défaut, le script contrôle :

```txt
build/04_repartition_brouillon.csv
```

Il est aussi possible de contrôler une répartition modifiée manuellement :

```bash
python scripts/05_controles.py chemin/vers/repartition_modifiee.csv
```

Le contrôleur vérifie notamment :

```txt
élèves non placés
élèves hors vivier
doublons
classes inconnues
effectifs
équilibre filles / garçons
compatibilité des options
classes imposées
classes interdites
élèves à séparer
élèves à regrouper
préconisations ULIS ou élèves notifiés
```

Sorties principales :

```txt
build/05_controle_general.csv
build/05_controle_classes.csv
build/05_controle_options.csv
build/05_erreurs_alertes.csv
logs/05_rapport_controle.md
```

Une erreur bloque l’export final. Une alerte ne bloque pas l’export.

## Étape 6 — Export final

Script :

```bash
python scripts/06_export.py
```

L’export est interrompu s’il reste au moins une erreur au contrôle final.

Sorties principales :

```txt
sorties/repartition_complete.csv
sorties/classes/
sorties/controle_general.csv
sorties/controle_classes.csv
sorties/controle_options.csv
sorties/erreurs_alertes.csv
sorties/rapport_controle.md
sorties/manifest.md
```

## Adapter le pipeline à un autre niveau

Pour constituer un autre niveau, modifier prioritairement :

```txt
data/pronote/classes/
data/pronote/resultats/
data/directives/classes_cibles.csv
data/directives/options_par_classe.csv
data/directives/entrants_sortants.csv
data/directives/choix_options_source.csv
data/directives/mapping_options.csv si de nouveaux libellés apparaissent
```

### Passage 6e vers 5e

Le pipeline actuel est validé sur ce cas.

### Passage 5e vers 4e

Le pipeline devrait être réutilisable avec de nouveaux exports ProNote et de nouvelles directives de classes/options.

### Passage 4e vers 3e

Le pipeline devrait être réutilisable, sous réserve d’ajouter les options propres à la 3e, par exemple `3PM`, section sportive, LLC, LCA, etc.

### Passage CM2 vers 6e

Ce cas demandera une adaptation spécifique, car les élèves sources ne proviennent pas nécessairement d’exports ProNote internes et les résultats scolaires peuvent ne pas être disponibles au même format.

## Principe de sécurité

L’outil ne doit jamais masquer une incohérence.

Il doit :

```txt
signaler les élèves non rapprochés
signaler les options inconnues
bloquer l’export en cas d’erreur
autoriser l’export en cas d’alerte seulement
conserver des rapports de contrôle lisibles
```

## Limites actuelles

Le pipeline actuel ne remplace pas l’arbitrage humain.

Il produit une répartition initiale et un contrôle. Les ajustements manuels restent nécessaires pour prendre en compte les informations pédagogiques fines, les situations de vie scolaire, les recommandations d’équipes, ou les contraintes non formalisées.

## Manifeste d'import ProNote

Le fichier `data/imports/manifest_imports.csv` est facultatif mais recommandé.

Il permet de déclarer explicitement les fichiers ProNote à utiliser, leur type, leur classe source et leur période. Cela évite de dépendre du nom exact des fichiers exportés.

Colonnes attendues :

```csv
Type;Fichier;Classe source;Période;Actif;Commentaire
classe;export_liste_arbitraire.csv;5 CASSIOPEE;;oui;
resultats;export_resultats_arbitraire.csv;5 CASSIOPEE;S1;oui;
```

Types acceptés :

* `classe` : export ProNote de liste d'élèves ;
* `resultats` : export ProNote de résultats ou moyennes.

Si le manifeste est vide ou absent, les scripts conservent l'ancien comportement et essaient d'inférer la classe source et la période depuis le nom des fichiers.

Si le manifeste est renseigné, les colonnes `Classe source` et `Période` deviennent la source de vérité pour les imports.
