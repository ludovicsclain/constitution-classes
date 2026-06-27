# Dépannage

## Objectif

Ce document recense les problèmes fréquents rencontrés pendant l’utilisation du projet de constitution des classes.

Il complète :

```txt
docs/02_mode_operatoire_annuel.md
docs/03_donnees_a_collecter.md
docs/04_fichiers_de_collecte.md
docs/07_reference_fichiers_techniques.md
docs/08_reference_pipeline_actuelle.md
```

## 1. Vérifications rapides

Avant d’analyser une erreur en détail, exécuter depuis le dossier principal :

```bash
python scripts/outils/projets.py compile
python scripts/outils/collecte.py verifier
```

Si la collecte est propre :

```bash
python scripts/outils/collecte.py convertir --dry-run
```

Puis, seulement si le dry-run est conforme :

```bash
python scripts/outils/collecte.py convertir
```

## 2. Le terminal ne trouve plus `python`, `python3` ou d’autres commandes

Symptômes possibles :

```txt
command not found: python3
command not found: ls
command not found: sed
```

Cause fréquente sous zsh : une variable nommée `path` a été créée et a écrasé la variable spéciale `path`, liée à `PATH`.

À éviter :

```bash
path="/chemin/vers/projet"
```

À utiliser :

```bash
projet="/chemin/vers/projet"
```

Correction immédiate :

```bash
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
```

Puis réactiver l’environnement virtuel :

```bash
source /Users/ludovicsclain/Documents/virtualenvs/venv_constitution-classes/bin/activate
```

## 3. Mauvais dossier courant

Symptômes possibles :

```txt
No such file or directory
python: can't open file ...
scripts/outils/projets.py introuvable
```

Vérifier le dossier courant :

```bash
pwd
```

Revenir au dossier principal :

```bash
cd "/Volumes/LSC Seagate 4T/3_Templates/scripts/finder/_COLLEGE/constitution_classes/constitution-classes"
```

Vérifier la présence des dossiers attendus :

```bash
ls
ls scripts
ls data
ls docs
```

## 4. L’environnement virtuel n’est pas activé

Symptômes possibles :

```txt
ModuleNotFoundError
pandas introuvable
openpyxl introuvable
```

Activer l’environnement :

```bash
source /Users/ludovicsclain/Documents/virtualenvs/venv_constitution-classes/bin/activate
```

Le prompt doit commencer par :

```txt
(venv_constitution-classes)
```

Vérifier Python :

```bash
which python
python --version
```

## 5. Erreur de compilation Python

Commande :

```bash
python scripts/outils/projets.py compile
```

ou :

```bash
python -m py_compile scripts/*.py scripts/lib/*.py scripts/outils/*.py
```

Symptômes possibles :

```txt
SyntaxError
IndentationError
NameError au chargement
```

Actions :

```txt
lire le nom du fichier indiqué ;
lire le numéro de ligne ;
corriger le fichier concerné ;
relancer la compilation.
```

Si l’erreur apparaît après un patch manuel, vérifier en priorité :

```txt
guillemets non fermés ;
parenthèses non fermées ;
indentation ;
fonction dupliquée partiellement ;
bloc inséré au mauvais endroit.
```

## 6. Fichiers CSV mal encodés ou mal séparés

Le projet attend des CSV au séparateur :

```txt
;
```

Encodages généralement acceptés :

```txt
utf-8-sig
utf-8
cp1252
latin1
```

Symptômes possibles :

```txt
colonnes non reconnues ;
toutes les données dans une seule colonne ;
caractères accentués dégradés ;
en-tête modifié.
```

Vérifier les premières lignes :

```bash
sed -n '1,5p' data/collecte/NOM_DU_FICHIER.csv
```

Vérifier le séparateur :

```bash
python - <<'PY'
from pathlib import Path

for path in Path("data/collecte").glob("*.csv"):
    first = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()[0]
    print(path.name, "colonnes détectées :", len(first.split(";")))
PY
```

