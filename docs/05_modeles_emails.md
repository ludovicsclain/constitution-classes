# Modèles d’emails pour la collecte

## Objectif

Ce document propose des messages prêts à adapter pour demander les données nécessaires à la constitution des classes.

Les fichiers modèles à joindre sont dans :

```txt
modeles_a_transmettre/
```

Les fichiers complétés doivent ensuite être déposés dans :

```txt
data/collecte/
```

Pour le détail des fichiers attendus, voir :

```txt
docs/03_donnees_a_collecter.md
docs/04_fichiers_de_collecte.md
```

## Règles générales à rappeler aux destinataires

Les fichiers transmis sont des CSV.

Les en-têtes ne doivent pas être modifiés.

Le séparateur utilisé est le point-virgule `;`.

Les lignes inutiles peuvent être laissées vides.

Si une colonne `Actif` existe :

```txt
oui = ligne à prendre en compte
non = ligne à ignorer
```

Il vaut mieux désactiver une ligne avec `Actif = non` que la supprimer si elle doit rester traçable.

## 1. Email global de lancement de collecte

Objet proposé :

```txt
Constitution des classes — collecte des informations
```

Message :

```txt
Bonjour,

Dans le cadre de la préparation de la constitution des classes, je centralise les informations nécessaires à la répartition.

Je vous transmets les modèles de fichiers à compléter lorsque vous disposez des informations correspondantes.

Merci de ne pas modifier les en-têtes des fichiers CSV.

Les fichiers peuvent rester partiellement vides si l’information n’est pas disponible ou non concernée.

Les colonnes « Actif » permettent de désactiver une ligne sans la supprimer :
- oui : la ligne sera prise en compte ;
- non : la ligne sera ignorée.

Merci de me retourner les fichiers complétés dès que possible.

Cordialement,
```

Fichiers éventuellement joints :

```txt
direction_structure_classes.csv
direction_options_ouvertes.csv
direction_choix_options_eleves.csv
vie_scolaire_mouvements_eleves.csv
vie_scolaire_separer_regrouper.csv
suivis_ulis_notifies.csv
```

## 2. Demande à la direction — structure des classes

Objet proposé :

```txt
Constitution des classes — structure cible des classes
```

Message :

```txt
Bonjour,

Pour préparer la constitution des classes, j’ai besoin de la structure cible du niveau concerné.

Pouvez-vous compléter le fichier joint :

direction_structure_classes.csv

Informations attendues :
- niveau ;
- nom de chaque classe cible ;
- effectif cible ;
- effectif maximum accepté ;
- commentaire éventuel.

Exemple :
4e ; 4 DUMAS ; 24 ; 25

Merci de conserver les en-têtes du fichier et le séparateur point-virgule.

Cordialement,
```

Fichier à joindre :

```txt
modeles_a_transmettre/direction_structure_classes.csv
```

## 3. Demande à la direction — options ouvertes

Objet proposé :

```txt
Constitution des classes — options ouvertes et classes compatibles
```

Message :

```txt
Bonjour,

Pour intégrer correctement les contraintes d’options dans la constitution des classes, j’ai besoin de la liste des options ouvertes et des classes compatibles.

Pouvez-vous compléter le fichier joint :

direction_options_ouvertes.csv

Principe de saisie :
- une ligne = une option compatible avec une classe ;
- si une option est compatible avec plusieurs classes, il faut saisir plusieurs lignes ;
- les lignes inactives peuvent être indiquées avec Actif = non.

Informations attendues :
- niveau ;
- option ;
- classe compatible ;
- barrette éventuelle ;
- contrainte ;
- actif oui/non ;
- commentaire éventuel.

Exemple :
4e ; LCA LATIN ; 4 DUMAS ; LCA ; dure ; oui

Merci de conserver les en-têtes du fichier et le séparateur point-virgule.

Cordialement,
```

Fichier à joindre :

```txt
modeles_a_transmettre/direction_options_ouvertes.csv
```

## 4. Demande au secrétariat ou à ProNote — exports listes de classes

Objet proposé :

```txt
Constitution des classes — exports ProNote listes élèves
```

Message :

```txt
Bonjour,

Pour préparer la constitution des classes, j’ai besoin des exports ProNote des listes d’élèves du niveau concerné.

Merci de fournir un fichier CSV par classe source.

Les fichiers attendus doivent permettre d’identifier :
- le nom de l’élève ;
- le prénom de l’élève ;
- la classe actuelle ;
- les options ou groupes éventuellement présents dans ProNote.

Merci de privilégier le format CSV plutôt qu’Excel lorsque c’est possible.

Cordialement,
```

Dossier de dépôt côté projet :

```txt
data/pronote/classes/
```

## 5. Demande au secrétariat ou à ProNote — exports résultats

Objet proposé :

```txt
Constitution des classes — exports ProNote résultats
```

