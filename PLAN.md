# Plan : templates JSON des parseurs de CV

## Contexte
Cartographier **ce que chaque moteur de parsing de CV extrait d'un CV**, sous la forme d'un fichier JSON par parseur, dans un dossier dédié. On ne cherche pas à reproduire les algorithmes (propriétaires) : on décrit la **structure de sortie** de chaque parseur, à partir de sa documentation officielle. Ce travail servira de base aux objectifs suivants (schéma unifié, parseur maison, scoring…).

Ce que reflète un template :
- C'est l'**ensemble maximal** des champs que le parseur *peut* extraire. Sur un CV réel, beaucoup de champs restent vides, selon la mise en page et le contenu.
- C'est la sortie du **moteur de parsing**, pas forcément ce que l'ATS conserve ou affiche. Un ATS (Workday, Taleo…) recopie une partie de ces champs dans ses propres champs.
- Le template est figé à la **version de l'API** consultée, notée dans le fichier.

## Arborescence
```
d:\REPO\ats-cv-diagnostic\
└── parsing_templates/
    ├── README.md                  # but, format, sources, limites, tableau des parseurs
    ├── parsers/                   # 1 fichier par moteur commercial
    │   ├── textkernel.json        # Textkernel Tx v10 (ex-Sovren)
    │   ├── daxtra.json
    │   ├── rchilli.json
    │   ├── affinda.json
    │   └── hireability.json
    └── standards/                 # formats d'échange, pas des parseurs : référence
        ├── json_resume.json
        └── hr_open_standards.json
```

