# Dictionnaire des colonnes de collecte

## Objectif

Ce document explique les colonnes des fichiers placés dans :

- `modeles_a_transmettre/`
- `data/collecte/`

Les fichiers de `modeles_a_transmettre/` sont les modèles vierges à transmettre aux services.

Les fichiers de `data/collecte/` sont les fichiers complétés à contrôler puis convertir.

## Règles générales

Les fichiers sont des CSV séparés par point-virgule.

Encodage recommandé :

- UTF-8 avec BOM ;
- export CSV depuis LibreOffice ou Excel accepté si le séparateur est bien `;`.

Les en-têtes ne doivent pas être modifiés.

Ne pas renommer les colonnes.

Ne pas supprimer de colonnes.

Ne pas fusionner de cellules.

Une ligne vide est ignorée.

Une colonne de commentaire ou de motif est libre, sauf indication contraire.

## Valeurs usuelles

### Colonne `Actif`

La colonne `Actif` permet d’activer ou non une ligne de collecte.

Valeurs recommandées :

| Valeur | Signification |
|---|---|
| `oui` | la ligne doit être prise en compte |
| `non` | la ligne est conservée mais ignorée |
| vide | généralement interprété comme actif, sauf contrôle contraire |

Recommandation : remplir explicitement `oui` ou `non`.

### Colonnes `Nom` et `Prénom`

Ces colonnes servent au rapprochement avec les exports ProNote.

Attendu :

| Colonne | Remplissage |
|---|---|
| `Nom` | nom de famille de l’élève |
| `Prénom` | prénom usuel de l’élève |

Recommandations :

- éviter les surnoms ;
- utiliser l’orthographe ProNote si possible ;
- ne pas écrire le nom complet dans une seule colonne ;
- ne pas inverser nom et prénom.

### Colonnes de commentaire

Les colonnes suivantes sont libres :

- `Commentaire`
- `Motif`
- `Préconisation`

Elles servent à documenter humainement la décision.

Elles ne doivent pas contenir une information structurante qui devrait être dans une autre colonne.

Exemple incorrect :

| Nom | Prénom | Commentaire |
|---|---|---|
| MARTIN | Léa | À mettre en 5B |

Exemple correct :

| Nom | Prénom | Classe imposée | Commentaire |
|---|---|---|---|
| MARTIN | Léa | 5B | Demande validée en conseil |

## 1. `direction_manifest_imports.csv`

Fichier modèle :

- `modeles_a_transmettre/direction_manifest_imports.csv`

Fichier complété :

- `data/collecte/direction_manifest_imports.csv`

Rôle : déclarer explicitement les exports ProNote à importer.

Colonnes :

| Colonne | Obligatoire | Type de valeur | Attendu |
|---|---:|---|---|
| `Type export` | oui | valeur imposée | type d’export ProNote |
| `Nom fichier` | oui | nom de fichier | nom exact du fichier CSV dans `data/pronote/classes/` ou `data/pronote/resultats/` |
| `Classe source` | recommandé | texte | classe d’origine concernée |
| `Période` | pour les résultats | texte court | période du relevé de résultats |
| `Actif` | recommandé | `oui` / `non` | indique si la ligne est prise en compte |
| `Commentaire` | non | texte libre | précision humaine |

Valeurs autorisées pour `Type export` :

| Valeur | Signification |
|---|---|
| `classe` | export ProNote de liste d’élèves |
| `resultats` | export ProNote de résultats ou moyennes |

Exemples :

| Type export | Nom fichier | Classe source | Période | Actif | Commentaire |
|---|---|---|---|---|---|
| classe | 6A_classes.csv | 6A |  | oui | Liste élèves |
| resultats | 6A_resultats_s1.csv | 6A | S1 | oui | Résultats semestre 1 |

Erreurs fréquentes :

- écrire `résultats` avec accent au lieu de `resultats` ;
- indiquer un fichier qui n’existe pas ;
- déclarer un fichier de résultats comme `classe` ;
- laisser `Actif` vide dans un fichier ambigu.

## 2. `direction_structure_classes.csv`

