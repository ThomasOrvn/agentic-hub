#!/usr/bin/env python3
"""Vérifie une note « PDF surligné » avant publication.

Usage : python check_note.py <note.md> --vault-root <racine du vault>
Code de sortie 0 si tout est conforme, 1 sinon.
"""
import argparse
import re
import sys
from pathlib import Path

META_PATTERNS = [
    (r"\b\d+\s+(surlignages?|highlights?|annotations?)\b", "nombre de surlignages"),
    (r"#[0-9a-fA-F]{6}\b", "code couleur hex"),
    (r"\b(pymupdf|fitz|acrobat|goodnotes|notability)\b", "nom d'outil"),
    (r"type d'annotation|annotation de type", "type d'annotation"),
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("note")
    ap.add_argument("--vault-root", required=True)
    args = ap.parse_args()
    note = Path(args.note)
    text = note.read_text(encoding="utf-8")
    vault = Path(args.vault_root)
    errors: list[str] = []

    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        errors.append("frontmatter YAML absent")
        front, body = "", text
    else:
        front, body = m.group(1), text[m.end():]
        keys = re.findall(r"^([A-Za-z_]+):", front, re.M)
        if keys != ["title", "author", "source", "date", "tags"]:
            errors.append(f"frontmatter : clés attendues title, author, source, date, tags ; trouvées {keys}")

    body_stripped = body.lstrip()
    if not body_stripped.startswith("## Executive Summary"):
        errors.append("« ## Executive Summary » doit ouvrir la note")
    else:
        summary = re.split(r"\n## ", body_stripped[len("## Executive Summary"):], maxsplit=1)[0]
        words = len(re.findall(r"\w+(?:[''-]\w+)*", summary))
        if "À RÉDIGER" in summary or words == 0:
            errors.append("Executive Summary non rédigé")
        if words > 150:
            errors.append(f"Executive Summary trop long : {words} mots (max 150)")

    for h in re.findall(r"^#{1,6} .*$", body, re.M):
        if "<" in h and ">" in h:
            errors.append(f"HTML dans un titre : {h}")

    embeds = re.findall(r"!\[\[([^\]]+)\]\]", body)
    slug_dirs = {Path(e).parent.as_posix() for e in embeds}
    for e in embeds:
        if not e.startswith("assets/") or e.count("/") != 2:
            errors.append(f"embed hors de assets/<nom-de-la-note>/ : {e}")
        if not (vault / e).is_file():
            errors.append(f"image introuvable : {e}")
    if len(slug_dirs) > 1:
        errors.append(f"plusieurs dossiers d'assets : {sorted(slug_dirs)}")

    sections = re.split(r"^## ", body, flags=re.M)[1:]
    for sec in sections:
        name = sec.splitlines()[0].strip()
        if name == "Executive Summary":
            continue
        if "![[" not in sec:
            errors.append(f"section sans capture : {name}")
        for part in sec.split("![[")[1:]:
            tail = part.split("]]", 1)[1]
            if not re.match(r"\s*\*\(p\. \d+\)\*", tail):
                errors.append(f"capture sans « *(p. X)* » : {part.split(']]')[0]}")
            if not re.search(r"> \[!note\]-? Commentaire", tail.split("![[")[0]):
                errors.append(f"capture sans bloc Commentaire : {part.split(']]')[0]}")

    for pat, label in META_PATTERNS:
        if re.search(pat, body, re.I):
            errors.append(f"méta-contenu interdit ({label})")

    if errors:
        print("\n".join(f"✗ {e}" for e in errors))
        return 1
    print("✓ note conforme")
    return 0


if __name__ == "__main__":
    sys.exit(main())
