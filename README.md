# ats-cv-diagnostic

Découvrez si votre CV sera correctement lu par les modèles de parsing des différents ATS.

ats-cv-diagnostic, un programme informatique qui diagnostique un CV (PDF ou DOCX) : il estime dans quelle mesure les logiciels de recrutement (les **ATS** : Workday, Taleo, Greenhouse…) sauront le lire, signale les problèmes de mise en page et donne un conseil pour chacun.

Le diagnostic se fait **entièrement sur votre machine** : les commandes de l'outil (`scan`, `read-response`, `detect-ats`) n'envoient aucun CV à l'extérieur. Seule exception, facultative : le script `parser_connectors/textkernel_parse.py` envoie le CV que vous lui donnez au parseur Textkernel, uniquement quand vous le lancez vous-même (voir [Comparer avec un vrai parseur](#comparer-avec-un-vrai-parseur-facultatif)).

> Le score est une **estimation**, pas le résultat réel d'un parseur : voir [Ce que l'outil fait (et ne fait pas)](#ce-que-loutil-fait-et-ne-fait-pas).

Pour aller plus loin : [ARCHITECTURE.md](ARCHITECTURE.md) explique l'organisation du code, et [PLAN.md](PLAN.md) les objectifs et l'avancement du projet.

## Installation (une seule fois)

Le projet s'installe dans son propre **environnement virtuel**, le dossier `.venv`. C'est un Python isolé, propre au projet : les bibliothèques qu'on y installe ne touchent ni vos autres projets ni le reste de la machine. Il n'est pas fourni avec le projet : chacun le crée chez soi, et on peut le supprimer et le recréer à tout moment.

S'il existe déjà, passez directement à [Utilisation](#utilisation).

### 1. Prérequis : Python 3.12 ou plus récent

De préférence une installation **standard** :

| Système | Installation conseillée |
|---|---|
| Windows | Le Python officiel de [python.org](https://www.python.org/downloads/), ou `winget install Python.Python.3.12` |
| macOS | Le Python officiel de python.org, ou Homebrew (`brew install python@3.12`) |
| Linux | Le Python de la distribution (paquet `python3`, plus `python3-venv` sur Debian/Ubuntu) |

Les gestionnaires comme `uv`, `pyenv` ou conda conviennent aussi.

### 2. Vérifier quel Python vous utilisez

Plusieurs Python peuvent cohabiter sur une même machine. Pour savoir lequel répond à la commande `python` :

```bash
python --version
python -c "import sys; print(sys.executable)"
```

Si ce n'est pas le bon, utilisez son lanceur (`py -3.12` sous Windows, `python3.12` sous macOS ou Linux) ou son chemin complet à la place de `python` dans l'étape suivante.

### 3. Créer l'environnement

Dans un terminal ouvert à la racine du projet :

```bash
python -m venv .venv
```

### 4. Installer les dépendances

Avec le Python **de l'environnement** :

| Système | Commande |
|---|---|
| Windows | `.venv\Scripts\python.exe -m pip install -r requirements-dev.txt` |
| macOS / Linux | `.venv/bin/python -m pip install -r requirements-dev.txt` |

> **Si l'installation échoue avec une erreur de compilation.** Certaines installations de Python, comme celles de MSYS2 ou Cygwin sous Windows, ne peuvent pas utiliser les bibliothèques déjà compilées publiées sur PyPI. `pip` essaie alors de les compiler lui-même et échoue souvent (c'est le cas de PyMuPDF, qui sert à lire les PDF). Supprimez le dossier `.venv` et recréez-le avec un Python standard (étape 1).

### 5. Activer l'environnement (facultatif)

Une fois l'environnement **activé**, la commande `python` du terminal désigne celui du projet, jusqu'à la fermeture du terminal :

| Terminal | Commande d'activation |
|---|---|
| PowerShell (Windows) | `.venv\Scripts\Activate.ps1` |
| Invite de commandes (Windows) | `.venv\Scripts\activate.bat` |
| Git Bash (Windows) | `source .venv/Scripts/activate` |
| macOS / Linux | `source .venv/bin/activate` |

Sans activation, appelez directement le Python de l'environnement : `.venv\Scripts\python.exe` sous Windows, `.venv/bin/python` sous macOS ou Linux. C'est ce que font les exemples ci-dessous.

## Utilisation

### 1. Ouvrir un terminal

Dans VS Code : menu **Terminal → Nouveau terminal**. Il s'ouvre normalement dans le dossier du projet.

### 2. Lancer l'analyse

Dans **PowerShell**, le terminal par défaut de VS Code sous Windows :

```powershell
.venv\Scripts\python.exe -m ats_scorer scan tests\fixtures\cvs\clean.pdf
```

Dans **Git Bash**, la même commande s'écrit avec des `/` :

```bash
.venv/Scripts/python.exe -m ats_scorer scan tests/fixtures/cvs/clean.pdf
```

Sous **macOS ou Linux** :

```bash
.venv/bin/python -m ats_scorer scan tests/fixtures/cvs/clean.pdf
```

Les exemples suivants sont écrits pour PowerShell. Sous macOS ou Linux, remplacez `.venv\Scripts\python.exe` par `.venv/bin/python`, et les `\` des chemins par des `/`.

Le rapport s'affiche dans le terminal.

### 3. Analyser votre propre CV

Donnez le chemin du fichier, entre guillemets s'il contient des espaces :

```powershell
.venv\Scripts\python.exe -m ats_scorer scan "C:\chemin\vers\mon_cv.pdf"
```

Formats acceptés : **PDF** et **DOCX**.

### Options

| Option | Effet | Exemple |
|---|---|---|
| `--ats-url URL` | Détecte l'ATS de l'entreprise à partir de l'adresse de sa page carrières | `--ats-url https://acme.wd3.myworkdayjobs.com/careers` |
| `--format json` | Donne le résultat brut en JSON au lieu du rapport lisible | `--format json` |
| `--live-response PARSEUR=FICHIER` | Compare l'estimation à la réponse réelle d'un parseur, enregistrée telle que l'API l'a renvoyée dans un fichier JSON. Option répétable. | `--live-response affinda=reponse.json` |

Pour **enregistrer le rapport** dans un fichier, ajoutez `> rapport.md` à la fin de la commande. Dans VS Code, ouvrez ensuite `rapport.md`, puis clic droit → **Ouvrir l'aperçu** pour l'afficher mis en forme.

### Identifier l'ATS d'une entreprise, sans CV

Pour savoir quel ATS se cache derrière une offre, donnez l'adresse de sa page carrières ou de son formulaire de candidature :

```powershell
.venv\Scripts\python.exe -m ats_scorer detect-ats https://acme.wd3.myworkdayjobs.com/careers
```

La réponse donne l'ATS reconnu (Workday, Taleo, Greenhouse…) et son moteur de parsing quand il est documenté publiquement. Si l'adresse n'est pas reconnue, c'est souvent un formulaire simple ou un site carrière maison : le CV y est peut-être lu par une personne plutôt que par un logiciel. L'option `--format json` est disponible.

### Comparer avec un vrai parseur (facultatif)

Le score de l'outil est une estimation. Pour savoir ce qu'un vrai parseur lit dans votre CV, il faut lui envoyer le CV puis exploiter sa réponse. Cela demande un compte chez l'éditeur, par exemple un compte d'essai Textkernel.

**1. Obtenir la réponse du parseur.** Pour Textkernel, le script `parser_connectors/textkernel_parse.py` envoie le CV une seule fois, en respectant les règles d'utilisation de l'éditeur, et enregistre la réponse dans `live_responses/`. Aucun identifiant n'est fourni avec le projet : vous indiquez le vôtre avec `--credentials`, qui pointe vers un fichier gardé en dehors du projet. Format de ce fichier et règles de l'éditeur : voir [parser_connectors/README.md](parser_connectors/README.md).

```powershell
.venv\Scripts\python.exe parser_connectors\textkernel_parse.py "C:\chemin\vers\mon_cv.pdf" --credentials "C:\chemin\vers\mes_identifiants.ini"
```

**2. Lire la réponse en clair** avec `read-response`. Le CV n'est pas nécessaire :

```powershell
.venv\Scripts\python.exe -m ats_scorer read-response textkernel=live_responses\mon_cv.textkernel.json
```

Pour chacune des 16 informations clés, le rapport montre **ce que le parseur a réellement lu** : « non trouvé » si la case est vide, « non prévu » si ce parseur ne la propose pas. Il indique aussi combien de cases sont remplies et quels champs essentiels manquent. C'est là qu'on repère un champ mal classé, par exemple un intitulé de poste lu comme nom d'employeur.

**3. Comparer avec l'estimation** en ajoutant `--live-response` à l'analyse du CV :

```powershell
.venv\Scripts\python.exe -m ats_scorer scan "C:\chemin\vers\mon_cv.pdf" --live-response textkernel=live_responses\mon_cv.textkernel.json
```

Le rapport se termine alors par un tableau « accord / désaccord », champ par champ. Il dit si une case est remplie, pas ce qu'elle contient : pour les valeurs, utilisez `read-response`.

Le nom du parseur s'écrit `textkernel`, `daxtra`, `rchilli` ou `affinda`. Les deux commandes acceptent aussi une réponse obtenue autrement, tant que c'est le JSON renvoyé par l'API. Ces réponses contiennent les données de votre CV : **ne les publiez pas** (le dossier `live_responses/` est exclu de git).

## Essayer avec les CV fictifs

Des CV de test sont fournis dans `tests/fixtures/cvs/`. Ce sont des CV **entièrement fictifs** : celui de Alizée Mercator, une cartographe inventée, avec une adresse e-mail en `example.com` et un numéro de téléphone réservé à la fiction. Toutes les versions ont le **même contenu**. Seule la mise en page change, ce qui permet de voir l'effet de chaque piège.

| Fichier | Mise en page | Score attendu | Ce que montre le rapport |
|---|---|---|---|
| `clean.pdf` | Propre, une colonne | 99 | Aucun problème |
| `clean.docx` | Propre, une colonne (Word) | 99 | Aucun problème |
| `messy_dates.pdf` | Dates dans des formats variés | 94 | Formats de date |
| `icons.docx` | Icônes devant les coordonnées | 94 | Caractères spéciaux |
| `tables.docx` | Expériences dans un tableau | 87 | Tableau ; l'employeur n'est plus lu |
| `header_contact.docx` | E-mail et téléphone dans l'en-tête | 81 | Coordonnées non lues |
| `two_columns.pdf` | Deux colonnes | 75 | Colonnes ; les postes et leurs dates ne sont plus lus |
| `exotic_titles.pdf` | Titres de section inhabituels | 59 | Titres non reconnus |
| `image_only.pdf` | Scan, sans texte | 10 | Aucun texte lisible ; score plafonné |

Ouvrez les fichiers pour voir à quoi ils ressemblent, puis comparez les rapports en changeant le nom du fichier dans la commande.

Le test le plus parlant reste un CV que vous créez vous-même, par exemple une version du CV de Alizée Mercator faite dans Word et exportée en PDF : il n'est pas fabriqué par le même outil que les CV de test.

Si ces fichiers ont disparu, régénérez-les :

```powershell
.venv\Scripts\python.exe -m tests.fixtures.build
```

## Ce que l'outil fait (et ne fait pas)

Les parseurs de CV utilisés par les ATS (Textkernel, Daxtra, RChilli, Affinda…) sont des logiciels commerciaux fermés. **L'outil ne les contient pas et ne reproduit pas leurs algorithmes**, qui restent secrets. Il s'appuie seulement sur deux choses publiques :

1. **Le format de leurs résultats.** Chaque éditeur publie la liste des champs qu'il remplit quand il lit un CV (nom, e-mail, intitulé de poste, dates…), pour que ses clients sachent les exploiter. Le projet a recopié ces listes de champs, et rien d'autre.
2. **Les pièges de mise en page connus.** Scan sans texte, colonnes, tableaux, coordonnées dans l'en-tête, titres inhabituels, icônes, dates hétérogènes : ces problèmes gênent la lecture de n'importe quel logiciel.

L'outil lit donc le CV avec **son propre lecteur**, repère ces pièges, retrouve lui-même les informations clés, puis regarde quels champs de chaque parseur elles permettraient de remplir. Le résultat signifie : « si un parseur lit ce CV aussi bien que l'outil, voici ce qu'il pourra en tirer ». Un vrai parseur peut faire mieux, ou moins bien.

Seul un envoi du CV au parseur lui-même donne son résultat exact. Si vous disposez d'une réponse réelle (par exemple via un compte d'essai chez un éditeur), l'option `--live-response` la compare à l'estimation, champ par champ.

