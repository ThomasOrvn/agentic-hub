---
name: pdf-highlights-to-obsidian
description: >
  Transforme un PDF annoté (surlignages, avec ou sans commentaires) en note
  Obsidian prête à relire : Executive Summary, sections classées selon la
  table des matières, captures haute définition du paragraphe autour de chaque
  surlignage, bloc Commentaire sous chaque capture. À charger dès qu'on fournit
  un PDF surligné ou annoté (article, rapport, papier) et qu'on veut en faire
  une note dans le second brain, ou qu'on demande de « sortir les surlignages »
  d'un PDF.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [obsidian, pdf, highlights, notes, knowledge, git, second-brain]
    related_skills: [obsidian, obsidian-notes-thomas]
required_environment_variables:
  - name: OBSIDIAN_VAULT_PATH
    help: "Chemin local du dépôt du vault Obsidian (clone Git). Exemple de dépôt : ThomasOrvn/my-2nd-brain."
    required_for: "Localiser le vault, écrire la note et les images"
  - name: GITHUB_TOKEN
    help: "Jeton GitHub (Contents et Pull requests en lecture et écriture) sur le dépôt du vault. GH_TOKEN est aussi accepté."
    required_for: "Pousser la branche et ouvrir la pull request"
---

# PDF surligné → note Obsidian

Convertit un PDF annoté en note Obsidian lisible en quelques minutes : l'essentiel en tête, puis uniquement les passages surlignés, chacun montré par une capture nette du paragraphe complet.

Ce skill complète `obsidian-notes-thomas` (style, classement, workflow Git). En cas de conflit sur le **format d'une note issue d'un PDF surligné**, ce skill-ci l'emporte.

## Quand l'utiliser

- Un PDF avec surlignages (souligné et ondulé acceptés) est fourni, par chat, dossier synchronisé ou chemin local.
- Rien à faire si le PDF n'a aucune annotation : le dire et s'arrêter (le script sort avec le code 2).

## Prérequis

