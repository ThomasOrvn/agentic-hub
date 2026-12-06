#!/usr/bin/env python3
"""Extrait les surlignages d'un PDF annoté et prépare une note Obsidian.

Produit :
  - un crop PNG haute définition par groupe de surlignages (paragraphe complet,
    toute la largeur de la colonne de texte, sans en-tête, pied de page ni bandeau cookies) ;
  - un fichier JSON décrivant sections, captures, pages et commentaires ;
  - un texte intégral du document (pour rédiger l'Executive Summary) ;
  - un brouillon de note Markdown (frontmatter, Executive Summary à rédiger, sections, captures).

Dépendance : PyMuPDF (`pip install pymupdf`). Aucun chemin personnel n'est codé en dur.

Exemple :
  python extract_highlights.py article.pdf --vault-root /chemin/du/vault \
      --note-title "Titre de la note" --author "Prénom NOM" \
      --source "https://exemple.org/article" --tags source/pdf ia/llm
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

try:
    import pymupdf as fitz  # PyMuPDF >= 1.24
except ImportError:  # anciennes versions
    import fitz

ZOOM = 3.0
PAD = 8.0                 # marge blanche autour du texte, en points PDF
MAX_CROP_RATIO = 0.45     # hauteur maximale d'un crop, en fraction de la page
MARGIN_BAND = 0.12        # bandes haute et basse examinées pour en-têtes / pieds
HIGHLIGHT_TYPES = (
    fitz.PDF_ANNOT_HIGHLIGHT,
    fitz.PDF_ANNOT_UNDERLINE,
    fitz.PDF_ANNOT_SQUIGGLY,
)
NOISE_WORDS = re.compile(
    r"cookie|consent|accept(er)? (all|tout)|tout accepter|tout refuser|"
    r"privacy settings|paramètres de confidentialité|gérer (mes|les) préférences",
    re.I,
)


# ----------------------------------------------------------------- utilitaires
def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return text or "note"


def clean_title(text: str) -> str:
    """Titre propre : pas de HTML, espaces normalisés, pas de numéro de page."""
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\s+", " ", text).strip(" \t\n#*")
    return text


def norm_noise(text: str) -> str:
    return re.sub(r"\d+", "#", re.sub(r"\s+", " ", text.strip().lower()))


def overlap_1d(a0, a1, b0, b1) -> float:
    return max(0.0, min(a1, b1) - max(a0, b0))


def in_noise(bbox, rects) -> bool:
    """Vrai si la ligne est vraiment dans une zone exclue (tolérance de 30 % de sa hauteur)."""
    return any(
        overlap_1d(bbox.x0, bbox.x1, r.x0, r.x1) > 1
        and overlap_1d(bbox.y0, bbox.y1, r.y0, r.y1) > 0.3 * bbox.height
        for r in rects
    )


# ------------------------------------------------------------- lecture de page
def page_lines(page: "fitz.Page") -> list[dict]:
    lines = []
    for b_no, block in enumerate(page.get_text("dict")["blocks"]):
        if block.get("type") != 0:
            continue
        for line in block["lines"]:
            spans = [s for s in line["spans"] if s["text"].strip()]
            if not spans:
                continue
            text = "".join(s["text"] for s in spans).strip()
            size = max(s["size"] for s in spans)
            bold = all((s["flags"] & 16) or "bold" in s["font"].lower() for s in spans)
            lines.append(
                dict(bbox=fitz.Rect(line["bbox"]), text=text, size=round(size, 1),
                     bold=bool(bold), block=b_no, chars=len(text))
            )
    return lines


def find_noise_rects(doc: "fitz.Document", all_lines: list[list[dict]]) -> list[list["fitz.Rect"]]:
    """Rectangles à exclure par page : en-têtes, pieds de page, numéros, bandeaux cookies."""
    n = len(doc)
    counter: Counter = Counter()
    for pno, lines in enumerate(all_lines):
        h = doc[pno].rect.height
        seen = set()
        for ln in lines:
            y = ln["bbox"].y0
            if y < h * MARGIN_BAND or ln["bbox"].y1 > h * (1 - MARGIN_BAND):
                seen.add(norm_noise(ln["text"]))
        counter.update(seen)
    out: list[list[fitz.Rect]] = []
    for pno, lines in enumerate(all_lines):
        h = doc[pno].rect.height
        rects = []
        drawings = doc[pno].get_drawings() if any(NOISE_WORDS.search(l["text"]) for l in lines) else []
        for ln in lines:
            in_band = ln["bbox"].y0 < h * MARGIN_BAND or ln["bbox"].y1 > h * (1 - MARGIN_BAND)
            key = norm_noise(ln["text"])
            only_number = bool(re.fullmatch(r"(page |p\. ?)?[#\-– /]*(sur|of)?[#\- /]*", key))
            repeated = n >= 3 and counter[key] >= max(2, 0.4 * n)
            if (in_band and (repeated or only_number)) or NOISE_WORDS.search(ln["text"]):
                r = fitz.Rect(ln["bbox"])
                if NOISE_WORDS.search(ln["text"]):
                    # un bandeau est souvent un rectangle de fond : on exclut tout le rectangle
                    for d in drawings:
                        dr = fitz.Rect(d["rect"])
                        if d.get("fill") is not None and dr.contains(r) and dr.height < 0.3 * h:
                            r |= dr
                rects.append(r)
        out.append(rects)
    return out


def split_paragraphs(lines: list[dict]) -> list[list[dict]]:
    """Découpe en paragraphes (ordre de lecture natif du PDF)."""
    paras: list[list[dict]] = []
    for ln in lines:
        if paras:
            prev = paras[-1][-1]
            gap = ln["bbox"].y0 - prev["bbox"].y1
            same_col = overlap_1d(ln["bbox"].x0, ln["bbox"].x1, prev["bbox"].x0, prev["bbox"].x1) > 0
            lh = max(prev["bbox"].height, 1)
            if ln["block"] == prev["block"] and same_col and -lh <= gap <= 0.5 * lh \
                    and abs(ln["size"] - prev["size"]) < 0.6:
                paras[-1].append(ln)
                continue
        paras.append([ln])
    return paras


# --------------------------------------------------------------------- titres
def toc_headings(doc) -> list[dict]:
    heads = []
    for level, title, page, dest in doc.get_toc(simple=False):
        if page < 1:
            continue
        y = 0.0
        if isinstance(dest, dict) and "to" in dest and dest["to"] is not None:
            y = float(dest["to"].y)
        heads.append(dict(level=level, title=clean_title(title), page=page - 1, y=y))
    return [h for h in heads if h["title"]]


def font_headings(doc, all_lines: list[list[dict]], noise: list[list["fitz.Rect"]]) -> list[dict]:
    sizes: Counter = Counter()
    for lines in all_lines:
        for ln in lines:
            sizes[ln["size"]] += ln["chars"]
    if not sizes:
        return []
    body = sizes.most_common(1)[0][0]
    heads: list[dict] = []
    for pno, lines in enumerate(all_lines):
        skip = noise[pno]
        cur = None
        for ln in lines:
            if in_noise(ln["bbox"], skip):
                continue
            is_head = len(ln["text"]) <= 120 and (
                ln["size"] >= body * 1.15 or (ln["bold"] and ln["size"] >= body and len(ln["text"]) <= 80)
            )
            if is_head and not re.fullmatch(r"[\d\W]+", ln["text"]):
                if cur and cur["size"] == ln["size"] and cur["block"] == ln["block"]:
                    cur["title"] += " " + ln["text"]
                else:
                    cur = dict(level=1, title=ln["text"], page=pno, y=ln["bbox"].y0,
                               size=ln["size"], block=ln["block"])
                    heads.append(cur)
            else:
                cur = None
    # niveau : plus grande taille = niveau 1
    order = sorted({h["size"] for h in heads}, reverse=True)
    for h in heads:
        h["level"] = order.index(h["size"]) + 1
        h["title"] = clean_title(h["title"])
    return [h for h in heads if h["title"]]


# ------------------------------------------------------------ surlignages
def annot_rects(annot) -> list["fitz.Rect"]:
    v = annot.vertices
    if v and len(v) >= 4:
        rects = []
        for i in range(0, len(v) - 3, 4):
            pts = v[i:i + 4]
            rects.append(fitz.Rect(min(p[0] for p in pts), min(p[1] for p in pts),
                                   max(p[0] for p in pts), max(p[1] for p in pts)))
        return rects
    return [fitz.Rect(annot.rect)]


def collect_highlights(page) -> tuple[list[dict], list[dict]]:
    highs, notes = [], []
    for a in page.annots() or []:
        content = (a.info.get("content") or "").strip()
        if a.type[0] in HIGHLIGHT_TYPES:
            highs.append(dict(rects=annot_rects(a), comment=content))
        elif a.type[0] in (fitz.PDF_ANNOT_TEXT, fitz.PDF_ANNOT_FREE_TEXT) and content:
            notes.append(dict(rect=fitz.Rect(a.rect), comment=content))
    return highs, notes


def line_hit(line_bbox, rect) -> bool:
    inter_h = overlap_1d(line_bbox.y0, line_bbox.y1, rect.y0, rect.y1)
    inter_w = overlap_1d(line_bbox.x0, line_bbox.x1, rect.x0, rect.x1)
    return inter_w > 1 and inter_h >= 0.35 * min(line_bbox.height, max(rect.height, 1))


# --------------------------------------------------------------------- crops
def build_clusters(page, lines, noise_rects, highs, notes):
    usable = [ln for ln in lines if not in_noise(ln["bbox"], noise_rects)]
    paras = split_paragraphs(usable)
    para_hits: dict[int, set[int]] = {}
    para_comments: dict[int, list[str]] = {}
    for h in highs:
        for r in h["rects"]:
            for pi, para in enumerate(paras):
                for li, ln in enumerate(para):
                    if line_hit(ln["bbox"], r):
                        para_hits.setdefault(pi, set()).add(li)
                        if h["comment"]:
                            para_comments.setdefault(pi, [])
                            if h["comment"] not in para_comments[pi]:
                                para_comments[pi].append(h["comment"])
    # regroupement : paragraphes surlignés consécutifs dans la même colonne
    groups: list[list[int]] = []
    for pi in sorted(para_hits):
        if groups:
            last = groups[-1][-1]
            a = fitz.Rect(paras[last][0]["bbox"])
            b = fitz.Rect(paras[pi][0]["bbox"])
            if pi == last + 1 and overlap_1d(a.x0, a.x1, b.x0, b.x1) > 0.5 * min(a.width, b.width):
                top = min(ln["bbox"].y0 for p in groups[-1] for ln in paras[p])
                bot = max(ln["bbox"].y1 for ln in paras[pi])
                if bot - top <= MAX_CROP_RATIO * page.rect.height:
                    groups[-1].append(pi)
                    continue
        groups.append([pi])

    clusters = []
    for g in groups:
        glines = [ln for p in g for ln in paras[p]]
        # paragraphe trop haut : on garde les lignes surlignées ± 3 lignes
        if max(ln["bbox"].y1 for ln in glines) - min(ln["bbox"].y0 for ln in glines) > MAX_CROP_RATIO * page.rect.height:
            idx = [i for i, ln in enumerate(glines)
                   if any(line_hit(ln["bbox"], r) for h in highs for r in h["rects"])]
            glines = glines[max(0, min(idx) - 3): max(idx) + 4]
        x0 = min(ln["bbox"].x0 for ln in glines)
        x1 = max(ln["bbox"].x1 for ln in glines)
        y0 = min(ln["bbox"].y0 for ln in glines)
        y1 = max(ln["bbox"].y1 for ln in glines)
        # largeur de la colonne : toutes les lignes qui chevauchent la plage horizontale
        for ln in usable:
            if overlap_1d(ln["bbox"].x0, ln["bbox"].x1, x0, x1) > 0.5 * min(ln["bbox"].width, x1 - x0):
                x0, x1 = min(x0, ln["bbox"].x0), max(x1, ln["bbox"].x1)
        clip = fitz.Rect(x0 - PAD, y0 - PAD, x1 + PAD, y1 + PAD)
        # ne jamais empiéter sur un en-tête, un pied de page ou un bandeau
        for r in noise_rects:
            if r.x1 > clip.x0 and r.x0 < clip.x1:
                if r.y1 <= y0 + 1 and r.y1 > clip.y0:
                    clip.y0 = r.y1 + 1
                elif r.y0 >= y1 - 1 and r.y0 < clip.y1:
                    clip.y1 = r.y0 - 1
        clip &= page.rect
        comments = [c for p in g for c in para_comments.get(p, [])]
        for n in notes:
            if n["rect"].intersects(clip) and n["comment"] not in comments:
                comments.append(n["comment"])
        clusters.append(dict(clip=clip, comments=comments))
    clusters.sort(key=lambda c: (c["clip"].y0, c["clip"].x0))
    return clusters


# -------------------------------------------------------------------- sections
def section_for(headings, pno, y):
    chosen = None
    for h in headings:
        if (h["page"], h["y"]) <= (pno, y + 2):
            chosen = h
        else:
            break
    return chosen


def yaml_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--vault-root", required=True, help="Racine du vault (contient assets/)")
    ap.add_argument("--note-title", help="Titre de la note (défaut : métadonnées ou nom du PDF)")
    ap.add_argument("--author", help="Auteur (défaut : métadonnées du PDF)")
    ap.add_argument("--source", default="", help="URL ou référence de la source")
    ap.add_argument("--date", default=dt.date.today().isoformat(), help="YYYY-MM-DD")
    ap.add_argument("--tags", nargs="*", default=["source/pdf"])
    ap.add_argument("--out-dir", default=None, help="Dossier de travail (défaut : ./pdf-highlights-out)")
    args = ap.parse_args()

    pdf = Path(args.pdf)
    doc = fitz.open(pdf)
    meta = doc.metadata or {}
    title = args.note_title or clean_title(meta.get("title") or "") or pdf.stem.replace("_", " ")
    author = args.author or clean_title(meta.get("author") or "") or "Inconnu"
    slug = slugify(title)
    vault = Path(args.vault_root)
    assets = vault / "assets" / slug
    assets.mkdir(parents=True, exist_ok=True)
    work = Path(args.out_dir or "pdf-highlights-out")
    work.mkdir(parents=True, exist_ok=True)

    all_lines = [page_lines(p) for p in doc]
    noise = find_noise_rects(doc, all_lines)
    toc = toc_headings(doc)
    headings = toc or font_headings(doc, all_lines, noise)
    headings.sort(key=lambda h: (h["page"], h["y"]))
    # on ne garde que les niveaux 1 et 2 pour le classement
    headings = [h for h in headings if h["level"] <= 2]
    heading_mode = "table des matières" if toc else "styles de police"

    sections: list[dict] = []
    by_title: dict[str, dict] = {}
    count = 0
    for pno, page in enumerate(doc):
        highs, notes = collect_highlights(page)
        if not highs:
            continue
        for cl in build_clusters(page, all_lines[pno], noise[pno], highs, notes):
            count += 1
            clip = cl["clip"]
            fname = f"{slug}-p{pno + 1:02d}-{count:02d}.png"
            pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip, annots=True)
            pix.save(str(assets / fname))
            head = section_for(headings, pno, clip.y0)
            sec_title = head["title"] if head else "Introduction"
            sec = by_title.get(sec_title)
            if sec is None:
                sec = dict(title=sec_title, captures=[])
                by_title[sec_title] = sec
                sections.append(sec)
            sec["captures"].append(dict(
                file=fname, embed=f"assets/{slug}/{fname}", page=pno + 1,
                comment=" ".join(cl["comments"]).strip(),
                clip=[round(v, 1) for v in clip],
                size_px=[pix.width, pix.height],
            ))

    # texte intégral pour l'Executive Summary
    full_text = "\n\n".join(p.get_text("text") for p in doc)
    (work / "document-text.txt").write_text(full_text, encoding="utf-8")

    result = dict(title=title, author=author, source=args.source, date=args.date,
                  slug=slug, assets_dir=f"assets/{slug}", heading_mode=heading_mode,
                  sections=sections)
    (work / "highlights.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    # brouillon de note
    md = ["---", f"title: {yaml_str(title)}", f"author: {yaml_str(author)}",
          f"source: {yaml_str(args.source)}", f"date: {args.date}", "tags:"]
    md += [f"  - {t}" for t in args.tags]
    md += ["---", "", "## Executive Summary", "", "<!-- À RÉDIGER : 150 mots maximum, en français -->", ""]
    for sec in sections:
        md += [f"## {sec['title']}", ""]
        for c in sec["captures"]:
            md += [f"![[{c['embed']}]]", f"*(p. {c['page']})*", ""]
            if c["comment"]:
                md += ["> [!note] Commentaire", "> " + c["comment"].replace("\n", "\n> "), ""]
            else:
                md += ["> [!note]- Commentaire", "> *Ton commentaire ici…*", ""]
    (work / "note-draft.md").write_text("\n".join(md), encoding="utf-8")

    print(f"{count} capture(s) -> {assets}")
    print(f"Brouillon : {work / 'note-draft.md'} | JSON : {work / 'highlights.json'} | Texte : {work / 'document-text.txt'}")
    if count == 0:
        print("Aucun surlignage trouvé dans ce PDF.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