Si le fichier vient d’Excel, vérifier qu’il a bien été exporté en CSV séparé par point-virgule.

## 7. Fichiers parasites macOS

Symptômes possibles :

```txt
fichiers ._* détectés ;
fichiers .DS_Store ;
doublons inattendus ;
imports parasites.
```

Nettoyer :

```bash
find . -name "._*" -delete
find . -name ".DS_Store" -delete
```

Puis régénérer l’arborescence :

```bash
find . \
  -path "./.venv" -prune -o \
  -path "./.git" -prune -o \
  -path "*/__pycache__" -prune -o \
  -name "._*" -prune -o \
  -name ".DS_Store" -prune -o \
  -print | sort > arborescence.txt
```

## 8. La vérification de collecte signale des erreurs

Commande :

```bash
python scripts/outils/collecte.py verifier
```

Lire :

```txt
build/collecte_controle.csv
logs/collecte_rapport.md
```

Les erreurs bloquent la conversion.

Erreurs fréquentes :

```txt
en-tête modifié ;
classe cible manquante ;
effectif cible non entier ;
effectif cible supérieur à l’effectif max ;
statut inconnu ;
type inconnu ;
classe citée inconnue ;
nom ou prénom manquant.
```

Corriger les fichiers dans :

```txt
data/collecte/
```

Puis relancer :

```bash
python scripts/outils/collecte.py verifier
```

## 9. La conversion de collecte n’écrit rien

Commande :

```bash
python scripts/outils/collecte.py convertir
```

Si le résumé indique :

```txt
IGNORÉ_SOURCE_VIDE
```

cela signifie que la source de collecte ne contient aucune ligne active exploitable.

C’est normal si le fichier est volontairement vide.

Vérifier le résumé :

```bash
cat build/collecte_conversion_resume.csv
```

Causes possibles :

```txt
fichier de collecte vide ;
lignes désactivées avec Actif = non ;
nom ou option manquante ;
classe compatible manquante ;
ligne sans information utile.
```

## 10. La conversion a écrit des données de test

Symptômes :

```txt
DUPONT
MARTIN
DURAND
PETIT
Test dry-run
```

Rechercher les dettes de test :

```bash
grep -R "Test dry-run\|DUPONT\|MARTIN\|DURAND\|PETIT" \
  data/directives data/imports data/collecte modeles_a_transmettre \
  || echo "OK - aucune donnée de test détectée dans les fichiers de travail."
```

Remettre les fichiers concernés à leur en-tête si nécessaire.

Exemples :

```bash
cat > data/directives/eleves_a_separer.csv <<'EOF2'
Nom 1;Prénom 1;Nom 2;Prénom 2;Contrainte;Commentaire
EOF2

cat > data/directives/eleves_a_regrouper.csv <<'EOF2'
Nom 1;Prénom 1;Nom 2;Prénom 2;Contrainte;Commentaire
EOF2

cat > data/directives/ulis_notifies.csv <<'EOF2'
Nom;Prénom;Classe préconisée;Commentaire
EOF2
```

Puis vérifier :

```bash
python scripts/outils/collecte.py verifier
```

## 11. Restaurer après une conversion de test

Les conversions réelles sauvegardent les anciens fichiers techniques dans :

```txt
build/backup_collecte/
```

Voir le dernier backup :

```bash
ls -td build/backup_collecte/* | head -n 1
```

Restaurer un fichier :

```bash
BACKUP=$(ls -td build/backup_collecte/* | head -n 1)
cp "$BACKUP/data/directives/ulis_notifies.csv" data/directives/ulis_notifies.csv
```

Adapter le chemin au fichier concerné.

Après restauration :

```bash
python scripts/outils/collecte.py verifier
```

## 12. Les exports ProNote ne sont pas importés

Symptômes possibles :

```txt
Fichiers importés : 0
Élèves distincts : 0
```

Vérifier les dossiers :

