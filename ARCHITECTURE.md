# Architecture du projet

Guide pour un développeur Python qui découvre le dépôt : à quoi sert chaque dossier, comment le code est organisé et comment le faire évoluer.

Pour **installer et utiliser** l'outil, voir le [README](README.md). Pour le **pourquoi** du projet (objectifs, lots, feuille de route), voir [PLAN.md](PLAN.md). Pour le **format** des templates (clés `x-meta`, `x-category`, `x-importance`), voir [parsing_templates/README.md](parsing_templates/README.md).

## Note du développeur

**Transparence : ce projet a été réalisé presque entièrement avec un agent d'IA (Claude Code).** C'est un choix assumé.

### Pourquoi cet outil

Beaucoup d'entreprises font lire les CV par un ATS (logiciel de recrutement) avant qu'un humain ne les voie. Si le logiciel ne reconnaît pas une section, un titre ou une date, le CV peut être écarté automatiquement et finir… dans les oubliettes. Cet outil aide les personnes en recherche d'emploi à repérer ces points faibles (sections non reconnues, mise en page illisible, informations introuvables) et leur propose des pistes pour améliorer la rédaction de leur CV.

Au départ, c'était mon propre besoin : je voulais une réponse rapide, sans grand risque. Je ne vends rien et je ne garantis rien. Et c'est pour ces raisons que je partage mon repository et le code source en public.

### Pourquoi un agent d'IA