## Format de chaque fichier
Un **JSON Schema (draft 2020-12)** qui reproduit fidèlement la structure de sortie du parseur : mêmes noms de clés, même imbrication.
- En tête : `title`, `description`, et un bloc `x-meta` (éditeur, version de l'API, URL de la documentation, date de consultation, et noms des ATS connus pour l'utiliser, quand l'information est publique et sourcée).
- Pour chaque champ : `type`, `description`, `examples` quand la doc en donne, et `x-category` (une catégorie commune : `contact`, `experience`, `education`, `skills`, `languages`, `certifications`, `summary`, `metadata`…). Cette catégorie préparera le futur schéma unifié.
- Pour chaque champ également : `x-importance`, qui vaut `essential`, `useful` ou `secondary`. Ce marquage servira au futur score de compatibilité ATS.
  - `essential` : nom, email, téléphone, intitulé de poste, employeur, dates d'expérience, diplôme, compétences.
  - `useful` : localisation, résumé, langues, certifications, établissement.
  - `secondary` : le reste (loisirs, références, métadonnées du parseur…).
  - La grille est définie une seule fois dans le README et appliquée de la même façon à tous les parseurs.
- Aucune invention : un champ absent de la doc n'apparaît pas. En cas de doute, le noter dans `description`.

## Étapes
0. Copier ce plan, tel quel, dans `~\ats-cv-diagnostic\PLAN.md` pour en garder la trace dans le projet. Le mettre à jour si le plan évolue.
0. Enregistrer les conventions de code (section « Conventions de code » du lot 2) dans la mémoire du projet, pour les sessions futures.
1. Créer `parsing_templates/` et le `README.md` (convention de format ci-dessus).
2. Pour chaque parseur :
   - lire la doc officielle de l'API (référence de la réponse et exemple de sortie), via l'agent web-fetch ;
   - écrire le schéma ;
   - enregistrer l'exemple de sortie de la doc, quand il existe, dans `parsing_templates/samples/<parser>.sample.json` pour la vérification.
3. Faire de même pour les deux standards de `standards/`. Ceux de JSON Resume et de HR Open Standards existent déjà en JSON Schema : on les reprend tels quels, en ajoutant `x-meta`.
4. Compléter le tableau du README : parseur, version, nombre de champs, date, source.

Ordre proposé : Textkernel, puis Affinda et RChilli (doc publique la plus complète), puis Daxtra et HireAbility (doc plus fermée ; les fichiers pourront rester partiels et marqués comme tels).

## Suivi du lot 1 (2026-12-16)

Fait :
- Templates générés : Textkernel, Daxtra, RChilli, Affinda, HireAbility (vide, `unavailable`), JSON Resume.
- Daxtra et JSON Resume sont identiques à leur schéma officiel (comparaison automatique des chemins).

Écarts par rapport au plan :
- Les JSON sont **générés** depuis `parsing_templates/tools/specs/` (règle DRY), au lieu d'être écrits à la main.
- **Pas de dossier `samples/`** : aucun exemple de sortie officiel exploitable. La vérification se fait contre les schémas officiels quand ils existent.
- Environnement : le `.venv` du projet est créé avec le **Python officiel 3.12**, installé pour le compte utilisateur uniquement (hors PATH). Le Python MSYS2 par défaut ne sait pas installer les bibliothèques compilées.

Reste à faire :
- HR Open Standards (schéma Candidate 4.x à trouver).
- Exemple de sortie HireAbility.
- `known_ats` sourcés.

---

# Lot 2 : outil de scoring de compatibilité ATS

## Principe
Un outil en ligne de commande, en Python, qui prend un CV (PDF ou DOCX) et produit :
- un **score de compatibilité ATS** sur 100 ;
- le détail des problèmes trouvés ;
- des **recommandations** concrètes.

**Choix clé : un diagnostic global, sur tous les parseurs, en deux couches.**
- **Couche 1, diagnostic neutre (par défaut, 100 % local, aucun envoi externe)**
  - Le CV est lu une seule fois de façon neutre : extraction par règles sur le texte brut, dans l'ordre de lecture. On n'utilise pas de LLM ici, car il devinerait trop bien et surestimerait la lisibilité.
  - Le résultat est confronté à **tous** les templates du lot 1.
  - Le diagnostic produit trois choses :
    - les pièges communs à tous les parseurs ;
    - une matrice CV × parseurs (champs retrouvés ou manquants) ;
    - les faiblesses partagées par tous.
  - Si `--ats-url` désigne un ATS identifié, son parseur est mis en avant.
- **Couche 2, diagnostic réel (option `--live`)**
  - Le CV est envoyé aux API des parseurs accessibles. Cibles prévues : Textkernel, Affinda, RChilli. Daxtra et HireAbility seulement si une API est ouverte.
  - Leurs vraies réponses sont comparées champ par champ : trouvé, manquant ou mal classé (par exemple un poste rangé en formation, ou une date inversée).
  - Garde-fous :
    - clés API dans des variables d'environnement, jamais dans le dépôt ;
    - confirmation explicite avant tout envoi, rappel RGPD sur le consentement de la personne ;
    - CGU de chaque API vérifiées avant d'écrire son connecteur.
  - Les réponses réelles servent aussi à **calibrer** les poids de la couche 1.

## Arborescence
```
ats_scorer/
├── __main__.py            # CLI : python -m ats_scorer scan cv.pdf [--ats-url URL] [--format md|json]
├── extract/
│   ├── pdf.py             # texte + blocs positionnés + images + polices (PyMuPDF)
│   └── docx.py            # paragraphes, tableaux, en-têtes/pieds, zones de texte (python-docx)
├── checks/                # 1 module par piège de mise en page → Finding(gravité, message, conseil)
├── fields/
│   ├── sections.py        # découpage en sections via un dictionnaire de titres FR/EN
│   └── extractors.py      # regex et heuristiques : email, tél., URL, dates, postes, diplômes, compétences
├── live/                  # couche 2 : 1 connecteur par API → réponse brute + projection sur le template
│   ├── base.py            # interface commune : parse(file) -> dict conforme au template
│   ├── textkernel.py
│   ├── affinda.py
│   └── rchilli.py
├── compare.py             # comparaison champ par champ : estimation locale vs réponses réelles
├── scoring.py             # calcul des sous-scores et du score global
├── report.py              # rapport Markdown (console) et JSON
└── config/
    ├── weights.json       # tous les poids et pénalités (réglables sans toucher au code)
    ├── section_titles.json
    └── ats_registry.json  # domaine carrières → ATS → moteur de parsing (seulement si sourcé)
```

## Étape 1 : extraction
Extraire le texte comme le ferait un ATS. Conserver aussi les métadonnées de mise en page (position des blocs, images, polices, tableaux), qui servent aux contrôles.

## Étape 2 : contrôles de lisibilité
Chaque contrôle renvoie des constats, classés par gravité :

| Contrôle | Gravité |
|---|---|
| Aucune couche texte (PDF scanné ou image) | critique, score plafonné à 10 |
| Mise en page multi-colonnes (blocs regroupés par position horizontale) | élevée |
| Coordonnées placées dans l'en-tête ou le pied de page | élevée |
| Tableaux et zones de texte (DOCX) | moyenne |
| Titres de section non reconnus | moyenne |
| Caractères mal encodés, ligatures, polices d'icônes (pictos à la place du texte) | moyenne |
| Formats de date non reconnus ou incohérents | moyenne |
| Format de fichier, taille, nombre de pages | faible |

## Étape 3 : remplissage des champs
1. Découper le CV en sections.
2. Extraire les valeurs dans un modèle interne organisé par `x-category`.
3. Projeter ce modèle sur chaque template du lot 1, pour savoir quels champs de chaque parseur seraient remplis.

## Étape 4 : calcul du score

| Sous-score | Calcul | Poids par défaut |
|---|---|---|
| **Lisibilité** | 100 moins les pénalités des constats | 50 % |
| **Complétude, par parseur** | Somme des poids des champs trouvés ÷ somme des poids des champs attendus. Poids : `essential` = 3, `useful` = 2, `secondary` = 1. | 50 % |

- **Score global** : lisibilité × 0,5 + complétude × 0,5, avec les plafonds des constats critiques.
- Si `--ats-url` est fourni et que l'ATS est identifié : on calcule la complétude avec le template de son moteur. Sinon, on utilise la moyenne de tous les parseurs.
- Le rapport précise toujours qu'il s'agit d'une **estimation**.
- Tous les poids sont dans `weights.json`.

## Étape 5 : rapport
Le rapport contient :
- le score global et les sous-scores ;
- les constats, triés par gravité, chacun avec son conseil ;
- les champs essentiels manquants ;
- une complétude par parseur.

Il est disponible en Markdown (console) et en JSON.

## Conventions de code (consignes)
- **DRY** : aucune logique dupliquée.
  - Une seule interface pour les contrôles et pour les connecteurs live.
  - Une seule fonction de projection vers les templates.
  - Les grilles de poids et de titres de section sont lues dans `config/`, jamais recopiées dans le code.
- **Fonctions pures autant que possible.** Les entrées-sorties sont confinées aux bords :
  - lecture du fichier dans `extract/` ;
  - chargement de la config ;
  - appels HTTP dans `live/` ;
  - écriture du rapport.
  - Tout le reste (contrôles, sections, extracteurs, projection, scoring, comparaison, mise en forme du rapport) prend des données et renvoie des données, sans état global : la config est passée en argument.
- **Pas de docstrings** pour le moment.
- **Code en anglais** : noms de fonctions, variables, modules.
- **Commentaires** uniquement sur les lignes non évidentes (regex, heuristiques de colonnes, seuils).

## Calibration
- **CV de test fictif : Alizée Mercator**, une cartographe inventée de toutes pièces, rédigée en français. 
  - Le contenu tient dans une seule source de données, `tests/fixtures/candidate.py` (un dict).
  - Un générateur (`tests/fixtures/build.py`, via `reportlab` et `python-docx`) en produit toutes les variantes : une colonne propre, deux colonnes, tableaux, coordonnées en en-tête, version image, titres exotiques, icônes. Le contenu est identique d'une variante à l'autre, seule la mise en page change, ce qui isole l'effet de chaque piège.
  - Esquisse du contenu :
    - Alizée Mercator, cartographe principale ;
    - coordonnées fictives : `alizee.mercator@example.com`, 12 rue des Girouettes, 00000 Brumeville ;
    - expériences :
      - cartographe principale à l'Institut des Royaumes Nuageux (2003 à aujourd'hui) ;
      - aérostière stagiaire à la Compagnie des Ballons de Brumeville (1992-1997) ;
    - formation : diplôme de cartographie céleste, Académie de Brumeville (1998) ;
    - compétences : lecture des vents, cartographie, pilotage de montgolfière ;
    - langues : français, anglais.
  - Les e-mails sont toujours en `example.com`. Les numéros de téléphone sont pris dans la tranche que l'Arcep réserve à la fiction (06 39 98 xx xx).
