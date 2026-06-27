# Jeu de démonstration

## Objectif

Le projet `DEMO` est un jeu synthétique, anonyme et régénérable.

Il sert à montrer les principales possibilités du projet sans utiliser de données réelles.

Il ne remplace pas les jeux de non-régression `4e` et `5e_VALIDE`.

## Projet concerné

Le projet est déclaré dans :

```txt
data/projets/projets.csv
```

Entrée attendue :

```csv
Projet;Niveau;Chemin;Actif;Commentaire
DEMO;DEMO;../constitution-classes-DEMO;oui;Jeu de démonstration synthétique anonyme
```

Le dossier associé est :

```txt
../constitution-classes-DEMO
```

## Génération du jeu DEMO

Depuis le projet central :

```bash
cd "/Volumes/LSC Seagate 4T/3_Templates/scripts/finder/_COLLEGE/constitution_classes/constitution-classes"
source /Users/ludovicsclain/Documents/virtualenvs/venv_constitution-classes/bin/activate

python scripts/outils/projets.py sync
python scripts/outils/demo.py creer DEMO
```

La commande `projets.py sync` copie aussi dans le projet `DEMO` :

```txt
scripts/
run.sh
data/directives/mapping_options.csv
data/directives/matieres_base.csv
modeles_a_transmettre/
```

La commande `demo.py creer DEMO` réinitialise ensuite le projet `DEMO`.

Elle recrée les fichiers de démonstration dans le dossier du projet.

## Données couvertes

Le jeu `DEMO` couvre volontairement plusieurs cas fonctionnels :

```txt
exports ProNote synthétiques ;
résultats ProNote synthétiques ;
manifest des imports ;
structure de classes ;
options ouvertes ;
choix d’options nominatifs ;
option commune non contraignante ;
option contraignante ;
profil d’options très contraint ;
élève sortant ;
élève entrant ;
classe imposée ;
classe interdite ;
élèves à séparer ;
élèves à regrouper ;
ULIS ;
PAI ;
précontrôle ;
répartition ;
contrôle final ;
exports par classe.
```

## Lancer le projet DEMO

Depuis le projet central :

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

Les diagnostics intermédiaires peuvent signaler des profils d’options très contraints.

C’est attendu : le jeu de démonstration contient volontairement des cas pédagogiques.

## Résultat de référence actuel

Le résultat de référence validé est :

```txt
Import ProNote :
- fichiers importés : 3
- lignes élèves compilées : 24
- élèves distincts : 24

Résultats :
- fichiers de résultats détectés : 3
- lignes de résultats période : 24
- résultats non rapprochés : 0
- élèves sans moyenne annuelle : 0

Vivier :
- élèves à répartir : 24
- élèves exclus : 1

Options :
- fragments non reconnus : 0
- profils en erreur : 0
- paires en erreur : 0

Précontrôle :
- erreurs : 0
- alertes : 0

Répartition :
- élèves placés : 24
- élèves non placés : 0

Contrôle final :
- erreurs : 0
- alertes : 0

Export :
- élèves exportés : 24
- classes exportées : 3
```

## Fichiers générés

La synchronisation alimente notamment :

```txt
modeles_a_transmettre/
```

Le générateur alimente notamment :

```txt
data/pronote/classes/
data/pronote/resultats/
data/collecte/
data/imports/
data/directives/
```

Puis le pipeline produit :

```txt
build/
logs/
sorties/
sorties/classes/
```

## Attention

Le projet `DEMO` est jetable.

Il peut être régénéré à tout moment avec :

```bash
python scripts/outils/demo.py creer DEMO
```

Ne pas y stocker de données réelles.

Ne pas utiliser `DEMO` comme jeu de non-régression principal.

Les jeux de non-régression restent :

```txt
4e
5e_VALIDE
```

## Usage recommandé

Utiliser `DEMO` pour :

```txt
présenter le fonctionnement général ;
tester la collecte ;
vérifier une installation ;
former un utilisateur ;
contrôler rapidement qu’un changement de code ne casse pas un cas synthétique complet.
```

Utiliser `4e` et `5e_VALIDE` pour :

```txt
valider la non-régression sur des jeux réalistes ;
comparer les résultats finaux après modification du code ;
stabiliser les versions.
```



## Démonstration du flux de collecte

Le projet `DEMO` doit illustrer le workflow complet.

Il distingue donc deux dossiers différents :

```txt
modeles_a_transmettre/
→ modèles vierges à envoyer aux services

data/collecte/
→ fichiers fictifs remplis, comme s’ils avaient été retournés par les services
```

Les fichiers complétés ne doivent pas être déposés dans `modeles_a_transmettre/`.

La procédure réelle est :

```txt
1. transmettre les modèles vierges depuis modeles_a_transmettre/ ;
2. récupérer les fichiers complétés ;
3. les déposer dans data/collecte/ ;
4. vérifier la collecte ;
5. convertir la collecte ;
6. lancer le pipeline.
```

Commandes associées :

```bash
python scripts/outils/collecte.py verifier
python scripts/outils/collecte.py convertir
./run.sh
```

Dans une démonstration complète, `data/collecte/` doit donc contenir des exemples synthétiques remplis.

Les fichiers techniques de `data/imports/` et `data/directives/` doivent être considérés comme le résultat de la conversion, pas comme le point d’entrée pédagogique principal.