## Lire le rapport

| Partie | Signification |
|---|---|
| **Score global** (sur 100) | Moitié lisibilité, moitié complétude. Plafonné à 10 en cas de problème critique, comme un scan sans texte. |
| **Lisibilité** | 100 moins des pénalités : critique −60, élevée −20, moyenne −10, faible −5. |
| **Complétude** | Part des informations clés retrouvées dans le CV (nom, e-mail, téléphone, poste, employeur, dates, diplôme, compétences…), pondérées par leur importance. |
| **Problèmes détectés** | Chaque problème de mise en page, avec sa gravité et un conseil. |
| **Sections non reconnues** | Chaque titre de section que l'outil n'a pas su classer, avec le nombre de lignes ignorées et le début de leur contenu. C'est ce qu'un ATS risque de perdre. |
| **Champs essentiels non retrouvés** | Les informations importantes que l'outil n'a pas réussi à lire. |
| **Complétude estimée par parseur** | La complétude estimée pour chaque moteur de parsing du marché (Textkernel, Daxtra, RChilli, Affinda), d'après les champs qu'il prévoit. |
| **Faiblesses communes** | Les informations manquantes pour tous les parseurs. |
| **Champs que chaque parseur pourrait remplir** | Le détail de l'estimation, information par information. « — » signifie que le parseur ne prévoit pas ce champ. |