- Tests : l'ordre des scores doit être cohérent (le CV propre devant le multi-colonnes, lui-même devant le scanné), et chaque contrôle doit se déclencher sur sa fixture.
- Plus tard, en option : comparer avec les sorties réelles d'une API de parsing (compte d'essai), pour ajuster `weights.json`.

## Suivi du lot 2 (2026-12-16)

Fait :
- Couche 1 complète :
  - extraction PDF et DOCX ;
  - les 8 contrôles ;
  - sections, extraction des champs, comparaison avec les templates ;
  - score, rapport Markdown et JSON ;
  - détection de l'ATS par URL.
- Couche 2, partie comparaison : l'option `--live-response PARSEUR=fichier.json` compare l'estimation locale aux réponses réelles enregistrées d'un parseur, champ par champ.
- CV fictif en 9 variantes ; 42 tests `pytest`, tous verts.

Écarts par rapport au plan :
- **Correspondance champs ↔ templates** : un fichier `config/field_map.json` relie 16 champs « canoniques » du CV (nom, e-mail, poste…) aux chemins exacts de chaque template. La complétude porte sur ces champs, pas sur les centaines de champs secondaires calculés par les parseurs, qu'un CV ne peut pas « contenir ».
- **Pas de connecteurs HTTP vers les API** pour l'instant : le plan impose de vérifier les CGU de chaque API avant d'écrire son connecteur, et il faut des clés API. En attendant, `--live-response` lit une réponse enregistrée.
- Mise à jour (2026-12-18) : conditions d'utilisation de Textkernel lues (Acceptable Use Policy : usage interne, aucun renvoi d'un document en échec, aucune boucle de nouvelles tentatives). Un connecteur Textkernel (`parser_connectors/textkernel_parse.py`) applique ces garde-fous ; identifiants et réponses restent hors dépôt. `field_map.json` accepte une clé `response_root` pour que `--live-response` lise la réponse brute de l'API.
- Mise à jour (2026-12-18) : nouvelle commande `read-response PARSEUR=FICHIER`, qui affiche les valeurs réellement lues par un parseur, champ par champ, sans le CV. Elle a révélé, sur le CV fictif, un poste mal découpé par Textkernel (« stagiaire » / « Aérostière ») que la comparaison oui/non ne voyait pas.
- Mise à jour (2026-12-18) : nouvelle commande `detect-ats URL`, qui identifie l'ATS d'une offre sans analyser de CV.
- **Pas encore de détection des champs « mal classés »** (par exemple un poste rangé en formation) : la comparaison dit seulement trouvé ou manquant.
- Les textes du rapport sont dans `config/messages_fr.json` : le code reste en anglais.