Fichier modèle :

- `modeles_a_transmettre/direction_structure_classes.csv`

Fichier complété :

- `data/collecte/direction_structure_classes.csv`

Rôle : définir les classes cibles à constituer.

Colonnes :

| Colonne | Obligatoire | Type de valeur | Attendu |
|---|---:|---|---|
| `Niveau` | recommandé | texte | niveau ou campagne concernée |
| `Classe cible` | oui | nom exact | classe à constituer |
| `Effectif cible` | oui | nombre entier | effectif souhaité |
| `Effectif max` | oui | nombre entier | effectif maximum autorisé |
| `Commentaire` | non | texte libre | précision humaine |

Exemples :

| Niveau | Classe cible | Effectif cible | Effectif max | Commentaire |
|---|---|---:|---:|---|
| 5e | 5 CASSIOPEE | 27 | 28 | Classe cible |
| 5e | 5 JUPITER | 27 | 28 | Classe cible |

Règles :

- `Effectif max` doit être supérieur ou égal à `Effectif cible` ;
- les noms de classes cibles doivent être repris exactement dans les autres fichiers ;
- éviter les variantes typographiques.

Exemple de risque :

| Forme A | Forme B |
|---|---|
| `5 CASSIOPEE` | `5 CASSIOPÉE` |

Ces deux valeurs peuvent être interprétées différemment selon les traitements.

## 3. `direction_options_ouvertes.csv`

Fichier modèle :

- `modeles_a_transmettre/direction_options_ouvertes.csv`

Fichier complété :

- `data/collecte/direction_options_ouvertes.csv`

Rôle : déclarer les options ouvertes et les classes compatibles.

Colonnes :

| Colonne | Obligatoire | Type de valeur | Attendu |
|---|---:|---|---|
| `Niveau` | recommandé | texte | niveau ou campagne concernée |
| `Option` | oui | option canonique | nom de l’option |
| `Classe compatible` | oui | classe cible exacte | classe dans laquelle cette option est possible |
| `Barrette` | recommandé | code court | groupe d’organisation ou d’incompatibilité |
| `Contrainte` | recommandé | valeur contrôlée | force de la contrainte |
| `Actif` | recommandé | `oui` / `non` | indique si la ligne est prise en compte |
| `Commentaire` | non | texte libre | précision humaine |

Valeurs recommandées pour `Contrainte` :

| Valeur | Signification |
|---|---|
| `dure` | l’option doit impérativement être respectée |

Actuellement, utiliser `dure` par défaut.

Exemples :

| Niveau | Option | Classe compatible | Barrette | Contrainte | Actif | Commentaire |
|---|---|---|---|---|---|---|
| 5e | FOOTBALL | 5 CASSIOPEE | FOOT | dure | oui | Section sportive |
| 5e | LCA LATIN | 5 JUPITER | LCA | dure | oui | Latin |
| 5e | LLC ANGLAIS | 5 VENUS | LLC | dure | oui | LLC anglais |

Principe :

Une option compatible avec plusieurs classes doit être inscrite sur plusieurs lignes.

Exemple :

| Option | Classe compatible |
|---|---|
| FOOTBALL | 5 CASSIOPEE |
| FOOTBALL | 5 MARS |

Erreurs fréquentes :

- écrire plusieurs classes dans `Classe compatible` ;
- écrire une classe qui n’existe pas dans `direction_structure_classes.csv` ;
- confondre `LCA LATIN` et `LLC ANGLAIS` ;
- oublier d’activer la ligne.

## 4. `direction_choix_options_eleves.csv`

Fichier modèle :

- `modeles_a_transmettre/direction_choix_options_eleves.csv`

Fichier complété :

- `data/collecte/direction_choix_options_eleves.csv`

Rôle : déclarer les choix d’options des élèves.

Colonnes :