```bash
ls data/pronote/classes
ls data/pronote/resultats
```

Les listes d’élèves doivent être dans :

```txt
data/pronote/classes/
```

Les résultats doivent être dans :

```txt
data/pronote/resultats/
```

Si les noms des fichiers sont ambigus, renseigner :

```txt
data/collecte/direction_manifest_imports.csv
```

puis convertir :

```bash
python scripts/outils/collecte.py convertir
```

Le fichier technique produit est :

```txt
data/imports/manifest_imports.csv
```

## 13. Résultats ProNote non rapprochés

Symptômes possibles dans `02_calcul_moyennes.py` :

```txt
Résultats non rapprochés : ...
Élèves de la compilation sans moyenne annuelle : ...
```

Fichiers à lire :

```txt
build/02_resultats_non_rapproches.csv
build/02_classes_sans_moyenne.csv
logs/02_rapport_moyennes.md
```

Causes fréquentes :

```txt
nom ou prénom orthographié différemment ;
accents ou tirets différents ;
élève sorti ou entrant ;
résultat présent pour une classe non importée ;
période mal identifiée ;
fichier de résultat non déclaré dans le manifest.
```

Certaines lignes non rapprochées peuvent être acceptables si elles concernent des élèves hors vivier.

## 14. Options non reconnues

Symptômes possibles dans `03a_normaliser_options.py` :

```txt
Fragments non reconnus : ...
```

Fichiers à lire :

```txt
build/03a_options_non_reconnues.csv
logs/03a_rapport_normalisation_options.md
```

Le mapping se règle dans :

```txt
data/directives/mapping_options.csv
```

Principe :

```csv
Libellé source;Option canonique;Actif;Commentaire
```

Exemple :

```csv
LLC CRÉOLE;LLC CREOLE;oui;
```

Si l’option est commune et non contraignante, elle peut être reconnue puis ignorée si elle n’apparaît pas dans :

```txt
data/directives/options_par_classe.csv
```

Ne pas remettre `mapping_options.csv` à vide.

## 15. Option sans classe compatible

Symptômes possibles :

```txt
option sans classe compatible ;
profil d’options impossible ;
classe imposée incompatible avec les options.
```

Fichiers à lire :

```txt
build/03a2_profils_options.csv
build/03a2_paires_options.csv
build/03b_precontrole.csv
logs/03a2_rapport_combinaisons_options.md
logs/03b_rapport_precontrole.md
```

Fichier à vérifier :

```txt
data/directives/options_par_classe.csv
```

Questions à poser :

```txt
l’option est-elle réellement ouverte ?
la classe compatible est-elle correcte ?
l’élève a-t-il une combinaison impossible ?
une classe imposée entre-t-elle en contradiction avec l’option ?
le mapping d’options renvoie-t-il vers la bonne option canonique ?
```

## 16. Précontrôle bloquant

Symptôme :

```txt
03b_precontrole.py
→ Erreurs : ...
```

Le pipeline doit être arrêté tant qu’il existe des erreurs de précontrôle.

Fichiers à lire :

```txt
build/03b_precontrole.csv
build/03b_precontrole_eleves.csv
build/03b_precontrole_profils_options.csv
logs/03b_rapport_precontrole.md
```

Erreurs fréquentes :

```txt
effectif total cible incohérent ;
vivier supérieur aux capacités ;
option sans classe compatible ;
profil d’options impossible ;
classe imposée inconnue ;
classe imposée incompatible.
```

Corriger d’abord :

```txt
data/directives/classes_cibles.csv
data/directives/options_par_classe.csv
data/directives/contraintes_eleves.csv
data/directives/ulis_notifies.csv
```

Puis relancer :

```bash
./run.sh
```

## 17. Élèves non placés

Symptômes :

```txt
Élèves non placés : ...
```

Fichiers à lire :

```txt
build/04_eleves_non_places.csv
build/04_controle_repartition.csv
logs/04_rapport_repartition.md
```

Causes possibles :

