---
name: obsidian-notes-thomas
description: >
  Crée, résume ou classe une note Obsidian dans le vault de l'utilisateur,
  dans son style exact (frontmatter YAML, callouts, wikilinks, classement
  01 À lire / 02 Lu). À charger dès qu'on demande de rédiger, résumer,
  classer ou publier une note Obsidian, une note de veille, un résumé de
  vidéo ou d'article, ou d'écrire dans le second brain.
version: 1.0.0
platforms: [linux]
metadata:
  hermes:
    tags: [obsidian, notes, knowledge, git, second-brain]
    related_skills: [obsidian]
required_environment_variables:
  - name: OBSIDIAN_VAULT_PATH
    help: "Chemin local du vault Obsidian. S'il est absent, utiliser $HOME/<vault> — jamais un chemin qui contient un nom d'utilisateur."
    required_for: "Localiser le vault"
  - name: GITHUB_TOKEN
    help: "Jeton GitHub (Contents et Pull requests en lecture et écriture) sur le dépôt du vault. GH_TOKEN est aussi accepté."
    required_for: "Pousser la branche et ouvrir la pull request"
---

# Notes Obsidian — style Thomas

Rédige et publie des notes dans le vault Obsidian de l'utilisateur, dans son style habituel : français direct, pédagogique et approfondi, jamais un résumé léger.

Ce skill complète le skill intégré `obsidian` (outils `read_file`, `write_file`, `patch`, `search_files`). Il ne redéfinit pas ces outils : il fixe le style, l'emplacement, les wikilinks et le workflow Git (branche + pull request, jamais `main`).

## Quand l'utiliser

- Créer, résumer ou classer une note Obsidian.
- Capturer une veille (vidéo, article, papier, échange technique).
- Ranger une connaissance dans le second brain.

Ne pas l'utiliser pour modifier le système de fichiers hors du vault, ni pour toucher à autre chose que les dossiers de connaissance autorisés (`20 Knowledge/`).

## Confidentialité — non négociable

Ne jamais lire, recopier, résumer ni envoyer au modèle un contenu personnel ou privé. Rester dans les dossiers de connaissance autorisés.

- Travailler **uniquement** dans `20 Knowledge/`.
- Ne jamais ouvrir, citer ni parcourir `10 Work/`, `40 Finance/`, `70 Personal/`, ni tout fichier qui ressemble à de l'administratif, de la famille, de la santé, des finances personnelles, des identifiants ou de la correspondance privée.
- `30 Projects/` et `AIOS/` sont hors périmètre. Si l'utilisateur demande une note de projet, le dire clairement et s'arrêter, plutôt que d'élargir le périmètre.
- Ne pas inventer de faits, de chiffres, de prix ou de mesures. Un ordre de grandeur doit être annoncé comme tel. Un point incertain se marque comme tel.

## Prérequis

```
VAULT="${OBSIDIAN_VAULT_PATH:-$HOME/<vault>}"
```

Le chemin du vault vient de `OBSIDIAN_VAULT_PATH`. Si la variable est absente, retomber sur `$HOME/<vault>` — sans inscrire de nom d'utilisateur dans un chemin. Vérifier que `$VAULT` existe, que `gh` est authentifié, et que le dépôt distant (`git remote get-url origin`) est bien celui du vault. Toutes les écritures de notes passent par les outils du skill `obsidian`, avec un **chemin absolu** sous `$VAULT/20 Knowledge/`.

## Où classer la note

1. Identifier le domaine existant (ne pas en créer un sans demander) :
   - `20 Knowledge/AI Engineering/` — agents, LLM, inférence, harness, RAG, skills, matériel d'inférence.
   - `20 Knowledge/Data Engineering/` — SQL, dbt, Spark, Airflow, Docker, modélisation, entrepôts.
   - `20 Knowledge/Cloud Technos/`, `20 Knowledge/ML/`, `20 Knowledge/Maths/`, `20 Knowledge/Articles/` — si le sujet y appartient clairement.
2. Choisir le sous-dossier :
   - **Veille, vidéo, article, papier, ou note à lire** → `20 Knowledge/<domaine>/01 À lire/`. Depuis le 5 décembre 2026, ces dossiers remplacent l'ancien `À lire/`. Ne plus écrire dans un dossier nommé seulement `À lire/`.
   - Si `01 À lire/` n'existe pas encore dans le domaine, le créer.
   - **Série structurée déjà en place** (ex. `Agentic/`, `GenAI/`) : continuer la série (`A. …`, `B. …`) dans ce dossier, plutôt que de relancer une note isolée dans `01 À lire/`.
   - **`02 Lu/`** : notes déjà lues par l'utilisateur. Y écrire seulement s'il le demande, ou s'il s'agit d'une suite explicite d'une note déjà lue. Ne pas y déplacer une note de soi-même.
