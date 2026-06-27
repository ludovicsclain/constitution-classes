# Changelog

Toutes les évolutions notables du projet sont tracées dans ce fichier.

Le format est volontairement simple : date, statut, évolutions ajoutées, corrections et validations.

## Version stabilisée actuelle

Date : 2026-06-27

Statut : stable pré-campagne

### Ajouté

- Pipeline complet de constitution des classes.
- Import ProNote des listes d’élèves.
- Import ProNote des résultats.
- Calcul des moyennes annuelles.
- Préparation du vivier.
- Normalisation centralisée des options.
- Rapport des combinaisons d’options.
- Précontrôle avant répartition.
- Répartition automatique.
- Traçabilité des ajustements manuels.
- Contrôles finaux.
- Exports finaux par classe.
- Gestion multi-projets.
- Synchronisation du code central vers les projets de travail.
- Synchronisation des référentiels partagés :
  - `data/directives/mapping_options.csv`
  - `data/directives/matieres_base.csv`
- Synchronisation des modèles vierges :
  - `modeles_a_transmettre/`
- Couche de collecte user friendly.
- Dictionnaire des colonnes de collecte.
- Lexique métier et technique.
- Jeu de démonstration synthétique `DEMO`.
- Audit documentaire automatisé.

- Fichier `ROADMAP.md` pour distinguer réalisé, prévu et à arbitrer.
- Dictionnaire des fichiers techniques : `docs/12_dictionnaire_fichiers_techniques.md`.
- Workflow et pilotage de campagne : `docs/13_workflow_et_pilotage.md`.
- Audit documentaire renforcé à 133 contrôles.
- Contrôle documentaire de `CHANGELOG.md`, `ROADMAP.md`, `docs/12` et `docs/13`.
- Démonstration `DEMO` de bout en bout par la collecte : modèles vierges, collecte remplie, conversion, pipeline.
- Intégration de `data/directives/contraintes_eleves.csv` dans `03_prepare_vivier.py`.
- Génération de `build/03_contraintes_eleves_non_rapproches.csv` pour contrôler les contraintes non rapprochées.
### Corrigé

- Robustesse du manifeste d’imports.
- Normalisation des options pour éviter les confusions entre LV1 et LV2.
- Correction de la détection `LCA LATIN` pour éviter la confusion avec `LLC ANGLAIS`.
- Conversion de `direction_choix_options_eleves.csv` vers `choix_options_source.csv`, avec alimentation correcte de la colonne `Options`.
- Synchronisation de `matieres_base.csv` en plus de `mapping_options.csv`.
- Synchronisation de `modeles_a_transmettre/` vers les projets de travail.

- Suppression du bypass technique de `choix_options_source.csv` dans le générateur DEMO.
- Correction de la perte des classes imposées issues de `contraintes_eleves.csv` pendant la préparation du vivier.
- Respect de la préconisation ULIS sécurisée dans le flux DEMO complet.

### Validé

- Compilation Python.
- Non-régression 4e.
- Non-régression 5e_VALIDE.
- Run DEMO.
- Audit documentaire.

- Audit documentaire renforcé : 133 contrôles, 0 alerte, 0 erreur.
- Documentation de pilotage : validée.
- Documentation des fichiers techniques : validée.
- DEMO de bout en bout par la collecte : 24 élèves, 3 classes, 0 erreur, 0 alerte.
- Vérification de collecte DEMO : 0 erreur, 0 alerte.
- Conversion de collecte DEMO : fichiers techniques écrits sans erreur.

### Résultats de référence

Projet `4e` :

```txt
Élèves exportés : 152
Classes exportées : 6
Erreurs : 0
Alertes : 4
```

Variation acceptée sur `4e` :

```txt
ancienne référence : 5 alertes
run actuel : 4 alertes
alertes restantes : uniquement effectifs hors cible et équilibre garçons (4 DUMAS, 4 HUGO, 4 PAGNOL)
aucune alerte de contrainte nominative, option, séparation, regroupement ou préconisation ULIS
build/03_contraintes_eleves_non_rapproches.csv : vide
vivier 4e : 0 élève avec classe imposée ou classe interdite active
verdict : variation normale liée à la stochasticité de la répartition — non-régression validée
```

Projet `5e_VALIDE` :

```txt
Élèves exportés : 162
Classes exportées : 6
Erreurs : 0
Alertes : 2
```

Projet `DEMO` :

```txt
Élèves exportés : 24
Classes exportées : 3
Erreurs : 0
Alertes : 0
```

## Validation de clôture — stabilisation 2026-06-27

Date : 2026-06-27

### Séquence exécutée

```bash
find . -name "._*" -delete
find . -name ".DS_Store" -delete
find . -type d -name "__pycache__" -prune -exec rm -rf {} +
python scripts/outils/projets.py compile
python scripts/outils/audit_docs.py
python scripts/outils/demo.py creer DEMO
python scripts/outils/projets.py run DEMO
```

### Résultats

```txt
Arborescence : propre (aucun élément temporaire détecté)
Compilation  : OK — 23 fichiers
Audit docs   : OK — 139 contrôles, 0 alerte, 0 erreur
DEMO         : 24 élèves, 3 classes, 0 erreur, 0 alerte
```

### Corrections apportées dans ce palier

- Documentation du pipeline complétée : `docs/08` couvre désormais les 11 étapes réelles de `run.sh` (ajout de 03a, 03a2, 03b, 04b).
- `docs/12` enrichi d'une section listant les fichiers de contrôle générés par le pipeline (`build/`).
- `docs/01_installation_premiere_utilisation.md` rédigé intégralement (5 sections).
- `docs/13` complété avec les fichiers de contrôle à consulter après exécution.
- Chaîne de transformation `direction_manifest_imports.csv` → `manifest_imports.csv` documentée dans `docs/04` et `docs/12`.
- `audit_docs.py` renforcé : 6 nouveaux marqueurs critiques (étapes 03a, 03a2, 03b, 04b et `build/03_contraintes_eleves_non_rapproches.csv`).
- Résumé terminal de `collecte.py convertir` enrichi : affiche désormais `source → cible → action`.
- `docs/08` ajouté dans le parcours conseillé du `README.md`.
- Dettes techniques documentées par commentaires dans `04_repartition.py`, `05_controles.py`, `03b_precontrole.py`.
- Modules stubs `scripts/lib/contraintes.py`, `modeles.py`, `scoring.py` dotés de docstrings explicites.
- Fonctions orphelines supprimées : `statut_sortant()`, `statut_entrant()`, `contenu_non_vide()`.
- `openpyxl` retiré de `requirements.txt` (jamais importé).
- Mise en forme Markdown corrigée dans `CHANGELOG.md` et `ROADMAP.md`.
- `ROADMAP.md` complété : deux tickets de dette technique (`Centralisation options / compatibilités`, `audit_pipeline.py`).
- Audit documentaire porté à 139 contrôles (était 133).

