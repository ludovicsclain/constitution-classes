# Lexique

## Objectif

Ce lexique définit les principaux termes utilisés dans le projet de constitution des classes.

Il vise trois publics :

- direction ;
- vie scolaire ;
- équipe éducative ;
- technicien ou personne chargée de faire fonctionner l’outil.

Il sert à éviter les ambiguïtés entre vocabulaire métier et vocabulaire technique.

## Termes généraux

### Campagne

Période de travail pendant laquelle on prépare la répartition d’un niveau.

Exemple :

- campagne 5e 2026 ;
- campagne 4e 2026.

Dans l’outil, une campagne correspond généralement à un dossier projet.

### Projet central

Dossier contenant le code de référence, la documentation, les modèles et les référentiels partagés.

Exemple :

```txt
constitution-classes/
```

Le projet central sert à synchroniser les projets de travail.

### Projet de travail

Dossier contenant les données d’une campagne précise.

Exemples :

```txt
constitution-classes-5e-2026/
constitution-classes-4e-2026/
constitution-classes-DEMO/
```

Un projet de travail contient ses propres exports ProNote, ses fichiers de collecte, ses directives et ses sorties.

### Projet DEMO

Projet synthétique, anonyme et régénérable.

Il sert à présenter l’outil, tester une installation ou former un utilisateur sans utiliser de données réelles.

Il ne remplace pas les jeux de non-régression.

### Jeux de non-régression

Projets utilisés pour vérifier qu’une modification du code ne change pas ou ne casse pas le fonctionnement validé.

Dans l’état actuel :

```txt
4e
5e_VALIDE
```

Ces jeux servent de référence technique.

## Données et fichiers

### Export ProNote

Fichier CSV extrait de ProNote.

Deux types principaux sont utilisés :

* export de liste d’élèves ;
* export de résultats.

Les exports ProNote sont placés dans :

```txt
data/pronote/classes/
data/pronote/resultats/
```

### Manifest des imports

Fichier qui déclare les exports ProNote à utiliser.

Fichier de collecte :

```txt
data/collecte/direction_manifest_imports.csv
```

Fichier technique converti :

```txt
data/imports/manifest_imports.csv
```

Il permet d’éviter de dépendre uniquement du nom des fichiers.

### Modèle à transmettre

Fichier CSV vierge destiné à être transmis aux services.

Les modèles sont stockés dans :

```txt
modeles_a_transmettre/
```

Ils sont copiés dans chaque projet de travail lors de la synchronisation.

### Fichier de collecte

Fichier CSV rempli par un service ou par la personne qui centralise les informations.

Les fichiers de collecte sont placés dans :

```txt
data/collecte/
```

Ils sont contrôlés puis convertis vers des fichiers techniques.

### Fichier technique

Fichier utilisé directement par le pipeline.

Exemples :

```txt
data/directives/classes_cibles.csv
data/directives/options_par_classe.csv
data/imports/choix_options_source.csv
```

Un fichier technique peut être produit à partir d’un fichier de collecte.

### Directive

Information structurée qui contraint ou oriente la répartition.

Exemples :

* classes cibles ;
* options ouvertes ;
* élèves à séparer ;
* élèves à regrouper ;
* classe imposée ;
* classe interdite ;
* ULIS notifiés.

Les directives sont généralement stockées dans :

```txt
data/directives/
```

### Référentiel partagé

Fichier commun à tous les projets de travail.

Dans l’état actuel :

```txt
data/directives/mapping_options.csv
data/directives/matieres_base.csv
```

Ces fichiers sont synchronisés depuis le projet central vers les projets de travail.

## Classes et élèves

### Classe source

Classe d’origine de l’élève.

Exemple :

```txt
6A
6B
6 CASSIOPEE
```

La classe source vient généralement des exports ProNote.

### Classe cible

Classe à constituer.

Exemple :

```txt
5 CASSIOPEE
5 JUPITER
4 DUMAS
DEMO A
```

Les classes cibles sont déclarées dans :

```txt
direction_structure_classes.csv
```

puis converties vers :

```txt
data/directives/classes_cibles.csv
```

### Vivier

Liste des élèves à répartir.

Le vivier est produit après import des élèves, prise en compte des sortants et ajout éventuel des entrants.

### Élève entrant

Élève à ajouter au vivier alors qu’il n’est pas présent dans les exports ProNote initiaux.

Il est déclaré dans :

```txt
vie_scolaire_mouvements_eleves.csv
```

