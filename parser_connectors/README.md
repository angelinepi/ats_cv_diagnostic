# Outils de connexion aux parseurs

Ces outils appellent des API d'éditeurs avec **vos** identifiants. Aucun identifiant n'est fourni avec le projet : chacun utilise son propre compte et indique son fichier d'identifiants à chaque lancement. Les réponses obtenues (`live_responses/`) sont exclues de git et restent sur votre machine.

## Données personnelles (RGPD)

Un CV contient des données personnelles. N'envoyez que **vos propres données** : votre CV, ou un CV fictif. N'envoyez jamais le CV d'une autre personne sans son accord.

## `textkernel_parse.py` : envoyer un CV au parseur Textkernel

Le script envoie **un** CV au parseur Textkernel (Tx Platform v10) et enregistre sa réponse brute. On peut ensuite comparer cette réponse à l'estimation de l'outil avec `--live-response`.

### 1. Vos identifiants

Il faut un compte Textkernel, par exemple un compte d'essai, qui fournit un **Account ID** et une **Service Key**. Écrivez-les dans un fichier texte, **en dehors du dossier du projet**, sous cette forme :

```
[textkernel]
account_id = votre Account ID
service_key = votre Service Key
```

Écrivez les valeurs sans guillemets. Ne partagez jamais ce fichier. Le script le lit sans jamais afficher son contenu.

### 2. Envoyer un CV

Donnez le chemin de votre fichier d'identifiants avec `--credentials`. Cette option est obligatoire. Depuis la racine du projet (sous macOS ou Linux : `.venv/bin/python` et des `/` dans les chemins) :

```
.venv\Scripts\python.exe parser_connectors\textkernel_parse.py tests\fixtures\cvs\clean.pdf --credentials "C:\chemin\vers\mes_identifiants.ini"
```

| Option | Rôle |
|---|---|
| `--credentials FICHIER` | **Obligatoire.** Chemin de votre fichier d'identifiants. |
| `--region eu\|us\|au` | Serveur Textkernel. Par défaut `eu`, comme l'exigent leurs conditions pour les données soumises au RGPD. |
| `--out FICHIER` | Où enregistrer la réponse. Par défaut `live_responses/<nom>.textkernel.json`. |

### 3. Exploiter la réponse

Le script affiche la commande de comparaison à lancer. Pour lire la réponse en clair et la comparer à l'estimation, voir la partie « Comparer avec un vrai parseur » du [README](../README.md#comparer-avec-un-vrai-parseur-facultatif).

## Règles de Textkernel appliquées par le script

| Règle (Acceptable Use Policy) | Ce que fait le script |
|---|---|
| Ne jamais renvoyer un document en échec ou dont le texte est revenu vide | Chaque envoi est noté dans `live_responses/submissions.json`, avec l'empreinte du fichier. Un document déjà envoyé est **refusé**, qu'il ait réussi ou échoué. |
| Pas de boucle de nouvelles tentatives | Un seul appel, sans jamais de nouvelle tentative. |
| Pas de « ping », lecture du compte limitée | Le script n'appelle ni l'un ni l'autre. Les crédits restants sont lus dans la réponse de l'analyse. |
| Documents de recrutement, types pris en charge | Seuls `.pdf`, `.docx`, `.doc`, `.rtf` et `.txt` non vides sont acceptés. |
| Protéger les identifiants | Les identifiants sont lus dans le fichier que vous indiquez et ne sont jamais affichés. |

Deux cas ne bloquent pas le document, parce qu'il n'a pas été traité : des identifiants refusés (HTTP 401 ou 403) et un serveur injoignable.

À respecter en plus :
- usage interne uniquement ;
- votre propre CV, ou celui d'une personne qui a donné son accord ;
- pas de test de charge ;
- **jamais de réponse publiée**.

## Plan d'essai conseillé

1. `tests/fixtures/cvs/clean.pdf` : CV fictif, pour vérifier que tout marche.
2. Éventuellement `two_columns.pdf` et `exotic_titles.pdf`, pour voir si le parseur déjoue mieux les pièges que l'estimation.
3. Votre propre CV.

**Inutile d'envoyer `image_only.pdf`** : ce CV de test est une image sans texte, Textkernel renverrait une réponse vide et vous perdriez un crédit.

Pour débloquer volontairement un document réussi (et seulement réussi), supprimez sa ligne dans `live_responses/submissions.json`.