Tant qu'aucune réponse réelle de parseur n'est fournie (`--live-response`), la complétude est la même pour tous les parseurs : ils savent tous extraire ces informations. Seules leurs vraies réponses les départagent.

## Titres de section reconnus

L'outil range le contenu du CV d'après ses **titres de section**. Un titre non reconnu est signalé dans le rapport, et le contenu de sa section est ignoré, comme risque de le faire un ATS.

La comparaison ignore les accents et les majuscules : « Expériences », « EXPÉRIENCES » et « Experiences » sont équivalents. Elle accepte aussi un complément après le titre (« Compétences techniques », « Skills & Tools »).

### Titres reconnus

| Section | Français | Anglais |
|---|---|---|
| Résumé | Profil, Résumé, À propos, Objectif, Présentation | Summary, Professional summary, Profile, About me, Objective, Career objective |
| Expérience | Expérience(s), Expérience(s) professionnelle(s), Parcours professionnel | Experience, Work experience, Professional experience, Employment history, Work history, Career history |
| Formation | Formation(s), Études, Diplômes, Parcours académique, Éducation | Education, Academic background, Qualifications |
| Compétences | Compétences, Compétences techniques, Savoir-faire | Skills, Technical skills, Core competencies, Competencies, Key skills |
| Langues | Langues, Compétences linguistiques | Languages, Language skills |
| Certifications | Certifications, Certificats, Licences, Habilitations | Certifications, Certificates, Licenses |
| Centres d'intérêt | Centres d'intérêt, Loisirs, Activités | Interests, Hobbies, Activities |
| Projets | Projets | Projects |
| Références | Références | References, Referees |

