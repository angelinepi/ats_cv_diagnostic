# Parsing templates

Un fichier par moteur de parsing de CV. Chaque fichier décrit **la structure de sortie** du moteur : les champs qu'il renvoie après avoir lu un CV, avec les mêmes noms de clés et la même imbrication que sa réponse d'API.

## Ce que reflète un template

- **L'ensemble maximal** des champs que le moteur *peut* extraire. Sur un CV réel, beaucoup restent vides.
- **La sortie du moteur**, pas forcément ce que l'ATS conserve : un ATS (Workday, Taleo…) ne recopie qu'une partie de ces champs dans ses fiches candidat.
- **Une photo datée** de la version d'API consultée, indiquée dans `x-meta`.
- **Rien d'inventé** : un champ absent de la documentation n'apparaît pas. Une incertitude est signalée dans `description`.

## Dossiers

| Dossier | Contenu |
|---|---|
| `parsers/` | Moteurs commerciaux de parsing (fichiers **générés**) |
| `standards/` | Formats d'échange ouverts (pas des parseurs), gardés comme référence (fichiers **générés**) |
| `tools/specs/` | Source des templates : une définition Python compacte par parseur |
| `tools/` | `dsl.py` (briques communes), `build.py` (génération), `validate.py` (vérification) |

Les fichiers JSON ne se modifient pas à la main : on modifie `tools/specs/<parseur>.py`, puis on régénère.

```
python -m parsing_templates.tools.build      # régénère parsers/ et standards/
python -m parsing_templates.tools.validate   # vérifie schéma, x-meta, x-category, x-importance, synchronisation
```

À lancer depuis la racine du dépôt, avec l'environnement `.venv` (dépendances dans `requirements-dev.txt`).

## Format

Chaque fichier est un **JSON Schema (draft 2020-12)**.

En tête, un bloc `x-meta` :

| Clé | Contenu |
|---|---|
| `vendor` | Éditeur |
| `api_version` | Version de l'API décrite |
| `doc_urls` | Pages de documentation utilisées |
| `consulted_on` | Date de consultation (AAAA-MM-JJ) |
| `known_ats` | ATS connus pour utiliser ce moteur, seulement si la source est publique (sinon liste vide) |
| `completeness` | `complete`, `partial` (documentation incomplète, types déduits d'exemples) ou `unavailable` (aucune documentation publique) |
| `notes` | Écarts, limites et choix de modélisation |

Sur chaque champ terminal (valeur lue dans le CV) :

| Clé | Contenu |
|---|---|
| `type`, `description` | Standard JSON Schema. Tous les types acceptent `null` : un champ non trouvé est vide ou absent. |
| `x-category` | Catégorie commune à tous les parseurs (voir ci-dessous) |
| `x-importance` | `essential`, `useful` ou `secondary` (voir ci-dessous) |

### Catégories (`x-category`)

`contact`, `summary`, `experience`, `education`, `skills`, `languages`, `certifications`, `other`, `metadata`.

### Grille d'importance (`x-importance`)

Elle sert au futur score de compatibilité ATS. Poids : `essential` = 3, `useful` = 2, `secondary` = 1.

| Niveau | Champs |
|---|---|
| `essential` | Nom, email, téléphone, intitulé de poste, employeur, dates d'expérience, diplôme, compétences |
| `useful` | Localisation / adresse, résumé, langues, certifications, établissement de formation, dates de formation, description de poste |
| `secondary` | Tout le reste : loisirs, références, liens, métadonnées du parseur, champs dérivés (scores, taxonomies, durées calculées) |

La grille s'applique de la même façon à tous les parseurs : un même type d'information a toujours la même importance, quel que soit le nom du champ.

Un champ que l'éditeur cite sans en publier la structure n'a pas de `type` : sa `description` le signale.

## Parseurs

| Fichier | Moteur | Version | Complétude | Champs (E / U / S) | Consulté le | Vérification |
|---|---|---|---|---|---|---|
| `parsers/textkernel.json` | Textkernel (ex-Sovren) | Tx Platform v10 | complete | 278 (16 / 19 / 243) | 2026-12-16 | Relu sur la référence d'API v10 |
| `parsers/daxtra.json` | Daxtra CVX | Schéma DaxJson 2.0.40 | complete | 278 (13 / 14 / 251) | 2026-12-16 | **Identique** au schéma JSON officiel (comparaison automatique des chemins) |
| `parsers/rchilli.json` | RChilli | 8.0.0 | partial | 185 (12 / 17 / 156) | 2026-12-16 | Types déduits de l'exemple 8.0 ; doc de 2019 |
| `parsers/affinda.json` | Affinda NextGen | schemaVersion 1.0 (API v3) | partial | 79 (11 / 11 / 57) | 2026-12-16 | Types déduits de l'exemple ; plusieurs structures non documentées |
| `parsers/hireability.json` | HireAbility ALEX | inconnue | unavailable | 0 | 2026-12-16 | Aucune doc publique : à remplir depuis un exemple officiel |
| `standards/json_resume.json` | JSON Resume | master | complete | 74 (9 / 14 / 51) | 2026-12-16 | **Identique** au schéma officiel (comparaison automatique des chemins) |

E / U / S = essential / useful / secondary.

## Limites connues

- **Aucun exemple de sortie officiel exploitable** n'a pu être récupéré : celui de Textkernel n'a que des valeurs fictives, celui de RChilli renvoie une erreur 404, et ceux d'Affinda ne sont pas téléchargeables. La validation « exemple officiel contre template » est donc remplacée, quand c'est possible, par la comparaison avec le schéma officiel (Daxtra, JSON Resume).
- **HR Open Standards** n'est pas encore couvert : le schéma Candidate 4.x n'est pas facilement accessible en ligne.
- Les **ATS connus** (`known_ats`) restent vides : aucune source publique fiable n'a été retenue à ce stade.