Reste à faire :
- Connecteurs API (Affinda en premier), après vérification des CGU et obtention d'une clé.
- Calibration des poids à partir de réponses réelles.
- Moteurs de parsing des ATS dans `ats_registry.json`, quand une source publique les indique.

## Ordre de réalisation
1. Lot 1 (templates).
2. Extraction et contrôles, avec leurs fixtures.
3. Champs et scoring.
4. Rapport et CLI.
5. Registre des ATS.
6. Couche 2 : connecteurs live, à commencer par Affinda (API d'essai la plus simple), puis `compare.py`.
7. Calibration des poids à partir des réponses réelles.

## Vérification
- Chaque champ porte bien un `x-importance` valide (contrôle dans le script de validation).
- Chaque fichier est un JSON valide et un JSON Schema valide : `python -m jsonschema` ou un petit script avec `Draft202012Validator.check_schema`.
- Chaque `samples/<parser>.sample.json` officiel est validé contre le schéma de son parseur. Si l'exemple passe, le template reflète bien la sortie réelle.
- Relecture du README : chaque fichier cite sa source et sa date.
- Lot 2 :
  - `pytest` sur les fixtures (déclenchement des contrôles et ordre des scores) ;
  - lancement manuel de `python -m ats_scorer scan tests/fixtures/cvs/<cv>.pdf` sur chaque fixture, avec relecture du rapport.
- Couche 2 :
  - tests des connecteurs avec des réponses d'API enregistrées (aucun appel réseau dans `pytest`) ;
  - un essai réel avec `--live` sur un CV synthétique, pour vérifier la projection sur les templates et la comparaison locale/réelle.
