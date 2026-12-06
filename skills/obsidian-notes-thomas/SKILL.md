---
name: obsidian-notes-thomas
description: >
  Crée, résume ou classe une note Obsidian dans le vault de l'utilisateur,
  dans son style exact (frontmatter YAML, callouts, wikilinks, classement
  01 À lire / 02 Lu). À charger dès qu'on demande de rédiger, résumer,
  classer ou publier une note Obsidian, une note de veille, un résumé de
  vidéo ou d'article, ou d'écrire dans le second brain.
version: 1.1.0
platforms: [linux]
metadata:
  hermes:
    tags: [obsidian, notes, knowledge, git, second-brain]
    related_skills: [obsidian]
required_environment_variables:
  - name: OBSIDIAN_VAULT_PATH
    help: "Chemin local du vault Obsidian. S'il est absent, utiliser $HOME/<vault>."
    required_for: "Localiser le vault"
  - name: GITHUB_TOKEN
    help: "Jeton GitHub (Contents et Pull requests en lecture et écriture) sur le dépôt du vault. GH_TOKEN est aussi accepté."
    required_for: "Pousser la branche et ouvrir la pull request"
---

# Notes Obsidian — style Thomas

Rédige et publie des notes dans le vault Obsidian de l'utilisateur : français direct, pédagogique et approfondi.

Ce skill complète le skill intégré `obsidian` (outils `read_file`, `write_file`, `patch`, `search_files`). Il fixe le style, l'emplacement, les wikilinks et le workflow Git (branche + PR, jamais `main`).

## Quand l'utiliser

- Créer, résumer ou classer une note Obsidian (veille, vidéo, article, papier, échange technique).
- Capturer une connaissance dans le second brain.

## Confidentialité

Ne jamais lire, recopier, résumer ni envoyer au modèle un contenu personnel ou privé. Travailler uniquement dans les dossiers de connaissance autorisés. Ne pas inventer de faits, de chiffres ou de mesures.

## Où classer la note

Identifier le domaine existant (ne pas en créer sans demander) :
- `20 Knowledge/<domaine>/01 À lire/` — veille, vidéo, article, note à lire (par défaut).
- `20 Knowledge/<domaine>/02 Lu/` — notes déjà lues (seulement si demandé).
- `30 Projects/<projet>/` — notes de projet (seulement si demandé).

Domaines courants : `AI Engineering/`, `Data Engineering/`, `Cloud Technos/`, `ML/`, `Maths/`, `Articles/`.

Avant de créer : `search_files` dans `20 Knowledge/` pour éviter un doublon et préparer les wikilinks. Si une note proche existe, le dire et proposer une note nouvelle (ne pas modifier l'ancienne, sauf demande explicite).

## Nommage des fichiers

- Nom du fichier = titre de la note, extension `.md`.
- Deux-points dans le titre → tiret dans le nom : `Prefill et decode : deux goulots` → `Prefill et decode - deux goulots.md`.
- Pas de préfixe de date.
- Kebab-case accepté pour sources anglaises (`guide-harness-agents.md`).

## Frontmatter

YAML en tête, clés stables, dates en `YYYY-MM-DD` :

```yaml
---
title: "Titre de la note : sous-titre éventuel"
author: Me
date: 2026-12-06
tags:
  - ia/llm/inference
  - source/youtube
type: note
langue: fr
source: "https://…"
---
```

- `author: Me` pour une synthèse ; `author: "Prénom NOM"` pour une vidéo/article.
- `type` : `note`, `note-video`, `note-article`, `note-architecture`.
- Tags hiérarchiques (`ia/llm/inference`, `ia/agents`).
- `langue: fr` systématiquement.

## Structure de note

```markdown
# Titre de la note

> [!abstract] Résumé
> Un paragraphe dense, avec des wikilinks `[[…]]` si des notes liées existent.

## 1. Fil conducteur

Le concret et les décisions d'abord. Tableaux comparatifs, formules LaTeX si nécessaire.

## 2. Notions expliquées

> [!info] Complément
> Ajout pédagogique, ordre de grandeur.

## 3. Glossaire

- **Terme** : définition courte.

> [!tip] À retenir
> Quelques lignes denses.

## Liens

- [[Note existante]] — pourquoi elle se rattache ici
- Source : [titre](url)

> [!note]- Commentaire
> *Ton commentaire ici…*
```

## Règles de style

- Français soutenu, direct, pédagogique. Notes approfondies (12 à 40 ko typique).
- Callouts principaux : `abstract`, `note`, `quote`, `info`, `warning`, `tip`, `success`.
- Wikilinks `[[Titre exact]]` ou `[[B. Harness|harness]]`. Lier uniquement des notes existantes.
- Pas de Mermaid ni d'ASCII art. Tableaux et formules LaTeX (`$$…$$`, `$…$`) encouragés.
- Pour vidéos : `## Executive Summary` en ouverture, sections avec timestamps `(00:57)`, callout `> [!quote] Dans la vidéo`.

## Assets et schémas

**Tous les assets d'une note sont centralisés à la racine du vault dans `assets/<nom-de-la-note>/`.**

- `<nom-de-la-note>` = nom de fichier de la note en kebab-case sans extension.
- Exemple : pour `Prefill et decode - deux goulots.md`, les assets vont dans `assets/prefill-et-decode-deux-goulots/`.
- Schémas Excalidraw, images, diagrammes : tous dans ce dossier.
- Jamais d'asset à côté de la note ni ailleurs.

Intégration dans la note :

```markdown
![[assets/prefill-et-decode-deux-goulots/schema-pipeline.excalidraw]]
*Schéma : pipeline de traitement prefill/decode.*
```

Les assets font partie de la même branche et PR que la note.

## Workflow Git

Branche `hermes/<slug>` (kebab-case, sans accents), PR vers `main`, jamais de push sur `main`.

```bash
cd "$VAULT"
git fetch origin main
git checkout -b "hermes/<slug>" origin/main

# Écrire la note et les assets via write_file (chemins absolus)

git add "20 Knowledge/<chemin>" "assets/<nom-de-la-note>/"
git status
git commit -m "Ajout note : <titre>"
git push -u origin "hermes/<slug>"
gh pr create --base main \
  --title "Ajout note : <titre>" \
  --body "Note rédigée avec le skill obsidian-notes-thomas.

- Chemin : \`20 Knowledge/...\`
- Source : <url ou « synthèse »>
"
```

**Interdits :**
- Pousser ou commiter sur `main`.
- `git push --force` (sauf demande explicite).
- Supprimer, renommer ou modifier une note existante (sauf demande explicite). Nouvelle note = nouveau fichier.
- Laisser un secret, jeton ou `.env` dans un commit/PR.

Après `gh pr create`, renvoyer l'URL de la PR, la branche et le chemin de la note. Ne pas merger.

## Checklist

- [ ] Périmètre autorisé, pas de contenu privé.
- [ ] Pas de doublon (recherche faite) ; wikilinks vers notes existantes.
- [ ] Frontmatter complet (`title`, `author`, `date`, `tags`, `type`, `langue: fr`).
- [ ] Nom de fichier aligné sur le titre (`:` → `-`).
- [ ] Assets centralisés dans `assets/<nom-de-la-note>/`.
- [ ] Branche `hermes/<slug>`, commit, PR vers `main`, pas de merge.