avec le statut :

```txt
entrant
```

### Élève sortant

Élève présent dans les exports ProNote mais à exclure de la répartition.

Il est déclaré dans :

```txt
vie_scolaire_mouvements_eleves.csv
```

avec le statut :

```txt
sortant
```

### Élève maintenu

Élève déjà présent dans les exports, mais pour lequel une contrainte ou une information doit être ajoutée.

Il peut être déclaré avec le statut :

```txt
maintenu
```

### Élève placé

Élève affecté à une classe cible par le pipeline.

### Élève non placé

Élève que le pipeline n’a pas réussi à affecter à une classe cible.

Un élève non placé est une situation à traiter avant diffusion des résultats.

### Élève exclu

Élève retiré du vivier, le plus souvent parce qu’il est déclaré sortant.

## Contraintes de répartition

### Contrainte

Règle qui influence ou impose la classe d’un élève.

Exemples :

* suivre une option ;
* ne pas être dans une classe ;
* être avec un autre élève ;
* ne pas être avec un autre élève ;
* respecter une préconisation ULIS.

### Contrainte dure

Contrainte qui doit être respectée.

Dans les fichiers de collecte, la valeur recommandée est :

```txt
dure
```

Exemple :

Une option ouverte uniquement dans certaines classes crée une contrainte dure de compatibilité.

### Classe imposée

Classe cible dans laquelle l’élève doit être placé.

Exemple :

```txt
Classe imposée = 5A
```

Cette information doit être placée dans une colonne structurée, pas seulement dans un commentaire.

### Classe interdite

Classe cible dans laquelle l’élève ne doit pas être placé.

Exemple :

```txt
Classe interdite = 5B
```

### Classe demandée

Classe souhaitée, notamment pour un entrant.

Elle ne doit pas être confondue avec une classe imposée.

### Séparer

Indique que deux élèves ne doivent pas être dans la même classe.

Fichier concerné :

```txt
vie_scolaire_separer_regrouper.csv
```

Valeur attendue :

```txt
séparer
```

ou, selon le traitement :

```txt
separer
```

### Regrouper

Indique que deux élèves doivent être dans la même classe.

Fichier concerné :

```txt
vie_scolaire_separer_regrouper.csv
```

Valeur attendue :

```txt
regrouper
```

### Ajustement manuel

Modification effectuée après une première répartition automatique.

Les ajustements manuels sont tracés dans :

```txt
data/imports/ajustements_manuels.csv
```

et contrôlés par le script de traçabilité.

## Options

### Option

Enseignement, section ou parcours qui peut contraindre la répartition.

Exemples :

```txt
FOOTBALL
LCA LATIN
LLC ANGLAIS
LV1 ESPAGNOL
LV2 ALLEMAND
```

### Option canonique

Nom normalisé d’une option, utilisé par le pipeline.

Exemple :

```txt
LCA LATIN
```

plutôt que :

```txt
latin
LAT
LCA
```

### Mapping d’options

Table de correspondance permettant de reconnaître des variantes de libellés d’options.

Fichier :

```txt
data/directives/mapping_options.csv
```

Exemple de principe :

```txt
latin → LCA LATIN
LAT → LCA LATIN
```

### Option ouverte

Option proposée pour une campagne donnée.

Elle est déclarée dans :

```txt
direction_options_ouvertes.csv
```

Une option peut être ouverte dans une ou plusieurs classes compatibles.

### Classe compatible

Classe cible dans laquelle une option peut être suivie.

Exemple :

```txt
FOOTBALL compatible avec 5 CASSIOPEE
FOOTBALL compatible avec 5 MARS
```

### Barrette

Code d’organisation permettant de regrouper des options liées ou concurrentes.

Exemples :

```txt
FOOT
LCA
LLC
LV1_ESP
```

La barrette est un code court. Elle sert surtout au contrôle et à la lisibilité technique.

### Profil d’options

Combinaison d’options portée par un élève.

Exemple :

```txt
LCA LATIN + LLC ANGLAIS
```

Un profil d’options peut être simple ou très contraint selon le nombre de classes compatibles.

### Combinaison impossible

Profil d’options qui ne peut être placé dans aucune classe cible.

Exemple :

Un élève demande deux options qui ne sont jamais ouvertes dans une même classe.

## Suivis et notifications

### ULIS

Unité localisée pour l’inclusion scolaire.

Dans l’outil, une mention ULIS sert à signaler une vigilance de répartition ou une préconisation.

