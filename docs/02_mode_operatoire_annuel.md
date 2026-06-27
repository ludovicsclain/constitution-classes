# Mode opératoire annuel

## Objectif

Ce document décrit la procédure annuelle pour constituer les classes à partir :

- des exports ProNote ;
- des choix d’options ;
- des contraintes vie scolaire ;
- des suivis ULIS, notifications ou vigilances ;
- des fichiers de paramétrage internes.

Le pipeline produit des fichiers de contrôle, une répartition complète et des exports par classe.

## Vue d’ensemble

```txt
1. Préparer ou sélectionner le projet de niveau
2. Récupérer les exports ProNote
3. Récupérer les fichiers de collecte complétés
4. Vérifier la collecte
5. Convertir la collecte
6. Lancer le pipeline
7. Lire les contrôles
8. Corriger si nécessaire
9. Exporter et transmettre les classes
```

## 1. Se placer dans le projet principal

```bash
cd "/Volumes/LSC Seagate 4T/3_Templates/scripts/finder/_COLLEGE/constitution_classes/constitution-classes"
source /Users/ludovicsclain/Documents/virtualenvs/venv_constitution-classes/bin/activate
```

Vérifier que le code compile :

```bash
python scripts/outils/projets.py compile
```

Résultat attendu :

```txt
OK - Compilation réussie : ...
```

## 2. Vérifier ou créer les modèles de collecte

Les modèles à transmettre aux services sont dans :

```txt
modeles_a_transmettre/
```

Pour les créer ou les compléter s’ils manquent :

```bash
python scripts/outils/collecte.py init-modeles
```

Les fichiers à transmettre sont :

```txt
direction_manifest_imports.csv
direction_structure_classes.csv
direction_options_ouvertes.csv
direction_choix_options_eleves.csv
vie_scolaire_mouvements_eleves.csv
vie_scolaire_separer_regrouper.csv
suivis_ulis_notifies.csv
```

Voir aussi :

```txt
docs/04_fichiers_de_collecte.md
docs/05_modeles_emails.md
docs/10_dictionnaire_colonnes_collecte.md
docs/11_lexique.md
```

## 3. Préparer le projet de niveau

Les projets déclarés sont dans :

```txt
data/projets/projets.csv
```

Afficher les projets connus :

```bash
python scripts/outils/projets.py list
```

Synchroniser le code central vers les projets déclarés :

```bash
python scripts/outils/projets.py sync
```

La synchronisation copie le socle commun depuis le projet central vers les projets déclarés :

```txt
scripts/
run.sh
data/directives/mapping_options.csv
data/directives/matieres_base.csv
modeles_a_transmettre/
```

Elle synchronise donc :

```txt
le code ;
le script de lancement ;
les référentiels partagés ;
les modèles vierges à transmettre aux services.
```

Elle ne remplace pas les données propres à une campagne :

```txt
exports ProNote ;
fichiers de collecte complétés ;
directives propres au niveau ;
résultats intermédiaires ;
logs ;
sorties finales.
```


## 4. Déposer les exports ProNote

Dans le projet de niveau concerné, déposer les exports ProNote dans :

```txt
data/pronote/classes/
data/pronote/resultats/
```

Exemples :

```txt
constitution-classes-4e/data/pronote/classes/
constitution-classes-4e/data/pronote/resultats/
```

Les exports de listes de classe vont dans `classes/`.

Les exports de résultats vont dans `resultats/`.

## 5. Déclarer les imports ProNote si nécessaire

Si les noms de fichiers ProNote ne permettent pas de déduire clairement la classe ou la période, utiliser :

```txt
data/collecte/direction_manifest_imports.csv
```

puis convertir la collecte.

Le fichier technique produit est :

```txt
data/imports/manifest_imports.csv
```

Si `manifest_imports.csv` est vide, les scripts essaient de fonctionner avec l’ancien mécanisme d’inférence par nom de fichier.

## 6. Déposer les fichiers de collecte complétés

Les fichiers complétés par les services doivent être placés dans :

```txt
data/collecte/
```

Il faut conserver les en-têtes d’origine et le séparateur `;`.

Les fichiers de collecte peuvent rester vides. Une collecte vide ne remplace pas les fichiers techniques existants.

## 7. Vérifier la collecte

Avant toute conversion :

```bash
python scripts/outils/collecte.py verifier
```

Résultat attendu si tout est propre :

```txt
OK - Vérification de la collecte terminée.
Erreurs : 0
Alertes : 0
Informations : ...
```

Les fichiers générés sont :

```txt
build/collecte_controle.csv
logs/collecte_rapport.md
```

S’il existe au moins une erreur, il faut corriger les fichiers de collecte avant de continuer.

## 8. Simuler la conversion

Avant une écriture réelle, il est recommandé de lancer :

```bash
python scripts/outils/collecte.py convertir --dry-run
```

Le mode `--dry-run` :

```txt
vérifie la collecte ;
simule la conversion ;
produit un résumé ;
ne modifie aucun fichier technique.
```

Le résumé est écrit dans :

```txt
build/collecte_conversion_resume.csv
```

## 9. Convertir la collecte

Si le dry-run est conforme :

```bash
python scripts/outils/collecte.py convertir
```

Cette commande peut générer ou mettre à jour :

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

Avant écriture, les anciens fichiers techniques sont sauvegardés dans :

```txt
build/backup_collecte/
```

Si une source de collecte est vide, le fichier technique correspondant est laissé inchangé.

## 10. Lancer le pipeline localement