```txt
capacités insuffisantes ;
contraintes trop fortes ;
option trop restrictive ;
classe imposée impossible ;
séparation/regroupement contradictoire ;
vivier supérieur aux effectifs max.
```

Corriger les contraintes ou les capacités, puis relancer le pipeline.

## 18. Ajustement manuel refusé

Symptômes dans `04b_tracer_ajustements.py` :

```txt
Ajustements actifs : ...
Ajustements appliqués : 0
Erreurs : ...
```

Fichiers à lire :

```txt
data/imports/ajustements_manuels.csv
build/04b_controle_ajustements_manuels.csv
logs/04b_rapport_ajustements_manuels.md
```

Cause fréquente :

```txt
Classe automatique attendue ne correspond plus à la classe calculée.
```

Action :

```txt
vérifier la classe automatique actuelle ;
mettre à jour Classe automatique attendue ;
ou désactiver l’ajustement avec Actif = non.
```

## 19. Alertes finales

Symptômes :

```txt
05_controles.py
→ Erreurs : 0
→ Alertes : ...
```

Fichiers à lire :

```txt
build/05_erreurs_alertes.csv
logs/05_rapport_controle.md
```

Les alertes ne bloquent pas nécessairement l’export.

Elles doivent être lues et comprises.

Alertes acceptables selon le contexte :

```txt
élève sans moyenne annuelle ;
profil d’options très contraint ;
classe proche du maximum ;
déséquilibre modéré.
```

Ne pas ignorer une alerte sans l’avoir lue.

## 20. Export final absent ou incomplet

Symptômes :

```txt
sorties/repartition_complete.csv absent ;
sorties/classes/ vide ;
Export final non lancé.
```

Vérifier que les étapes précédentes n’ont pas échoué.

Relancer :

```bash
./run.sh
```

ou depuis le projet central :

```bash
python scripts/outils/projets.py run NOM_DU_PROJET
```

Fichiers attendus :

```txt
sorties/repartition_complete.csv
sorties/classes/*.csv
sorties/manifest.md
```

## 21. Synchronisation de projet incorrecte

Commande :

```bash
python scripts/outils/projets.py sync
```

Fichier de configuration :

```txt
data/projets/projets.csv
```

Vérifier :

```txt
Projet ;
Niveau ;
Chemin ;
Actif ;
Commentaire.
```

La synchronisation copie le code et les directives partagées, mais ne doit pas effacer les données spécifiques au projet.

Si un projet ne se synchronise pas :

```txt
vérifier le chemin ;
vérifier Actif = oui ;
vérifier que le dossier existe ;
relancer compile.
```

## 22. Fichiers permanents à ne pas vider

Ne pas remettre à vide :

```txt
data/directives/mapping_options.csv
data/directives/matieres_base.csv
```

Ces fichiers contiennent des référentiels permanents.

Ils doivent avoir du contenu.

Fichiers généralement vides hors campagne réelle :

```txt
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
```

## 23. Commande de diagnostic global

Depuis le dossier principal :

```bash
python scripts/outils/projets.py compile
python scripts/outils/collecte.py verifier
python scripts/outils/collecte.py convertir --dry-run
grep -R "Test dry-run\|DUPONT\|MARTIN\|DURAND\|PETIT" \
  data/directives data/imports data/collecte modeles_a_transmettre \
  || echo "OK - aucune donnée de test détectée."
```

## 24. Nettoyage final

```bash
rm -rf build/tests_collecte_*
rm -rf build/backup_collecte

find . -name "._*" -delete
find . -name ".DS_Store" -delete

find . \
  -path "./.venv" -prune -o \
  -path "./.git" -prune -o \
  -path "*/__pycache__" -prune -o \
  -name "._*" -prune -o \
  -name ".DS_Store" -prune -o \
  -print | sort > arborescence.txt
```

Puis vérifier :

```bash
python scripts/outils/projets.py compile
python scripts/outils/collecte.py verifier
```