Message :

```txt
Bonjour,

Pour équilibrer les classes à partir des profils scolaires, j’ai besoin des exports ProNote de résultats du niveau concerné.

Merci de fournir les fichiers CSV disponibles par classe et par période.

Les fichiers doivent permettre d’identifier :
- le nom de l’élève ;
- le prénom de l’élève ;
- la classe source ;
- la période ;
- les résultats ou moyennes par matière.

Merci de privilégier le format CSV plutôt qu’Excel lorsque c’est possible.

Cordialement,
```

Dossier de dépôt côté projet :

```txt
data/pronote/resultats/
```

## 6. Demande de manifest des exports ProNote

Objet proposé :

```txt
Constitution des classes — identification des exports ProNote
```

Message :

```txt
Bonjour,

Pour éviter toute ambiguïté sur les exports ProNote, pouvez-vous compléter le fichier joint :

direction_manifest_imports.csv

Il permet d’indiquer explicitement :
- le type d’export : classe ou resultats ;
- le nom exact du fichier CSV ;
- la classe source ;
- la période pour les résultats ;
- si le fichier est actif ou non.

Exemple :
classe ; export_liste_001.csv ; 5 CASSIOPEE ; ; oui
resultats ; export_resultats_001.csv ; 5 CASSIOPEE ; S1 ; oui

Ce fichier est surtout utile si les noms des exports ne permettent pas d’identifier clairement la classe ou la période.

Cordialement,
```

Fichier à joindre :

```txt
modeles_a_transmettre/direction_manifest_imports.csv
```

## 7. Demande de choix d’options nominatifs

Objet proposé :

```txt
Constitution des classes — choix d’options nominatifs
```

Message :

```txt
Bonjour,

Si vous disposez d’un document nominatif des choix d’options des élèves, pouvez-vous compléter le fichier joint :

direction_choix_options_eleves.csv

Informations attendues :
- nom ;
- prénom ;
- classe actuelle ;
- option 1 ;
- option 2 ;
- option 3 ;
- option 4 ;
- commentaire éventuel.

Important :
ce fichier doit être complété uniquement si les choix sont disponibles élève par élève.

S’il s’agit seulement d’un tableau global des options ouvertes ou des classes compatibles, il ne faut pas utiliser ce fichier. Dans ce cas, il faut plutôt compléter le fichier des options ouvertes.

Merci de conserver les en-têtes du fichier et le séparateur point-virgule.

Cordialement,
```

Fichier à joindre :

```txt
modeles_a_transmettre/direction_choix_options_eleves.csv
```

## 8. Demande à la vie scolaire — mouvements d’élèves

Objet proposé :

```txt
Constitution des classes — entrants, sortants et contraintes de classe
```

Message :

```txt
Bonjour,

Pour préparer la constitution des classes, pouvez-vous compléter le fichier joint :

vie_scolaire_mouvements_eleves.csv

Informations attendues :
- élèves sortants ;
- élèves entrants ;
- élèves maintenus avec contrainte particulière ;
- classe demandée si elle existe ;
- classe imposée si la décision est ferme ;
- classe interdite si une classe doit être évitée impérativement ;
- motif ;
- actif oui/non.

Valeurs attendues pour le statut :
- sortant ;
- entrant ;
- maintenu.

Différence importante :
- Classe demandée : préférence ou demande à examiner ;
- Classe imposée : contrainte forte ;
- Classe interdite : classe à éviter impérativement.

Merci de conserver les en-têtes du fichier et le séparateur point-virgule.

Cordialement,
```

Fichier à joindre :

```txt
modeles_a_transmettre/vie_scolaire_mouvements_eleves.csv
```

## 9. Demande à la vie scolaire ou aux équipes — élèves à séparer ou regrouper

Objet proposé :

```txt
Constitution des classes — élèves à séparer ou à regrouper
```

Message :

```txt
Bonjour,

Pour intégrer les contraintes relationnelles dans la constitution des classes, pouvez-vous compléter le fichier joint :

vie_scolaire_separer_regrouper.csv

Ce fichier permet d’indiquer :
- les élèves à séparer ;
- les élèves à regrouper ;
- le motif de la demande ;
- si la ligne est active ou non.

Valeurs attendues dans la colonne Type :
- séparer ;
- regrouper.

Merci de ne saisir que les contraintes réellement utiles à l’arbitrage de répartition.

Il est préférable de renseigner un motif court.

Si une ligne ne doit finalement pas être prise en compte, vous pouvez indiquer Actif = non.

Merci de conserver les en-têtes du fichier et le séparateur point-virgule.

Cordialement,
```

Fichier à joindre :

```txt
modeles_a_transmettre/vie_scolaire_separer_regrouper.csv
```

## 10. Demande au référent ULIS / suivis particuliers

Objet proposé :

