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

## Confidentialité — non négociable

Ne jamais lire, recopier, résumer ni envoyer au modèle un contenu personnel ou privé. Rester dans les dossiers de connaissance autorisés.

- Travailler **uniquement** dans `20 Knowledge/` (et `assets/<nom-de-la-note>/` pour les assets).
- Ne jamais ouvrir, citer ni parcourir `10 Work/`, `40 Finance/`, `70 Personal/`, ni tout fichier qui ressemble à de l'administratif, de la famille, de la santé, des finances personnelles, des identifiants ou de la correspondance privée.
- `30 Projects/` et `AIOS/` sont hors périmètre. Si l'utilisateur demande une note de projet, le dire clairement et s'arrêter, plutôt que d'élargir le périmètre.
- Ne pas inventer de faits, de chiffres, de prix ou de mesures. Un ordre de grandeur doit être annoncé comme tel. Un point incertain se marque comme tel.

## Où classer la note

Identifier le domaine existant (ne pas en créer sans demander) :
- `20 Knowledge/<domaine>/01 À lire/` — veille, vidéo, article, note à lire (par défaut). Créer `01 À lire/` s'il n'existe pas encore.
- `20 Knowledge/<domaine>/02 Lu/` — notes déjà lues (seulement si demandé). Ne jamais y déplacer une note de soi-même.
- Si une série structurée existe déjà (ex. `Agentic/`, `GenAI/`) : continuer la série (`A. …`, `B. …`) dans ce dossier, plutôt qu'une note isolée dans `01 À lire/`.

Domaines courants : `AI Engineering/`, `Data Engineering/`, `Cloud Technos/`, `ML/`, `Maths/`, `Articles/`.

Avant de créer : `search_files` dans `20 Knowledge/` pour éviter un doublon et préparer les wikilinks. Si une note proche existe, le dire et proposer une note nouvelle (ne pas modifier l'ancienne, sauf demande explicite).

## Nommage des fichiers

- Nom du fichier = titre de la note, extension `.md`.
- Deux-points dans le titre → tiret dans le nom : `Prefill et decode : deux goulots` → `Prefill et decode - deux goulots.md`.
- Pas de préfixe de date.
- Kebab-case accepté pour sources anglaises (`guide-harness-agents.md`).
- Les séries gardent la lettre : `A. Loops.md`, `B. Harness.md`.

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
- Pour vidéo/article : on peut ajouter `date_publication` et `duree`. Pour `note-architecture` : optionnel `statut: decisions-validees`. Les nouvelles notes utilisent `author` (pas `auteur`).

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
- Callouts : `> [!abstract]` en tête ; `> [!quote]` pour la source (vidéo, article) ; `> [!info]` pour complément hors source (sourcé) ; `> [!success]` pour décision ; `> [!warning]` pour piège important ; `> [!tip]` en fin.
- Wikilinks `[[Titre exact]]` ou `[[B. Harness|harness]]`. Lier uniquement des notes existantes.
- Pas de Mermaid ni d'ASCII art. Si un schéma Excalidraw valide n'est pas tenable, s'abstenir et utiliser un tableau. Formules LaTeX (`$$…$$`, `$…$`) encouragées.
- Pour vidéos : `## Executive Summary` en ouverture, sections avec timestamps `(00:57)`, callout `> [!quote] Dans la vidéo`.
- Pour articles : récapitulatif dans l'ordre de l'article avec `> [!quote] Dans l'article`.
- Pas de flash cards QCM sauf demande explicite.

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
- Modifier des fichiers hors de `20 Knowledge/` et `assets/<nom-de-la-note>/`.
- Laisser un secret, jeton ou `.env` dans un commit/PR.

Après `gh pr create`, renvoyer l'URL de la PR, la branche et le chemin de la note. Ne pas merger.

## Checklist

- [ ] Uniquement `20 Knowledge/` + `assets/<nom-de-la-note>/`, rien de privé lu ni recopié.
- [ ] Pas de doublon (recherche faite) ; wikilinks vers notes existantes.
- [ ] Frontmatter complet (`title`, `author`, `date`, `tags`, `type`, `langue: fr`).
- [ ] Nom de fichier aligné sur le titre (`:` → `-`).
- [ ] Pas de Mermaid ni d'ASCII art ; pas de chiffre inventé.
- [ ] Assets centralisés dans `assets/<nom-de-la-note>/`.
- [ ] `git status` : aucun fichier hors de ces deux dossiers, aucun secret.
- [ ] Branche `hermes/<slug>`, commit, PR vers `main`, pas de merge.
- [ ] Piège : ne pas suivre les templates du vault (`templates/`) s'ils contredisent ce skill.