Dans un projet de niveau, lancer :

```bash
./run.sh
```

Le pipeline exécute :

```txt
00_convertir_choix_options.py
01_import_pronote.py
02_calcul_moyennes.py
03_prepare_vivier.py
03a_normaliser_options.py
03a2_combinaisons_options.py
03b_precontrole.py
04_repartition.py
04b_tracer_ajustements.py
05_controles.py
06_export.py
```

## 11. Lancer un projet depuis le projet central

Depuis le projet principal, on peut lancer un projet déclaré :

```bash
python scripts/outils/projets.py run 4e
python scripts/outils/projets.py run 5e_VALIDE
```

La commande :

```txt
compile le code ;
synchronise le projet demandé ;
lance son run.sh ;
affiche les résultats du pipeline.
```

## 12. Lire les contrôles intermédiaires

Les principaux rapports sont dans :

```txt
logs/
```

Les fichiers CSV de contrôle sont dans :

```txt
build/
```

Contrôles importants :

```txt
01_import_pronote.py
→ élèves importés, doublons, sorties détectées

02_calcul_moyennes.py
→ résultats rapprochés, résultats non rapprochés, élèves sans moyenne

03_prepare_vivier.py
→ élèves à répartir, élèves exclus

03a_normaliser_options.py
→ options reconnues ou non reconnues

03a2_combinaisons_options.py
→ profils d’options impossibles ou très contraints

03b_precontrole.py
→ erreurs bloquantes avant répartition

04_repartition.py
→ élèves placés, élèves non placés

04b_tracer_ajustements.py
→ ajustements manuels appliqués ou refusés

05_controles.py
→ erreurs et alertes finales

06_export.py
→ exports finaux
```

## 13. Interpréter les erreurs et alertes

Une erreur bloque normalement la validation de la répartition.

Une alerte doit être lue, mais peut être acceptable selon le contexte.

Exemples d’erreurs :

```txt
effectif impossible ;
option sans classe compatible ;
élève non placé ;
classe imposée incompatible ;
doublon non résolu.
```

Exemples d’alertes :

```txt
classe proche du maximum ;
profil d’options possible dans une seule classe ;
élève sans moyenne annuelle ;
déséquilibre modéré.
```

Les alertes attendues et comprises peuvent être conservées.

## 14. Ajustements manuels

Si une correction manuelle est nécessaire après la première répartition, utiliser :

```txt
data/imports/ajustements_manuels.csv
```

Colonnes :

```csv
Nom;Prénom;Nom complet;Classe automatique attendue;Classe demandée;Motif;Auteur;Actif;Commentaire
```

Règle importante :

```txt
Classe automatique attendue
```

sert de sécurité. Si l’algorithme ne place plus l’élève dans cette classe automatique, l’ajustement est refusé.

Après modification du fichier, relancer :

```bash
./run.sh
```

ou, depuis le projet central :

```bash
python scripts/outils/projets.py run NOM_DU_PROJET
```

## 15. Export final

Les fichiers finaux sont dans :

```txt
sorties/
sorties/classes/
```

Fichiers principaux :

```txt
sorties/repartition_complete.csv
sorties/classes/*.csv
sorties/manifest.md
```

Le terminal doit indiquer :

```txt
OK - Export final terminé.
Élèves exportés : ...
Classes exportées : ...
Erreurs : 0
Alertes : ...
```

La présence d’alertes n’empêche pas l’export si elles sont comprises et acceptées.

## 16. Nettoyage après validation

Après les tests ou une campagne annuelle, nettoyer les fichiers parasites macOS :

```bash
find . -name "._*" -delete
find . -name ".DS_Store" -delete
```

Mettre à jour l’arborescence :

```bash
find . \
  -path "./.venv" -prune -o \
  -path "./.git" -prune -o \
  -path "*/__pycache__" -prune -o \
  -name "._*" -prune -o \
  -name ".DS_Store" -prune -o \
  -print | sort > arborescence.txt
```

## 17. Résultats de référence actuels

Les jeux de validation actuels donnent les résultats suivants.

Pour le projet 4e :

```txt
Élèves exportés : 152
Classes exportées : 6
Erreurs : 0
Alertes : 4
```

Pour le projet 5e_VALIDE :

```txt
Élèves exportés : 162
Classes exportées : 6
Erreurs : 0
Alertes : 2
```

Ces résultats servent de repère de non-régression après modification du code.

## 18. Ordre recommandé en production

Ordre complet recommandé :

```bash
python scripts/outils/projets.py compile
python scripts/outils/collecte.py verifier
python scripts/outils/collecte.py convertir --dry-run
python scripts/outils/collecte.py convertir
python scripts/outils/projets.py sync
python scripts/outils/projets.py run NOM_DU_PROJET
```

Puis lire :

```txt
logs/
build/
sorties/manifest.md
sorties/repartition_complete.csv
```

## 19. Points de vigilance

Ne pas nommer une variable shell `path` dans zsh.

Préférer :

```bash
projet="/chemin/vers/projet"
```

et éviter :

```bash
path="/chemin/vers/projet"
```

car `path` est une variable spéciale de zsh liée à `PATH`.

Ne pas modifier les en-têtes CSV transmis aux services.

Ne pas remettre à vide les fichiers permanents suivants :

```txt
data/directives/mapping_options.csv
data/directives/matieres_base.csv
```

Ne pas supprimer les exports ProNote d’un projet de validation sans raison.

Toujours regarder les erreurs avant les alertes.