| Colonne | Obligatoire | Type de valeur | Attendu |
|---|---:|---|---|
| `Nom` | oui | texte | nom de l’élève |
| `Prénom` | oui | texte | prénom de l’élève |
| `Classe actuelle` | recommandé | classe source | classe d’origine de l’élève |
| `Option 1` | selon cas | option | premier choix ou première option |
| `Option 2` | non | option | deuxième option |
| `Option 3` | non | option | troisième option |
| `Option 4` | non | option | quatrième option |
| `Commentaire` | non | texte libre | précision humaine |

Exemple :

| Nom | Prénom | Classe actuelle | Option 1 | Option 2 | Option 3 | Option 4 | Commentaire |
|---|---|---|---|---|---|---|---|
| DUPONT | Lina | 6A | LCA LATIN | FOOTBALL |  |  | Choix validé |
| MARTIN | Noé | 6B | LLC ANGLAIS |  |  |  |  |

Remplissage attendu :

- une option par colonne ;
- ne pas séparer plusieurs options par virgule dans une même cellule ;
- utiliser si possible les noms canoniques ;
- les variantes reconnues peuvent être normalisées par le pipeline si elles existent dans `mapping_options.csv`.

Exemples de valeurs canoniques fréquentes :

| Option |
|---|
| FOOTBALL |
| LCA LATIN |
| LLC ANGLAIS |
| LLC ESPAGNOL |
| LLC CREOLE |
| LV1 ESPAGNOL |
| LV1 ALLEMAND |
| LV2 ESPAGNOL |
| LV2 ALLEMAND |

Erreurs fréquentes :

- écrire `Latin + Football` dans `Option 1` ;
- mettre une option dans `Commentaire` ;
- créer une option non déclarée dans `direction_options_ouvertes.csv` ;
- utiliser une abréviation non prévue dans `mapping_options.csv`.

## 5. `vie_scolaire_mouvements_eleves.csv`

Fichier modèle :

- `modeles_a_transmettre/vie_scolaire_mouvements_eleves.csv`

Fichier complété :

- `data/collecte/vie_scolaire_mouvements_eleves.csv`

Rôle : déclarer les élèves entrants, sortants ou porteurs de contraintes individuelles.

Colonnes :

| Colonne | Obligatoire | Type de valeur | Attendu |
|---|---:|---|---|
| `Nom` | oui | texte | nom de l’élève |
| `Prénom` | oui | texte | prénom de l’élève |
| `Classe actuelle` | selon cas | classe source | classe actuelle ou ancienne classe |
| `Statut` | recommandé | valeur contrôlée | situation de l’élève |
| `Classe demandée` | non | classe cible | classe souhaitée pour un entrant |
| `Classe imposée` | non | classe cible | classe obligatoire |
| `Classe interdite` | non | classe cible | classe à éviter impérativement |
| `Motif` | recommandé | texte libre | justification |
| `Actif` | recommandé | `oui` / `non` | indique si la ligne est prise en compte |
| `Commentaire` | non | texte libre | précision humaine |

Valeurs recommandées pour `Statut` :

| Valeur | Signification |
|---|---|
| `entrant` | élève à ajouter au vivier |
| `sortant` | élève à exclure du vivier |
| `maintenu` | élève déjà présent, avec une contrainte éventuelle |

Exemples :

| Nom | Prénom | Classe actuelle | Statut | Classe demandée | Classe imposée | Classe interdite | Motif | Actif | Commentaire |
|---|---|---|---|---|---|---|---|---|---|
| DURAND | Emma | 6A | sortant |  |  |  | Départ établissement | oui |  |
| ZEN | Zoé |  | entrant | 5C |  |  | Arrivée établissement | oui |  |
| PETIT | Sami | 6B | maintenu |  | 5A |  | Contrainte validée | oui |  |
| MOREAU | Lina | 6C | maintenu |  |  | 5B | Séparation pédagogique | oui |  |

Différence entre les colonnes :

| Colonne | Effet |
|---|---|
| `Classe demandée` | indication de souhait, surtout pour un entrant |
| `Classe imposée` | contrainte forte : l’élève doit aller dans cette classe |
| `Classe interdite` | contrainte forte : l’élève ne doit pas aller dans cette classe |

Erreurs fréquentes :