```txt
Constitution des classes — ULIS, notifications et suivis particuliers
```

Message :

```txt
Bonjour,

Pour tenir compte des élèves ULIS, notifiés ou faisant l’objet d’un suivi particulier, pouvez-vous compléter le fichier joint :

suivis_ulis_notifies.csv

Informations attendues :
- nom ;
- prénom ;
- classe actuelle ;
- type de suivi ;
- classe préconisée si elle existe ;
- préconisation ou vigilance ;
- actif oui/non ;
- commentaire éventuel.

Valeurs usuelles pour le type de suivi :
- ULIS ;
- notification ;
- PAP ;
- PAI ;
- PPRE ;
- autre.

La colonne « Classe préconisée » doit être renseignée seulement si une classe est réellement conseillée.

Merci de conserver les en-têtes du fichier et le séparateur point-virgule.

Cordialement,
```

Fichier à joindre :

```txt
modeles_a_transmettre/suivis_ulis_notifies.csv
```

## 11. Relance courte

Objet proposé :

```txt
Relance — fichiers de constitution des classes
```

Message :

```txt
Bonjour,

Je me permets de revenir vers vous concernant les fichiers de collecte pour la constitution des classes.

Afin de pouvoir lancer les contrôles et préparer une première répartition, pouvez-vous me transmettre les fichiers complétés dès que possible ?

Si certaines informations ne sont pas disponibles, les lignes ou fichiers concernés peuvent rester vides.

Merci par avance.

Cordialement,
```

## 12. Demande de correction après contrôle

Objet proposé :

```txt
Constitution des classes — correction d’un fichier de collecte
```

Message :

```txt
Bonjour,

Après contrôle du fichier transmis, certaines lignes doivent être corrigées avant intégration.

Points à reprendre :
- [à compléter]
- [à compléter]
- [à compléter]

Merci de conserver les en-têtes du fichier et de ne modifier que les lignes concernées.

Vous pouvez laisser Actif = non pour une ligne qui ne doit plus être prise en compte.

Cordialement,
```

## 13. Message après première répartition

Objet proposé :

```txt
Constitution des classes — première répartition disponible
```

Message :

```txt
Bonjour,

Une première répartition a été générée.

Elle est disponible pour relecture et arbitrage.

Les points à vérifier prioritairement sont :
- erreurs éventuelles ;
- alertes importantes ;
- effectifs par classe ;
- contraintes d’options ;
- élèves à séparer ou à regrouper ;
- élèves suivis ou notifiés ;
- situations nécessitant un arbitrage manuel.

Les demandes de modification doivent être motivées afin de pouvoir être tracées.

Cordialement,
```

## 14. Demande d’ajustement manuel

Objet proposé :

```txt
Constitution des classes — ajustement manuel à tracer
```

Message :

```txt
Bonjour,

Pour intégrer un ajustement manuel dans la répartition, merci d’indiquer les éléments suivants :

- élève concerné ;
- classe automatique actuelle ;
- classe demandée ;
- motif ;
- auteur de la demande ;
- commentaire éventuel.

Ces informations permettent de tracer l’ajustement et d’éviter qu’un changement ultérieur du calcul rende la modification ambiguë.

Cordialement,
```

Le fichier technique concerné est :

```txt
data/imports/ajustements_manuels.csv
```

Il est utilisé après une première répartition, pas au début de la collecte.

## 15. Message de clôture

Objet proposé :

```txt
Constitution des classes — exports finalisés
```

Message :

```txt
Bonjour,

La répartition finale a été générée.

Les exports par classe sont disponibles.

Les contrôles finaux indiquent :
- erreurs : 0 ;
- alertes : [à compléter].

Les alertes restantes ont été lues et considérées comme acceptables au regard des contraintes connues.

Cordialement,
```

## 16. Pièces jointes à prévoir selon le destinataire

Pour la direction :

```txt
direction_structure_classes.csv
direction_options_ouvertes.csv
direction_manifest_imports.csv
direction_choix_options_eleves.csv
```

Pour le secrétariat ou la personne chargée des exports ProNote :

```txt
direction_manifest_imports.csv
```

Les exports ProNote eux-mêmes ne passent pas par les fichiers modèles. Ils doivent être déposés dans :

```txt
data/pronote/classes/
data/pronote/resultats/
```

Pour la vie scolaire :

```txt
vie_scolaire_mouvements_eleves.csv
vie_scolaire_separer_regrouper.csv
```

Pour le référent ULIS ou les suivis particuliers :

```txt
suivis_ulis_notifies.csv
```

## 17. Formulation courte à ajouter dans tous les emails

```txt
Merci de ne pas modifier les en-têtes des fichiers CSV.

Le séparateur attendu est le point-virgule.

Si une ligne ne doit pas être prise en compte, indiquez Actif = non plutôt que de modifier la structure du fichier.
```

