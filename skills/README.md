# Skills Hermes

Chaque sous-dossier de `skills/` est un skill autonome, avec un `SKILL.md` et d'éventuels fichiers de référence. C'est le layout prévu par [Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills) pour un *tap* GitHub.

## Skills disponibles

| Skill | Rôle |
|---|---|
| [obsidian-notes-thomas](obsidian-notes-thomas/) | Rédiger et publier des notes Obsidian dans le style de l'utilisateur, via une pull request. |

## Installer un skill

Une fois le skill présent sur `main` :

```bash
hermes skills install ThomasOrvn/agentic-hub/skills/obsidian-notes-thomas
hermes skills list | grep obsidian-notes-thomas
```

Le dépôt est public : un jeton GitHub n'est pas obligatoire pour cette installation. Un `GITHUB_TOKEN` (ou `GH_TOKEN`) évite toutefois les limites de débit de l'API GitHub.

Pour souscrire à tout le dépôt comme *tap* :

```bash
hermes skills tap add ThomasOrvn/agentic-hub
hermes skills install ThomasOrvn/agentic-hub/obsidian-notes-thomas
```

Après `tap add`, l'identifiant n'inclut plus le préfixe `skills/` : Hermes le résout tout seul.

## Mettre à jour

```bash
hermes skills check
hermes skills update
# ou un seul skill :
hermes skills update obsidian-notes-thomas
```

Les modifications locales du skill sont conservées : `hermes skills update` les ignore, sauf avec `--force`.

Une fois installé, le skill est disponible comme commande `/obsidian-notes-thomas` (CLI et passerelle de messagerie). Une nouvelle session, ou `/reset` dans la session en cours, le rend actif.