- mettre deux classes dans `Classe imposée` ;
- utiliser une classe non déclarée comme classe cible ;
- oublier `sortant` pour un élève qui quitte l’établissement ;
- écrire la contrainte uniquement dans `Motif`.

## 6. `vie_scolaire_separer_regrouper.csv`

Fichier modèle :

- `modeles_a_transmettre/vie_scolaire_separer_regrouper.csv`

Fichier complété :

- `data/collecte/vie_scolaire_separer_regrouper.csv`

Rôle : déclarer les binômes d’élèves à séparer ou à regrouper.

Colonnes :

| Colonne | Obligatoire | Type de valeur | Attendu |
|---|---:|---|---|
| `Type` | oui | valeur contrôlée | séparation ou regroupement |
| `Nom élève 1` | oui | texte | nom du premier élève |
| `Prénom élève 1` | oui | texte | prénom du premier élève |
| `Nom élève 2` | oui | texte | nom du second élève |
| `Prénom élève 2` | oui | texte | prénom du second élève |
| `Motif` | recommandé | texte libre | justification |
| `Actif` | recommandé | `oui` / `non` | indique si la ligne est prise en compte |
| `Commentaire` | non | texte libre | précision humaine |

Valeurs recommandées pour `Type` :

| Valeur | Signification |
|---|---|
| `séparer` | les deux élèves ne doivent pas être dans la même classe |
| `separer` | variante sans accent acceptée si prévue par le traitement |
| `regrouper` | les deux élèves doivent être dans la même classe |

Exemples :

| Type | Nom élève 1 | Prénom élève 1 | Nom élève 2 | Prénom élève 2 | Motif | Actif | Commentaire |
|---|---|---|---|---|---|---|---|
| séparer | DUPONT | Lina | MARTIN | Noé | Conflit | oui |  |
| regrouper | BERNARD | Eva | SIMON | Adam | Appui pédagogique | oui |  |

Erreurs fréquentes :

- écrire trois élèves sur la même ligne ;
- inverser le type ;
- écrire `à séparer` ou `ensemble` au lieu de `séparer` / `regrouper` ;
- laisser un prénom vide.


### Cas d’un groupe de plusieurs élèves à séparer

Le système actuel fonctionne par paires.

Si plusieurs élèves doivent tous être séparés les uns des autres, il faut déclarer toutes les paires possibles.

Exemple avec 4 élèves :

```txt
A
B
C
D
```

Pour qu’aucun des 4 élèves ne se retrouve dans la même classe qu’un autre, il faut saisir 6 lignes :

| Type    | Élève 1 | Élève 2 |
| ------- | ------- | ------- |
| séparer | A       | B       |
| séparer | A       | C       |
| séparer | A       | D       |
| séparer | B       | C       |
| séparer | B       | D       |
| séparer | C       | D       |

Formule :

```txt
nombre de paires = n × (n - 1) / 2
```

Exemples :

| Nombre d’élèves à tous séparer | Nombre de lignes à saisir |
| -----------------------------: | ------------------------: |
|                              3 |                         3 |
|                              4 |                         6 |
|                              5 |                        10 |
|                              6 |                        15 |

Avec 4 élèves à séparer et 6 classes cibles, la contrainte est normalement possible, car les 4 élèves peuvent être placés dans 4 classes différentes.

Limite actuelle :

```txt
le système ne sait pas encore exprimer “maximum 2 élèves de ce groupe par classe”.
```

Cette évolution est suivie dans :

```txt
ROADMAP.md
```


## 7. `suivis_ulis_notifies.csv`

Fichier modèle :

- `modeles_a_transmettre/suivis_ulis_notifies.csv`

Fichier complété :

- `data/collecte/suivis_ulis_notifies.csv`

Rôle : signaler les élèves bénéficiant d’un suivi particulier ou d’une notification.

Colonnes :