### Titres courants non reconnus (à éviter, ou à ajouter)

| Section visée | Français | Anglais |
|---|---|---|
| Expérience | Emplois, Postes occupés, Missions, Stages, Alternance, Jobs étudiants, Carrière, Bénévolat, Vie associative, Engagements | Employment, Professional background, Career summary, Internships, Volunteering |
| Formation | Cursus, Parcours scolaire, Scolarité, Enseignement | Academic qualifications, Training |
| Compétences | Aptitudes, Expertise(s), Connaissances, Informatique, Logiciels, Outils, Environnement technique, Stack technique, Technologies, Savoir-être, Qualités, Atouts, Soft skills, Hard skills | Tools, Technical stack, Expertise, Strengths, Soft skills |
| Langues | Niveau de langue | — |
| Résumé | Accroche, Projet professionnel, En bref | — |
| Sections annexes | Distinctions, Prix, Récompenses, Réalisations, Publications, Conférences, Permis, Divers, Informations complémentaires, Informations personnelles | Awards, Achievements, Publications, Additional information, Personal details |

Deux cas méritent attention :

- **« Parcours » seul** est ambigu (professionnel ou scolaire ?). Préférez « Parcours professionnel » ou « Parcours académique ».
- **« Coordonnées » ou « Contact »** en titre : l'outil cherche le nom et l'adresse **avant** la première section. Si les coordonnées sont rangées sous un titre, elles risquent de ne pas être retrouvées. Placez-les en haut du CV, sans titre.