Au-delà de l'outil lui-même, je voulais m'entraîner à **faire produire un vrai programme par un agent** : le cadrer à chaque étape, lui imposer une manière de coder et vérifier ce qu'il livre. C'était aussi l'occasion de mettre en pratique ce que j'apprends en prompt engineering et en rédaction de *skills* (consignes réutilisables pour l'agent).

### Comment j'ai procédé

1. **Questions avant le code.** J'ai d'abord demandé à l'agent si l'idée tenait la route, sans écrire une ligne de code.
2. **Un plan validé, découpé en lots.** L'agent proposait un plan, je le discutais ou le corrigeais avant de lancer le travail. Par exemple, c'est moi qui ai choisi un diagnostic commun à tous les parsers plutôt que la simulation d'un seul. Le plan retenu est conservé dans [PLAN.md](PLAN.md), avec le suivi de chaque lot.
3. **Des consignes de code explicites** : principes DRY, fonctions pures, code en anglais, commentaires uniquement pour les lignes non évidentes, tests sur un CV entièrement fictif rédigé en français. 
4. **Relecture et corrections au fil de l'eau.** J'ai testé l'outil sur des CV fictifs et demandé des ajustements, par exemple afficher les sections non reconnues dans le rapport plutôt qu'allonger la liste des titres reconnus.
5. **Des règles durables, rédigées en skills.** Quand une consigne valait pour toute la suite, je l'ai fait écrire sous forme de skill pour que l'agent l'applique sans que j'aie à la répéter. C'est le cas de la règle sur la documentation : écrite pour n'importe quel lecteur, quelle que soit sa machine, avec un document par public (guide utilisateur, architecture, plan).

## En une phrase

Le projet décrit, pour chaque moteur de parsing de CV du marché (Textkernel, Daxtra, RChilli…), **la liste des champs qu'il extrait d'un CV**, sous forme d'un fichier JSON Schema par moteur. Ces fichiers ne sont pas écrits à la main : ils sont **générés par du code Python**.

Ces templates servent de référence au lot 2, l'outil `ats_scorer`, qui note la compatibilité d'un CV avec les ATS (voir [Lot 2 : `ats_scorer`](#lot-2--ats_scorer)).

## Arborescence

```
ats-cv-diagnostic/
├── README.md                   # guide utilisateur : installer, lancer, lire le rapport
├── PLAN.md                     # plan de référence du projet (lots 1 et 2)
├── ARCHITECTURE.md             # ce document
├── requirements.txt            # dépendances d'exécution (pymupdf, python-docx)
├── requirements-dev.txt        # + dépendances de développement (jsonschema, reportlab, pytest)
├── pytest.ini                  # configuration des tests
├── .venv/                      # environnement virtuel Python, créé par chacun (non versionné)
│   ├── Scripts/ (ou bin/)      # exécutables : python, pip, scripts d'activation
│   ├── Lib/ (ou lib/)          # bibliothèques installées par pip (site-packages)
│   └── pyvenv.cfg              # indique quel Python a créé le venv
├── ats_scorer/                 # lot 2 : l'outil de diagnostic (détaillé plus bas)
├── parser_connectors/          # connecteurs vers les vrais parseurs (Textkernel), stdlib seule, avec son README
├── live_responses/             # réponses des vrais parseurs, créé par les connecteurs (non versionné)
├── tests/                      # tests pytest et CV fictifs de test
└── parsing_templates/          # lot 1 : un package Python
    ├── __init__.py
    ├── README.md               # format des templates et tableau des parseurs
    ├── parsers/                # SORTIE générée : moteurs commerciaux
    │   ├── textkernel.json
    │   ├── daxtra.json
    │   ├── rchilli.json
    │   ├── affinda.json
    │   └── hireability.json
    ├── standards/              # SORTIE générée : formats ouverts
    │   └── json_resume.json
    └── tools/                  # le CODE
        ├── __init__.py
        ├── dsl.py              # briques pour décrire un schéma en peu de lignes
        ├── build.py            # génère les JSON à partir des specs
        ├── validate.py         # vérifie les JSON générés
        └── specs/              # SOURCE : une description Python par parseur
            ├── __init__.py
            ├── textkernel.py
            ├── daxtra.py
            ├── rchilli.py
            ├── affinda.py
            ├── hireability.py
            └── json_resume.py
```

## Les dossiers, un par un

### `.venv/` : l'environnement virtuel

Ce n'est pas du code du projet : c'est l'environnement Python isolé dans lequel sont installées les dépendances. Il n'est pas versionné, chacun le crée sur sa machine. Ses exécutables sont dans `Scripts/` sous Windows et dans `bin/` sous macOS ou Linux.

Pour le créer, l'installer et l'activer, voir la partie [Installation du README](README.md#installation-une-seule-fois).

### `parsing_templates/` : le package du lot 1

C'est un **package Python** (il contient un `__init__.py`), ce qui permet de lancer ses outils avec `python -m parsing_templates.tools.<module>` depuis la racine du dépôt. Les imports internes sont relatifs (`from ..dsl import ...`).

Il mélange deux choses bien distinctes :

| Rôle | Dossiers | On les modifie ? |
|---|---|---|
| **Source** (code Python) | `tools/`, `tools/specs/` | Oui |
| **Sortie** (JSON générés) | `parsers/`, `standards/` | **Non**, jamais à la main |

### `parsers/` et `standards/` : les fichiers générés

Chaque fichier est un **JSON Schema (draft 2020-12)** qui reproduit la réponse d'API d'un moteur : mêmes noms de clés, même imbrication. Chaque champ terminal porte en plus deux annotations maison, `x-category` et `x-importance`.

- **`parsers/`** : les **moteurs commerciaux** de parsing de CV, ceux qu'utilisent les ATS (Workday, Taleo…) pour lire un CV.
- **`standards/`** : les **formats d'échange ouverts**. Ce ne sont pas des parseurs : ce sont des structures de CV publiques et normalisées (comme [JSON Resume](https://jsonresume.org/schema)), que personne ne « vend ». On les garde comme **point de comparaison neutre** et comme base possible d'un futur schéma unifié. HR Open Standards devrait y être ajouté.

Ces fichiers sont versionnés pour être lisibles sans lancer de code, mais ils sont **écrasés** à chaque génération.

### `tools/` : le code

Trois modules, avec un rôle chacun :

| Module | Rôle | Entrées / sorties |
|---|---|---|
| `dsl.py` | Petites fonctions qui fabriquent des morceaux de JSON Schema | Fonctions pures, aucune E/S |
| `build.py` | Assemble tous les templates et les écrit sur disque | Écrit `parsers/*.json` et `standards/*.json` |
| `validate.py` | Relit les fichiers et vérifie leur cohérence | Lit les JSON, affiche un rapport, code de sortie 0 ou 1 |

### `tools/specs/` : une description par parseur

Un module par moteur. Chacun expose une seule constante publique, **`TEMPLATE`** : un `dict` Python qui est le JSON Schema complet du moteur. C'est ici qu'on travaille quand un éditeur publie une nouvelle version d'API.

`specs/__init__.py` est vide : il sert seulement à faire de `specs` un package.

## Comment le code est construit

### Le DSL (`dsl.py`)

« DSL » veut dire *Domain-Specific Language* : un petit vocabulaire dédié. Écrire un JSON Schema à la main est verbeux ; un seul champ ressemble à :

```json
"jobTitle": {
  "type": ["string", "null"],
  "x-category": "experience",
  "x-importance": "essential"
}
```

Avec le DSL, la même chose tient en une ligne :

```python
"jobTitle": text("experience", "E")
```

Les briques :

| Fonction | Produit |
|---|---|
| `text`, `integer`, `number`, `boolean` | Un champ terminal typé, avec `x-category` et `x-importance` |
| `undocumented` | Un champ cité par l'éditeur sans structure publiée (pas de `type`) |
| `obj(properties)` | Un objet JSON contenant d'autres champs |
| `array(items)` | Une liste d'éléments |
| `texts(...)` | Raccourci pour une liste de chaînes |
| `meta(...)` | Le bloc `x-meta` (éditeur, version, sources, date, complétude) |
| `template(...)` | L'enveloppe racine du fichier (`$schema`, `$id`, `title`…) |
| `leaves(schema)` | Liste `(chemin, champ)` de tous les champs terminaux, par exemple `.data.contact.emails[]`. Utilisée par `validate.py` et par le lot 2. |

Conventions du DSL :

- L'importance s'écrit en abrégé : `"E"` (essential), `"U"` (useful), `"S"` (secondary). La table `IMPORTANCE` fait la traduction.
- Les catégories autorisées sont dans le tuple `CATEGORIES`.
- Tous les types acceptent `null` (`nullable`), car un parseur renvoie `null` ou omet la clé quand il ne trouve pas l'information.

### Une spec type (`specs/affinda.py`)

Toutes les specs suivent le même plan :

```python
from ..dsl import array, meta, obj, template, text   # 1. les briques

X_META = meta(vendor="Affinda", api_version="...",   # 2. la fiche d'identité
              doc_urls=(...), consulted_on="2026-12-16",
              completeness="partial", notes="...")

def date_range(category, importance):                # 3. des helpers locaux pour
    return obj({...})                                #    les structures répétées

WORK_EXPERIENCE = array(obj({                        # 4. les blocs du schéma
    "jobTitle": text("experience", "E"),
    "organization": text("experience", "E"),
    "dateRange": date_range("experience", "E"),
}))

TEMPLATE = template(                                 # 5. l'assemblage final
    template_id="parsing_templates/parsers/affinda.json",
    title="...", description="...",
    x_meta=X_META,
    properties={"data": obj({... "workExperience": WORK_EXPERIENCE ...})},
)
```

Les helpers locaux (`date_range`, `location`, `person_name`…) existent parce qu'un même motif revient à plusieurs endroits du schéma d'un éditeur (dates de poste et de formation, par exemple). On les paramètre par catégorie et importance pour que le même motif soit `essential` dans une expérience et `useful` dans une formation.

`hireability.py` est le cas limite : aucune documentation publique, donc un `TEMPLATE` sans aucun champ et `completeness="unavailable"`.

### La génération (`build.py`)

Le dictionnaire `TEMPLATES` associe un chemin de sortie à chaque `TEMPLATE` :

```python
TEMPLATES = {
    "parsers/textkernel.json": textkernel.TEMPLATE,
    ...
    "standards/json_resume.json": json_resume.TEMPLATE,
}
```

`render()` transforme un `dict` en texte JSON (indentation 2, UTF-8, retour à la ligne final). `write_all()` écrit chaque fichier. C'est la seule fonction du projet qui écrit sur disque.

### La validation (`validate.py`)

Pour chaque fichier de `TEMPLATES`, elle vérifie :

1. que c'est un **JSON Schema valide** (`Draft202012Validator.check_schema`) ;
2. que `x-meta` contient toutes les clés attendues, avec une `completeness` autorisée ;
3. que **chaque champ terminal** a une `x-category` et une `x-importance` valides (la fonction récursive `leaves()` de `dsl.py`, partagée avec le lot 2, parcourt l'arbre `properties` / `items`) ;
4. que le fichier sur disque est **identique** à ce que produirait `build` : si quelqu'un a modifié un JSON à la main, ou oublié de régénérer, la validation échoue.

Elle affiche un compte des champs par niveau d'importance et renvoie le code 1 en cas d'erreur, ce qui la rend utilisable en CI.

### Flux complet

```
tools/specs/*.py ──(utilisent)──▶ tools/dsl.py
       │
       ▼  TEMPLATE (dict)
tools/build.py ──(écrit)──▶ parsers/*.json, standards/*.json
                                      │
                                      ▼  (relit)
                            tools/validate.py ──▶ OK / FAIL
```

## Commandes

À lancer **depuis la racine du dépôt** (sinon `python -m parsing_templates...` ne trouve pas le package) :

```bash
.venv/Scripts/python.exe -m parsing_templates.tools.build      # régénère les JSON
.venv/Scripts/python.exe -m parsing_templates.tools.validate   # vérifie tout
```

Les commandes de ce document sont écrites pour Windows. Sous macOS ou Linux, remplacez `.venv/Scripts/python.exe` par `.venv/bin/python` (voir le [README](README.md#5-activer-lenvironnement-facultatif)).

## Tâches courantes

**Modifier un champ d'un parseur existant**
1. Éditer `parsing_templates/tools/specs/<parseur>.py`.
2. Lancer `build`, puis `validate`.
3. Mettre à jour `consulted_on` dans `X_META` si la doc a été relue, et le tableau de `parsing_templates/README.md` si le nombre de champs change.

**Ajouter un parseur**
1. Créer `tools/specs/<parseur>.py` sur le modèle ci-dessus, avec une constante `TEMPLATE`.
2. L'importer dans `tools/build.py` et l'ajouter au dictionnaire `TEMPLATES` (`validate.py` le prendra en compte automatiquement).
3. Lancer `build` et `validate`.
4. Ajouter une ligne au tableau de `parsing_templates/README.md`.

**Ajouter une catégorie ou un niveau d'importance**
Modifier `CATEGORIES` ou `IMPORTANCE` dans `dsl.py` : `validate.py` lit ces mêmes constantes, il n'y a rien d'autre à changer. Penser à mettre à jour la grille du README.

## Conventions de code

- **DRY** : une information n'est écrite qu'à un endroit. Les JSON sont générés plutôt que recopiés ; les catégories et niveaux sont définis une seule fois dans `dsl.py` et réutilisés par `validate.py`.
- **Fonctions pures** : `dsl.py` et les specs ne font que construire des `dict`. Les entrées-sorties sont limitées à `write_all()` (écriture) et `main()` de `validate.py` (lecture, affichage). Dans `ats_scorer`, elles sont limitées à `extract/`, `config_loader.py`, `live/recorded.py` et `__main__.py` ; tout le reste reçoit des données et renvoie des données.
- **Pas de docstrings** pour l'instant ; des commentaires seulement sur les lignes non évidentes.
- **Code en anglais** (noms, commentaires), documentation en français.
- **Rien d'inventé** dans les specs : un champ absent de la documentation de l'éditeur n'est pas ajouté ; un doute se note dans la `description` ou dans `notes`.

## Lot 2 : `ats_scorer`

Un outil en ligne de commande qui lit un CV (PDF ou DOCX) avec son propre lecteur (règles simples, pas d'IA), puis produit un score sur 100, la liste des problèmes de mise en page et des conseils. Le package ne fait aucun appel réseau : aucun CV n'est envoyé à l'extérieur. Seuls les connecteurs de `parser_connectors/`, lancés à la main, envoient un CV à l'API d'un éditeur (voir « Les connecteurs » plus bas).

### Une estimation, pas une simulation des parseurs

Le code ne contient aucun parseur d'éditeur et n'imite pas leurs algorithmes, qui sont fermés. L'explication pour l'utilisateur est dans le [README](README.md#ce-que-loutil-fait-et-ne-fait-pas). Côté code, la frontière est la suivante :

| Ce qui vient des éditeurs (public) | Ce qui est propre au projet |
|---|---|
| La liste des champs de chaque parseur : templates du lot 1 (`parsing_templates/`) | La lecture du fichier (`extract/`), le découpage en sections et l'extraction des champs (`fields/`) |
| | Les contrôles de mise en page (`checks/`) |
| | Le lien entre nos 16 champs canoniques et les chemins de chaque template (`config/field_map.json`) |
| | Les poids et le score (`scoring.py`, `config/weights.json`) |

`projection.py` fait le pont : il prend les champs que **notre** lecteur a trouvés et regarde lesquels chaque template prévoit. La « complétude par parseur » est donc une projection de notre lecture, pas une sortie de parseur. La seule donnée réelle possible est une réponse de parseur fournie avec `--live-response` (`live/`, `compare.py`). Tout nouveau texte du rapport ou de la doc doit garder cette distinction : écrire « estimé », « pourrait remplir », jamais « le parseur a trouvé ».

### Utilisation

Commandes, options et lecture du rapport : voir le [README](README.md#utilisation).

### Arborescence

```
ats_scorer/
├── __main__.py           # ligne de commande : scan, read-response, detect-ats (seul endroit qui affiche)
├── pipeline.py           # analyze() : enchaîne toutes les étapes, renvoie un dict
├── models.py             # Line, Document, Sections, Finding (dataclasses figées)
├── config_loader.py      # lit config/*.json et les templates du lot 1
├── extract/              # E/S : lecture du fichier
│   ├── pdf.py            # PyMuPDF : lignes avec position, taille, gras, tableaux, images
│   └── docx.py           # python-docx : corps, tableaux, en-têtes/pieds, zones de texte, colonnes
├── fields/
│   ├── text.py           # normalisation, regex e-mail / téléphone / URL
│   ├── dates.py          # reconnaissance des formats de date
│   ├── sections.py       # découpage en sections (titres connus / inconnus)
│   └── extractors.py     # quels champs canoniques le CV contient
├── checks/               # 1 module par contrôle, même interface check(document, sections, config)
├── projection.py         # champs trouvés → complétude par parseur (via les templates)
├── scoring.py            # lisibilité, complétude, score global
├── ats.py                # URL → ATS
├── compare.py            # estimation locale vs réponses réelles
├── live/
│   ├── project.py        # champs remplis et valeurs lues dans une réponse de parseur (unwrap, read_response)
│   └── recorded.py       # E/S : lecture des réponses enregistrées
├── report.py             # rendu Markdown et JSON
└── config/               # tous les réglages et textes, modifiables sans toucher au code
    ├── weights.json      # poids, pénalités, seuils
    ├── section_titles.json
    ├── keywords.json     # diplômes, écoles, mois, « présent »…
    ├── field_map.json    # champ canonique → chemins dans chaque template ; response_root si besoin
    ├── ats_registry.json # domaine → ATS (→ moteur, si sourcé)
    └── messages_fr.json  # textes du rapport
```

### Le déroulé d'une analyse (`pipeline.analyze`)

```
fichier ──extract──▶ Document (lignes + infos de mise en page)
                         │
                         ├─ reading_lines : on garde le corps et les tableaux,
                         │  on écarte en-têtes, pieds de page et zones de texte
                         ▼
                  split_sections ──▶ Sections (bloc contact, sections nommées, titres inconnus)
                         │
         ┌───────────────┴────────────────┐
         ▼                                ▼
   run_checks ──▶ Findings          extract_fields ──▶ champs canoniques trouvés
         │                                │
         ▼                                ▼
   lisibilité = 100 − pénalités     complétude par parseur (field_map + templates)
         └───────────────┬────────────────┘
                         ▼
               score global (+ plafond si problème critique) ──▶ rapport
```

### Les deux notions clés

- **Les champs canoniques** : 16 informations qu'on cherche dans tout CV (nom, e-mail, téléphone, intitulé de poste, employeur, dates, diplôme, compétences…). `config/field_map.json` dit, pour chaque parseur, dans quels champs de son template chacune est rangée. Le poids d'un champ canonique est la plus forte `x-importance` de ces champs : 3 pour essentiel, 2 pour utile, 1 pour secondaire. Quand l'API d'un parseur range le CV analysé dans une enveloppe, la clé `response_root` indique où (`Value.ResumeData` pour Textkernel) ; `live/project.py:unwrap` l'ouvre, ce qui permet de passer à `--live-response` la réponse brute ou déjà réduite.
- **La complétude** d'un parseur : la somme des poids des champs canoniques retrouvés, divisée par la somme des poids de ceux que ce parseur sait extraire. Comme tous les parseurs documentés savent extraire les 16 champs, la complétude locale est aujourd'hui la même pour tous. Seules les réponses réelles (`--live-response`) les départagent.

### Les trois commandes

`__main__.py` associe chaque sous-commande à une fonction qui renvoie le texte à afficher (dictionnaire `COMMANDS`). Le mode d'emploi est dans le [README](README.md#utilisation).

| Commande | Ce qu'elle appelle | Entrée |
|---|---|---|
| `scan` | `pipeline.analyze`, puis `report.to_markdown` ; avec `--live-response`, `compare.py` ajoute la comparaison oui/non | un CV |
| `read-response` | `live/project.read_response` (valeurs lues, champ par champ, via `field_map.json` et `unwrap`), puis `report.response_to_markdown` | la réponse JSON d'un parseur |
| `detect-ats` | `ats.detect_ats` (domaine de l'URL comparé à `ats_registry.json`), puis `report.detection_to_markdown` | une URL |

Les trois commandes acceptent `--format json`, qui renvoie le dict brut.

### Les connecteurs (`parser_connectors/`)

Un connecteur envoie un CV à l'API d'un éditeur et enregistre la réponse brute dans `live_responses/`. Il ne fait pas partie du package `ats_scorer` : c'est un script autonome, en bibliothèque standard seule, qu'on lance à la main. Le reste de l'outil ne fait jamais d'appel réseau. Règles pour tout connecteur, actuel ou futur :

- **Lire les conditions d'utilisation de l'éditeur avant d'écrire le code**, et les traduire en garde-fous (voir le tableau de `parser_connectors/README.md` pour Textkernel).
- **Un seul appel par lancement**, sans jamais de nouvelle tentative automatique.
- **Un registre des envois** (`live_responses/submissions.json`, indexé par l'empreinte SHA-256 du fichier) pour refuser de renvoyer un document.
- **Identifiants fournis par l'utilisateur** avec `--credentials`, sans chemin par défaut. Ils ne sont jamais affichés, ni repris dans un message d'erreur.
- **Fonctions pures** pour lire les identifiants, construire la requête et juger la réponse. Les entrées-sorties (fichiers, réseau) restent dans `main()` et `send_once()`.
- Si l'API range le CV dans une enveloppe, renseigner `response_root` dans `field_map.json` pour que `read-response` et `--live-response` lisent la réponse brute.

### Les contrôles (`checks/`)

| Module | Gravité | Ce qu'il détecte |
|---|---|---|
| `no_text_layer` | critique | PDF scanné ou image : presque aucun texte extrait |
| `multi_column` | élevée | Colonnes : en PDF, deux groupes de lignes côte à côte séparés par une gouttière ; en DOCX, une section à plusieurs colonnes |
| `contact_in_header_footer` | élevée | E-mail, téléphone ou site dans un en-tête, un pied de page ou une zone de texte |
| `tables_and_text_boxes` | moyenne | Tableaux, zones de texte |
| `unknown_section_titles` | moyenne | Titres non reconnus, ou sections Expérience / Formation / Compétences absentes |
| `encoding_and_icons` | moyenne | Icônes (police d'icônes), ligatures, caractères non décodables |
| `date_formats` | moyenne | Trop de formats de date différents, ou format ambigu (`'03`) |
| `file_properties` | faible | Format autre que PDF ou DOCX, trop de pages, fichier trop lourd |

Chaque contrôle renvoie zéro ou un `Finding(check, severity, params)`. `params` contient des valeurs brutes (nombres, listes de codes). C'est `report.py` qui les met en phrases avec `messages_fr.json`.

### Tests

```bash
.venv/Scripts/python.exe -m pytest              # 42 tests
.venv/Scripts/python.exe -m tests.fixtures.build   # régénère les CV de test dans tests/fixtures/cvs/
```

- `tests/fixtures/candidate.py` : le contenu du CV fictif, écrit une seule fois.
- `tests/fixtures/build.py` : en tire 9 variantes, au contenu identique et à la mise en page différente : propre (PDF et DOCX), deux colonnes, titres exotiques, dates désordonnées, scan, tableaux, coordonnées dans l'en-tête, icônes.
- `test_diagnosis.py` vérifie le comportement de bout en bout : chaque piège déclenche son contrôle, et le CV propre obtient le meilleur score. `test_units.py` teste les briques une à une.

### Tâches courantes

- **Ajouter un contrôle** :
  1. créer `checks/<nom>.py` avec `CHECK_ID`, `SEVERITY` et `check()` ;
  2. l'ajouter au tuple `CHECKS` de `checks/__init__.py` ;
  3. ajouter son message et son conseil dans `messages_fr.json` ;
  4. ajouter une variante dans `tests/fixtures/build.py` et un cas dans `test_each_trap_triggers_its_check`.
- **Reconnaître un nouveau titre de section** : l'ajouter dans `section_titles.json`.
- **Changer les poids du score** : `weights.json`.
- **Ajouter un ATS** : une entrée dans `ats_registry.json`. Le champ `engine` reste `null` tant qu'aucune source publique ne l'établit.

### Ce qui n'est pas encore fait

Voir la partie « Suivi du lot 2 » de [PLAN.md](PLAN.md).