| Colonne | Obligatoire | Type de valeur | Attendu |
|---|---:|---|---|
| `Nom` | oui | texte | nom de l’élève |
| `Prénom` | oui | texte | prénom de l’élève |
| `Classe actuelle` | recommandé | classe source | classe actuelle |
| `Type suivi` | recommandé | texte contrôlé ou semi-libre | type de suivi |
| `Classe préconisée` | non | classe cible | classe souhaitée si nécessaire |
| `Préconisation` | non | texte libre | précision pédagogique ou organisationnelle |
| `Actif` | recommandé | `oui` / `non` | indique si la ligne est prise en compte |
| `Commentaire` | non | texte libre | précision humaine |

Valeurs fréquentes pour `Type suivi` :

| Valeur | Signification |
|---|---|
| `ULIS` | élève notifié ou suivi ULIS |
| `PAI` | projet d’accueil individualisé |
| `PAP` | plan d’accompagnement personnalisé |
| `PPRE` | programme personnalisé de réussite éducative |
| `AESH` | accompagnement humain notifié ou prévu |

Exemple :

| Nom | Prénom | Classe actuelle | Type suivi | Classe préconisée | Préconisation | Actif | Commentaire |
|---|---|---|---|---|---|---|---|
| VIOLETTE | Vera | 6C | ULIS | 5C | Maintenir un repère stable | oui |  |
| HORIZON | Hana | 6A | PAI |  | Vigilance santé | oui |  |

Règles :

- `Classe préconisée` doit correspondre à une classe cible si elle est renseignée ;
- `Préconisation` est libre ;
- ne pas inscrire d’informations médicales détaillées si elles ne sont pas nécessaires au travail de répartition.

## Colonnes à valeur contrôlée

Récapitulatif des principales colonnes non libres :

| Colonne | Fichier | Valeurs recommandées |
|---|---|---|
| `Actif` | tous fichiers concernés | `oui`, `non` |
| `Type export` | `direction_manifest_imports.csv` | `classe`, `resultats` |
| `Contrainte` | `direction_options_ouvertes.csv` | `dure` |
| `Statut` | `vie_scolaire_mouvements_eleves.csv` | `entrant`, `sortant`, `maintenu` |
| `Type` | `vie_scolaire_separer_regrouper.csv` | `séparer`, `separer`, `regrouper` |
| `Classe cible` | `direction_structure_classes.csv` | nom d’une classe cible |
| `Classe compatible` | `direction_options_ouvertes.csv` | nom d’une classe cible |
| `Classe imposée` | `vie_scolaire_mouvements_eleves.csv` | nom d’une classe cible |
| `Classe interdite` | `vie_scolaire_mouvements_eleves.csv` | nom d’une classe cible |
| `Classe préconisée` | `suivis_ulis_notifies.csv` | nom d’une classe cible |
| `Option` | fichiers d’options | option canonique ou libellé reconnu |

## Ordre conseillé de remplissage

Pour une campagne réelle :

1. remplir `direction_manifest_imports.csv` ;
2. remplir `direction_structure_classes.csv` ;
3. remplir `direction_options_ouvertes.csv` ;
4. remplir `direction_choix_options_eleves.csv` ;
5. remplir `vie_scolaire_mouvements_eleves.csv` ;
6. remplir `vie_scolaire_separer_regrouper.csv` ;
7. remplir `suivis_ulis_notifies.csv`.

Puis lancer :

```bash
python scripts/outils/collecte.py verifier
python scripts/outils/collecte.py convertir --dry-run
python scripts/outils/collecte.py convertir
```

## Contrôle avant conversion

Avant conversion, vérifier particulièrement :

- les noms de classes ;
- les noms d’options ;
- les valeurs `oui` / `non` ;
- les statuts `entrant`, `sortant`, `maintenu` ;
- les types `séparer`, `regrouper` ;
- les élèves présents dans plusieurs lignes contradictoires ;
- les options incompatibles avec les classes ouvertes.

## Ce qui est libre

Sont libres :

- `Commentaire` ;
- `Motif` ;
- `Préconisation`.

Sont semi-libres :

- `Type suivi` ;
- `Barrette`.

Sont contrôlés :

- noms de classes ;
- options ;
- statuts ;
- types de relation ;
- activation ;
- type d’export.