Les sections annexes (prix, publications, permis…) ne sont pas encore reconnues : elles apparaissent comme « non reconnues » même si elles sont légitimes. Leur contenu n'entre de toute façon pas dans le score.

### Ajouter un titre

Les titres sont listés dans [ats_scorer/config/section_titles.json](ats_scorer/config/section_titles.json), par section. Pour en reconnaître un nouveau, ajoutez-le dans la bonne liste, en minuscules et sans accents :

```json
"experience": ["experience", "...", "stages"]
```

Aucun code n'est à modifier.

## Et la lettre de motivation ?

L'outil analyse **uniquement le CV**. La lettre de motivation n'entre pas dans le score.

Côté ATS, en général :

- **La lettre est stockée, mais rarement découpée en champs.** Les moteurs de parsing sont conçus pour le CV. Au mieux, la lettre est conservée comme un bloc de texte, sans nom, poste ni dates extraits.
- **Elle ne compte pas dans le score de correspondance.** Quand un ATS note un candidat par rapport à une offre (tous ne le font pas), il s'appuie sur la fiche candidat remplie à partir du **CV**.
- **Elle peut quand même aider à être trouvé.** Beaucoup d'ATS indexent tout le dossier pour la recherche par mots-clés : une lettre qui contient les bons termes peut faire remonter une candidature.
- **Les modules de tri par IA peuvent la lire.** Certains ATS récents ou outils complémentaires évaluent l'ensemble de la candidature, lettre comprise. Les pratiques varient selon les éditeurs et sont rarement documentées.

**Conseil :** mettez les informations et mots-clés importants **dans le CV**. La lettre s'adresse surtout au recruteur humain.

## Problèmes détectés

| Problème | Gravité | Pourquoi c'est gênant |
|---|---|---|
| Pas de texte lisible | Critique | Un scan ou une image ne contient pas de texte : l'ATS ne lit rien. |
| Plusieurs colonnes | Élevée | L'ATS lit souvent sur toute la largeur et mélange les colonnes. |
| Coordonnées dans l'en-tête ou le pied de page | Élevée | Beaucoup d'ATS ignorent les en-têtes, les pieds de page et les zones de texte. |
| Tableaux, zones de texte | Moyenne | Leur contenu est souvent lu dans le désordre, voire ignoré. |
| Titres de section non reconnus | Moyenne | L'ATS ne sait pas où ranger le contenu. |
| Icônes, caractères spéciaux | Moyenne | Les icônes deviennent des caractères illisibles. |
| Formats de date variés | Moyenne | Les dates ambiguës (`'03`) ou mélangées sont mal interprétées. |
| Format, taille ou nombre de pages | Faible | Un fichier autre que PDF ou DOCX, trop long ou trop lourd. |

## Pour les développeurs

Organisation du code, tests et façon de faire évoluer l'outil : voir [ARCHITECTURE.md](ARCHITECTURE.md).

## Licence

Ce projet est distribué sous licence **GNU AGPL-3.0** (texte complet dans [LICENSE](LICENSE)). Vous pouvez l'utiliser, le modifier et le redistribuer, à condition de partager aussi le code source de votre version sous la même licence, y compris si vous proposez l'outil comme service en ligne.

Ce choix découle de la bibliothèque de lecture des PDF, PyMuPDF, elle-même sous AGPL-3.0. Les autres dépendances sont sous licences permissives (MIT, BSD).

L'outil est fourni tel quel, sans aucune garantie. Les noms d'éditeurs de parsers et d'ATS cités (Textkernel, Daxtra, RChilli, Affinda, etc.) sont des marques de leurs propriétaires ; ce projet n'est affilié à aucun d'eux.