3. Les schémas Excalidraw d'une note vont dans un sous-dossier voisin, par exemple `20 Knowledge/AI Engineering/01 À lire/excalidraw-<slug>/`.

Avant de créer quoi que ce soit : `search_files` dans `20 Knowledge/` pour éviter un doublon et pour préparer les wikilinks. Si une note proche existe déjà, le dire et proposer une note nouvelle (ne pas modifier l'ancienne, sauf demande explicite).

## Nommage des fichiers

- Le nom du fichier reprend le titre de la note, extension `.md`.
- Un deux-points dans le `title` devient un tiret dans le nom de fichier : `Prefill et decode : deux goulots` → `Prefill et decode - deux goulots.md`.
- Pas de préfixe de date dans le nom.
- Pour une source anglaise au titre déjà en slug, le kebab-case est accepté (`guide-harness-agents.md`).
- Les séries gardent la lettre : `A. Loops.md`, `B. Harness.md`.
- Les notes Data Engineering suffixent parfois `(deep)` : ne le faire que dans ce domaine, pour un approfondissement du même type.

## Frontmatter

Toujours un YAML en tête, clés stables, dates en `YYYY-MM-DD`.

### Note technique originale (synthèse, cours, échange)

```yaml
---
title: "Titre de la note : sous-titre éventuel"
author: Me
date: 2026-12-06
tags:
  - ia/llm/inference
  - ia/infra/local
type: note
langue: fr
source: "https://…"   # seulement s'il y a une source claire
---
```

### Note de vidéo

```yaml
---
title: "Titre de la vidéo ou de la note"
author: "Prénom NOM"
source: "https://www.youtube.com/watch?v=…"
date: 2026-12-06
tags:
  - source/youtube
  - ia/…
type: note-video
langue: fr
---
```

On peut ajouter `date_publication` et `duree` (ex. `"41:19"`) quand on les a.

### Note d'article ou de papier

```yaml
---
title: "Titre de l'article (Auteur)"
author: "Nom de l'auteur"
source: "https://…"
date_publication: 2026-11-30
date: 2026-12-06
tags:
  - source/article
  - ia/…
type: note-article
langue: fr
---
```

### Note d'architecture (décisions tranchées)

Comme une note technique, avec `type: note-architecture` et, si utile, `statut: decisions-validees`.

### Règles de frontmatter

- `title` entre guillemets, aligné sur le `#` de la note (avec le `:` si le titre en a un).
- `author: Me` pour une synthèse de l'utilisateur ; pour une vidéo ou un article, `author` est l'auteur de la source (pas « Me »).
- Tags hiérarchiques avec des barres obliques (`ia/llm/inference`, `ia/agents`, `ia/harness`). Ajouter `source/youtube` ou `source/article` le cas échéant.
- `type` vaut `note`, `note-video`, `note-article` ou `note-architecture`.
- `langue: fr` systématiquement. Le corps est en français, même si le titre reprend un titre anglais.
- Ne pas inventer de clés. Des notes plus anciennes utilisent parfois `auteur` ou `auteur_source` : les nouvelles notes restent sur `author`.

## Gabarit — note technique (défaut)

```markdown
---
title: "…"
author: Me
date: YYYY-MM-DD
tags:
  - ia/…
type: note
langue: fr
---

# Titre de la note

> [!abstract] Résumé
> Un paragraphe dense, avec des wikilinks `[[…]]` si des notes liées existent déjà.

> [!note] Comment lire cette note
> Seulement si la note mélange source, compléments et décisions. Sinon, on peut le remplacer par un `> [!note] Contexte` d'une dizaine de lignes.

## 1. Fil conducteur

### 1.1 …

Le concret et les décisions d'abord, le mécanisme ensuite. Tableaux comparatifs, formules si elles aident.

## 2. Notions techniques expliquées

Blocs autonomes (quoi, pourquoi, pourquoi ici).

> [!info] Complément
> Ajout pédagogique, formule, ordre de grandeur.

## 3. Glossaire

- **Terme** : définition courte, reliée au contexte de la note.

## 4. Points ouverts / pièges

> [!warning] Titre du piège
> …

> [!tip] À retenir
> Quelques lignes denses, pas un second résumé long.

## Liens

- [[Note existante]] — pourquoi elle se rattache ici
- Source : [titre](url) si pertinente

> [!note]- Commentaire
> *Ton commentaire ici…*
```

Exemple fictif et générique (ne pas le recopier tel quel ; il illustre seulement le rythme d'une note courte) :

```markdown
---
title: "Prefill et decode : deux goulots"
author: Me
date: 2026-12-06
tags:
  - ia/llm/inference
type: note
langue: fr
---

# Prefill et decode : deux goulots

> [!abstract] Résumé
> Le prefill lit tout le prompt d'un coup et est limité par le calcul. Le decode génère un token à la fois et est limité par la bande passante mémoire. Voir aussi [[A. Fonctionnement d'un LLM et inférence]] si cette note existe déjà.

## 1. Fil conducteur

| Phase | Ce qu'elle fait | Goulot typique |
|---|---|---|
| Prefill | Lit le prompt en parallèle | Calcul |
| Decode | Produit un token après l'autre | Bande passante |

## 2. À retenir

> [!tip] À retenir
> Un prompt plus long allonge surtout le prefill. Un modèle plus gros ralentit surtout le decode.

## Liens

- [[A. Fonctionnement d'un LLM et inférence]]

> [!note]- Commentaire
> *Ton commentaire ici…*
```

Adapter le nombre et les titres de sections au sujet : une note peut fusionner glossaire et pièges, ou finir par `## Notes liées` au lieu de `## Liens`. L'ordre typique reste : ouverture (callout) → fil numéroté → approfondissement → glossaire / à retenir / pièges → liens.

## Gabarit — note de vidéo

- Pas de callout `abstract` obligatoire : un `## Executive Summary` (quelques paragraphes) en ouverture, contrairement aux notes techniques où l'on évite un « Executive Summary » isolé au profit du callout `abstract`.
- Ensuite des sections dans l'ordre de la vidéo, titre en français, **timestamp** entre parenthèses : `## Taste Skill (00:57)`.
- Callout `> [!quote] Dans la vidéo` pour isoler ce qui vient vraiment de la source, avec timestamps (`mm:ss` ; un `≈` signale une marge d'environ 30 s).
- `## Ressources` : liste des liens cités, puis `## Liens` vers les notes du vault.
- Terminer par le callout Commentaire plié.

## Gabarit — note d'article ou de papier

Même esprit que la note technique, en suivant l'ordre de la source :

1. `## 1. Récapitulatif détaillé (ordre de l'article)` avec des `> [!quote] Dans l'article` (ou `Dans le papier`).
2. `## 2. Notions expliquées en profondeur`.
3. Éventuellement un pont vers les notes déjà dans le vault.
4. Glossaire, pistes à creuser, `## Liens` (source en premier, puis notes liées).

## Style

- Français soutenu mais direct, tutoiement possible, pas de remplissage. On n'explique pas les bases IT triviales ; on explique en profondeur l'inférence, le matériel, la mémoire, les agents et le data engineering.
- Note **approfondie** : tableaux, formules LaTeX (`$$…$$` et `$…$`) quand elles servent, extraits de code si le sujet l'exige. Longueur typique d'une bonne note récente : de l'ordre de 12 à 40 ko ; une note courte et superficielle n'est pas le style visé.
- Callouts, avec parcimonie en dehors de l'ouverture :
  - `> [!abstract] Résumé` en tête d'une note technique.
  - `> [!note]` pour le contexte ou la convention de lecture.
  - `> [!quote]` pour la source (vidéo, article, papier, échange).
  - `> [!info] Complément` ou `> [!info] Retour terrain` pour un ajout hors source, toujours sourcé s'il vient d'ailleurs.
  - `> [!success] Décision` pour une décision d'architecture tranchée.
  - `> [!warning]` pour un piège réellement important.
  - `> [!tip] À retenir` pour la synthèse finale.
  - En fin de note, souvent : `> [!note]- Commentaire` (callout plié) avec `*Ton commentaire ici…*`, sauf si l'utilisateur a déjà un commentaire à y mettre.
- **Pas de Mermaid, pas de schéma ASCII.** Les schémas sont des fichiers Excalidraw (`.excalidraw.md`) inclus ainsi :

  ```markdown
  ![[01 - Prefill vs decode.excalidraw]]
  *Schéma : prefill limité par le calcul, decode limité par la bande passante.*
  ```

  Les déposer dans `excalidraw-<slug>/`. Si un schéma Excalidraw valide n'est pas tenable dans cette session, **s'abstenir** et passer par un tableau : ne pas improviser de Mermaid « pour cette fois ».
- Wikilinks `[[Titre exact de la note]]`, éventuellement avec alias `[[B. Harness|harness]]`. Les intégrer dans le texte, pas seulement en bas de page.
- Chercher d'abord avec `search_files` : ne lier que des notes **qui existent** dans `20 Knowledge/`. Ne pas recréer de wikilinks vers des notes introuvables, sauf si l'utilisateur demande de rétablir une note.
- Le surlignage `==texte==` apparaît dans certaines notes de coaching ; ne pas en abuser.
- Ne pas générer de flash cards QCM, sauf demande explicite (elles vivent dans `20 Knowledge/<domaine>/Flash cards/`, skill séparée).

## Workflow Git — toujours une PR, jamais `main`

Les commits de notes suivent surtout : `Ajout note : <titre>`, `Note YouTube : <titre>`, `Note : <titre>`, `Réécriture : <titre>`. S'aligner sur cette forme, en français. La branche s'appelle `hermes/<slug>` (slug court, kebab-case, sans accents).

```bash
cd "$VAULT"
git fetch origin main
git checkout -b "hermes/<slug>" origin/main

# Écrire uniquement des fichiers nouveaux sous 20 Knowledge/
# via write_file / chemins absolus, puis :

git add "20 Knowledge/<chemin de la note>"
# et les schémas éventuels, rien d'autre
git status   # vérifier qu'on n'ajoute aucun fichier hors 20 Knowledge/, ni de secret
git commit -m "Ajout note : <titre>"
git push -u origin "hermes/<slug>"
gh pr create --base main \
  --title "Ajout note : <titre>" \
  --body "Note rédigée avec le skill obsidian-notes-thomas.

- Chemin : \`20 Knowledge/...\`
- Source : <url ou « synthèse »>
"
```

Interdits :

- Pousser ou commiter sur `main`.
- `git push --force` (et toute variante `--force-with-lease` non demandée).
- Supprimer, renommer ou réécrire une note existante, y compris un MOC, **sauf si l'utilisateur le demande explicitement**. Consigne permanente : une nouvelle note = un nouveau fichier.
- Modifier des fichiers hors de `20 Knowledge/`.
- Laisser un jeton GitHub, un fichier `.env` ou un secret dans un commit, un message ou une PR.

Après `gh pr create`, renvoyer à l'utilisateur l'URL de la PR, la branche, le chemin de la note, et ne pas merger.

## Checklist finale

- [ ] Périmètre : uniquement `20 Knowledge/`, rien de privé lu ni recopié.
- [ ] Pas de doublon (recherche faite) ; wikilinks uniquement vers des notes existantes.
- [ ] Frontmatter complet et cohérent (`title`, `author`, `date`, `tags`, `type`, `langue: fr`).
- [ ] Nom de fichier aligné sur le titre ( `:` → `-` ).
- [ ] Dossier : `01 À lire/` par défaut pour une veille, ou la série thématique déjà en place.
- [ ] Callouts, tableaux, liens et, en fin de note, section Liens (et souvent le callout Commentaire).
- [ ] Pas de Mermaid ni d'ASCII art ; pas de chiffre inventé.
- [ ] Branche `hermes/<slug>` depuis `origin/main`, un commit, une PR, pas de merge.

## Pièges

- Les templates du vault (`templates/`) et d'éventuelles cartes système décrivent parfois un cadre plus ancien. **Ne pas les suivre** s'ils contredisent ce skill : la référence, ce sont les conventions ci-dessus et les notes récentes de `20 Knowledge/`.
- Le skill intégré `obsidian` sait lire et écrire des fichiers ; sans ce skill, on se trompe de dossier, de frontmatter et on risque un push sur `main`.
- Un `git pull` sur `main` en local ne remplace pas la PR. Le vault se met à jour quand la PR est mergée.
- Si `01 À lire/` est créé dans un nouveau domaine, ne pas y mettre autre chose que la note et ses schémas.

## Vérification

- `hermes skills list` (ou `/skills` dans le chat) montre `obsidian-notes-thomas`.
- `git log -1 --oneline` et `gh pr view` confirment la branche et la PR ouverte vers `main`.
- Le fichier créé s'ouvre comme une note Obsidian valide (frontmatter + titre + callouts).