- Python 3 et PyMuPDF : `pip install pymupdf` (le module s'importe en `pymupdf` ou `fitz`).
- Le vault est un dépôt Git cloné à `$OBSIDIAN_VAULT_PATH`. Le dépôt peut être configuré librement (exemple : `ThomasOrvn/my-2nd-brain`, branche `main`).
- Capacité de **voir une image** (outil de lecture d'image) pour inspecter chaque PNG.

## Format de la note (v4, ne pas s'en écarter)

```markdown
---
title: "Titre de la note"
author: "Prénom NOM"
source: "https://… ou référence du PDF"
date: 2026-12-06
tags:
  - source/pdf
  - domaine/sujet
---

## Executive Summary

Synthèse en français, 150 mots maximum.

## Titre de section

![[assets/titre-de-la-note/titre-de-la-note-p03-02.png]]
*(p. 3)*

> [!note] Commentaire
> Texte du commentaire porté par le PDF.

![[assets/titre-de-la-note/titre-de-la-note-p04-03.png]]
*(p. 4)*

> [!note]- Commentaire
> *Ton commentaire ici…*
```

Règles :

- **Frontmatter minimal** : exactement `title`, `author`, `source`, `date` (`YYYY-MM-DD`), `tags` (tags hiérarchiques). Rien d'autre.
- **`## Executive Summary`** ouvre la note : **150 mots maximum**, en français, claire et synthétique, rédigée à partir du texte intégral du document (pas seulement des passages surlignés).
- **Sections** : uniquement celles qui contiennent au moins un surlignage, dans l'ordre du document. Classement selon la table des matières du PDF (`doc.get_toc()`) si elle existe, sinon selon les titres détectés par taille et style de police. Titres `##` propres : pas de HTML, pas de numéro de page, pas de points de suite.
- **Aucun méta-contenu** : jamais le nombre de surlignages, le type d'annotation, une couleur ou un code hex, ni le nom de l'outil utilisé.
- **Captures** : une par groupe de surlignages, rangées dans `assets/<nom-de-la-note>/` **à la racine du vault** (jamais à côté de la note), embarquées avec le chemin complet depuis la racine : `![[assets/<nom-de-la-note>/<fichier>.png]]`, suivies sur la ligne d'après de `*(p. X)*`.
- **Sous chaque capture** :
  - annotation avec commentaire (`annot.info["content"]`) → callout **ouvert** `> [!note] Commentaire` contenant ce commentaire ;
  - sinon → callout **replié** `> [!note]- Commentaire` avec `> *Ton commentaire ici…*`.
- `<nom-de-la-note>` = titre de la note en kebab-case, sans accents ni extension (`Prefill et decode - deux goulots` → `prefill-et-decode-deux-goulots`). Le script applique cette règle.

## Workflow

### 1. Préparer le dépôt

```bash
cd "$OBSIDIAN_VAULT_PATH"
git fetch origin main
git checkout -b "hermes/<slug>" origin/main   # slug en kebab-case, sans accents
```

Toujours partir de `origin/main`, jamais d'un état local en retard.

### 2. Choisir l'emplacement

- Identifier la section du vault qui correspond au sujet (ne pas en créer sans demander).
- Dans cette section, la note va **uniquement dans le sous-dossier « à lire »**. **Vérifier son nom réel** avant d'écrire : `git ls-tree -d --name-only origin/main "<section>/"` (le nom a déjà changé, par exemple `À lire/` puis `01 À lire/`). S'il n'existe pas dans la section, reprendre le nom utilisé par les sections voisines.
- Nom du fichier = titre de la note + `.md` (deux-points remplacés par un tiret).
- **Ne jamais modifier une note existante** écrite par l'utilisateur (MOC, vocabulaire, notes rédigées à la main). Si un fichier du même nom existe, ne pas l'écraser : choisir un titre distinct ou s'arrêter et le signaler.
- Rester dans les dossiers de connaissance autorisés par l'utilisateur ; ne rien lire d'administratif, de privé ou de personnel dans le vault.

### 3. Extraire surlignages et captures

```bash
python scripts/extract_highlights.py "/chemin/vers/document.pdf" \
  --vault-root "$OBSIDIAN_VAULT_PATH" \
  --note-title "Titre de la note" \
  --author "Prénom NOM" \
  --source "https://…" \
  --tags source/pdf domaine/sujet \
  --out-dir /tmp/pdf-highlights-out
```

Le script (chemin relatif au dossier du skill) :

- écrit les PNG dans `$OBSIDIAN_VAULT_PATH/assets/<slug>/` (zoom 3.0, `annots=True`) ;
- ignore en-têtes, pieds de page, numéros de page et bandeaux cookies ;
- coupe sur le **paragraphe complet** autour des surlignages, sur toute la largeur de la colonne de texte, avec 8 pt de marge blanche, sans couper de ligne ; regroupe les paragraphes surlignés consécutifs ;
- classe les captures par section (table des matières, sinon styles de police) ;
- produit dans `--out-dir` : `note-draft.md` (brouillon), `highlights.json` (sections, pages, commentaires) et `document-text.txt` (texte intégral).

Les passages avant le premier titre sont rangés sous « Introduction » : renommer si un titre plus juste existe.

### 4. Inspecter chaque capture

Ouvrir **chaque PNG** avec l'outil de lecture d'image et vérifier :

- netteté du texte ;
- paragraphe entier, aucune ligne coupée en haut ou en bas ;
- toute la largeur de la colonne, marges blanches propres ;
- aucun en-tête, pied de page, numéro de page ni bandeau cookies ;
- surlignages visibles.

Si un crop est mauvais : relancer avec un autre découpage (ou recadrer à la main avec `page.get_pixmap(matrix=fitz.Matrix(3, 3), clip=rect, annots=True)`), puis ré-inspecter. Supprimer tout PNG inutilisé.

### 5. Rédiger la note

1. Copier `note-draft.md` vers `<section>/<dossier à lire>/<Titre>.md`.
2. Lire `document-text.txt` et rédiger l'Executive Summary (≤ 150 mots, français) à la place du commentaire HTML.
3. Contrôler les titres de section (propres, sans HTML) et l'ordre.
4. Laisser les callouts Commentaire tels que générés (ouvert avec le texte du PDF, ou replié avec le placeholder).

### 6. Vérifier

```bash
python scripts/check_note.py "<chemin de la note>" --vault-root "$OBSIDIAN_VAULT_PATH"
```

Le script contrôle le frontmatter, la longueur de l'Executive Summary, les titres, l'existence des images, les chemins d'embed, la ligne `*(p. X)*`, les callouts et l'absence de méta-contenu. Il ne remplace pas l'inspection visuelle de l'étape 4.

### 7. Publier

```bash
git add "<section>/<dossier à lire>/<Titre>.md" "assets/<slug>/"
git status        # uniquement ces deux chemins
git commit -m "Ajout note : <titre>"
git push -u origin "hermes/<slug>"
gh pr create --base main --title "Ajout note : <titre>" \
  --body "Note générée à partir d'un PDF surligné avec le skill pdf-highlights-to-obsidian."
```

Ne pas merger sauf si l'utilisateur a explicitement demandé un merge automatique. Renvoyer l'URL de la PR, la branche et le chemin de la note.

## Interdits

- Pousser ou commiter sur `main`, `git push --force`.
- Modifier, renommer ou supprimer une note existante ; toucher à autre chose que la note et `assets/<slug>/`.
- Écrire du méta-contenu (nombre de surlignages, type d'annotation, couleur, outil).
- Placer les images ailleurs que dans `assets/<slug>/` à la racine du vault, ou utiliser un embed relatif à la note.
- Laisser un secret, un jeton ou un `.env` dans un commit.
- Inventer des faits absents du document dans le résumé.

## Checklist finale

- [ ] Branche créée depuis `origin/main` à jour.
- [ ] Nom réel du sous-dossier « à lire » vérifié ; note placée dedans ; aucun fichier existant modifié.
- [ ] Frontmatter : `title`, `author`, `source`, `date`, `tags`, rien d'autre.
- [ ] `## Executive Summary` en tête, en français, 150 mots maximum.
- [ ] Sections : uniquement celles avec surlignages, dans l'ordre de la table des matières (ou des titres détectés), titres `##` propres sans HTML.
- [ ] Chaque PNG inspecté visuellement : net, paragraphe complet, largeur de colonne, sans header, footer ni bandeau cookies.
- [ ] Images dans `assets/<nom-de-la-note>/` à la racine ; embeds `![[assets/<nom-de-la-note>/<fichier>.png]]` suivis de `*(p. X)*`.
- [ ] Sous chaque capture : callout ouvert si commentaire PDF, sinon callout replié avec le placeholder.
- [ ] Aucun méta-contenu dans la note.
- [ ] `check_note.py` passe ; `git status` ne montre que la note et `assets/<nom-de-la-note>/`.
- [ ] PR vers `main` ouverte, URL renvoyée, pas de merge sans autorisation.