Fichier concerné :

```txt
suivis_ulis_notifies.csv
```

### PAI

Projet d’accueil individualisé.

Dans l’outil, cette information sert à signaler une vigilance.

Elle ne doit pas contenir de détail médical inutile à la répartition.

### PAP

Plan d’accompagnement personnalisé.

Cette information peut être utilisée comme vigilance pédagogique.

### PPRE

Programme personnalisé de réussite éducative.

Cette information peut être utilisée comme vigilance pédagogique.

### AESH

Accompagnant d’élève en situation de handicap.

La mention AESH peut signaler une contrainte ou une vigilance d’organisation.

### Préconisation

Indication pédagogique ou organisationnelle.

Exemple :

```txt
Maintenir un repère stable.
Éviter une classe trop chargée.
Regrouper avec un élève repère.
```

Une préconisation doit être formulée clairement et, si elle implique une contrainte, placée aussi dans la colonne structurée correspondante.

## Contrôles et sorties

### Précontrôle

Contrôle effectué avant la répartition.

Il vérifie notamment :

* capacité totale ;
* classes inconnues ;
* options incompatibles ;
* profils d’options impossibles ;
* contraintes individuelles problématiques.

Script concerné :

```txt
scripts/03b_precontrole.py
```

### Répartition

Étape qui affecte les élèves aux classes cibles.

Script concerné :

```txt
scripts/04_repartition.py
```

### Contrôle final

Étape qui vérifie la répartition produite.

Script concerné :

```txt
scripts/05_controles.py
```

### Export final

Étape qui produit les fichiers de sortie exploitables.

Script concerné :

```txt
scripts/06_export.py
```

Sorties principales :

```txt
sorties/repartition_complete.csv
sorties/classes/
sorties/manifest.md
```

### Alerte

Signalement à examiner.

Une alerte n’empêche pas nécessairement l’export final.

Exemple :

* profil d’options très contraint ;
* déséquilibre mineur ;
* situation à relire.

### Erreur

Problème bloquant ou à corriger.

Une erreur finale signifie que la répartition ne doit pas être utilisée telle quelle.

### Non-régression

Vérification qu’une modification du code ne casse pas un fonctionnement déjà validé.

Projets de référence :

```txt
4e
5e_VALIDE
```

## Synchronisation

### Synchroniser

Copier depuis le projet central vers les projets de travail :

* le code ;
* `run.sh` ;
* les référentiels partagés ;
* les modèles vierges à transmettre.

Commande :

```bash
python scripts/outils/projets.py sync
```

### Ce que la synchronisation ne doit pas copier

La synchronisation ne doit pas écraser les données propres à une campagne :

* exports ProNote ;
* fichiers de collecte remplis ;
* directives propres au niveau ;
* résultats ;
* logs ;
* sorties.

### Socle technique

Ensemble des scripts et fichiers communs permettant d’exécuter le pipeline.

Le socle technique est maintenu dans le projet central.

## Termes à ne pas confondre

### Classe source / classe cible

| Terme         | Sens                                |
| ------------- | ----------------------------------- |
| classe source | classe actuelle ou classe d’origine |
| classe cible  | classe à constituer                 |

### Classe demandée / classe imposée

| Terme           | Sens                  |
| --------------- | --------------------- |
| classe demandée | souhait ou indication |
| classe imposée  | contrainte forte      |

### Commentaire / contrainte

| Terme       | Sens                                            |
| ----------- | ----------------------------------------------- |
| commentaire | texte libre pour comprendre                     |
| contrainte  | information structurée utilisée par le pipeline |

### Option ouverte / choix d’option

| Terme          | Sens                                          |
| -------------- | --------------------------------------------- |
| option ouverte | option proposée dans une ou plusieurs classes |
| choix d’option | option demandée ou suivie par un élève        |

### Modèle / collecte / fichier technique

| Terme             | Sens                            |
| ----------------- | ------------------------------- |
| modèle            | fichier vierge à transmettre    |
| collecte          | fichier rempli par les services |
| fichier technique | fichier utilisé par le pipeline |

## Règle pratique

Quand une information doit influencer la répartition, elle doit être dans une colonne structurée.

Quand une information sert seulement à comprendre ou justifier, elle peut être dans un commentaire.

Exemple :

Incorrect :

```txt
Commentaire = Ne pas mettre en 5B
```

Correct :

```txt
Classe interdite = 5B
Commentaire = Situation validée par l’équipe
```

