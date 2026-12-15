#!/usr/bin/env python3
"""Split the Fallout 2 modding documents into sections and verify the split.

Run: python skill-build/tools/split_docs.py, then index_docs.py
F2_WORKSPACE is the folder with the source clones. Default: the folder above this repo.

Writes:
  _research/extract/sections/<group>__<doc-slug>/<nnn>-<heading-slug>.md
  _research/extract/sections/_manifest.json   (metadata read by index_docs.py)

Section files are exact slices of the source document. Nothing is rewritten.
"""

import json
import os
import re
import shutil
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(os.environ.get("F2_WORKSPACE") or Path(__file__).resolve().parents[3])
EXTRACT_DIR = ROOT / "_research" / "extract"
SECTIONS_DIR = EXTRACT_DIR / "sections"
MANIFEST_PATH = SECTIONS_DIR / "_manifest.json"

MERGE_BELOW_CHARS = 300
SPLIT_OVER_CHARS = 15000
PARAGRAPH_TARGET_CHARS = 8000

EXCLUDED_SCRAPED = {"Scripting-Getting-started (1).md", "tips-from-web.md"}
EXCLUDED_FALLOUT2_PAGES = {"fo1in2.md"}
TRANSCRIPT_NAME = "youtube transcripts.md"

HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t#]*$")
FENCE_RE = re.compile(r"^[ \t]{0,3}(```|~~~)")

# Keyword rules for topics. A topic is assigned when its pattern hits total
# at least 2 times in the section, or once in the heading.
TOPIC_RULES = {
    "ssl-language": [
        r"\bSSL\b", r"\bpreprocessor\b", r"#define\b", r"#include\b", r"#ifdef\b",
        r"#ifndef\b", r"#endif\b", r"\bsyntax\b", r"\boperators?\b", r"\bsslc\b",
        r"\bcompiler\b", r"\bdata types?\b", r"\bfloat\b", r"\bstring literals?\b",
        r"\bexport procedure", r"\bforward declaration", r"\bprototype\b", r"\bwhile loop\b",
    ],
    "script-model": [
        r"\bscript types?\b", r"\bprocedures?\b", r"\bglobal variables?\b",
        r"\blocal variables?\b", r"\b\w+_p_proc\b", r"\bspatial\b", r"\bpre-?map\b",
        r"\bsystem scripts?\b", r"\bmap scripts?\b", r"\bcritter scripts?\b",
        r"\bitem scripts?\b", r"\bobject scripts?\b", r"\bscripts?\.lst\b", r"\.pro\b",
        r"\bgvars?\b", r"\bmvars?\b",
    ],
    "dialogue-msg": [
        r"\bdialog(?:ue)?\b", r"\bbarter", r"\bskill checks?\b", r"\.msg\b", r"\bgossip",
        r"\btalk_p_proc\b", r"\bresponses?\b", r"\breply\b", r"\bmessage (?:files?|lists?)\b",
    ],
    "sfall-ce": [
        r"\bsfall\b", r"\bglobal scripts?\b", r"\bhooks?\b", r"\barrays?\b",
        r"\bmetarules?\b", r"\bsfall_\w+", r"\bset_sfall\w*", r"\bget_sfall\w*",
    ],
    "data-config": [
        r"\.pro\b", r"\.lst\b", r"\.map\b", r"\.gam\b", r"\.cfg\b", r"\.ini\b",
        r"\bload order\b", r"\bworld ?map\b", r"\bparty\b", r"\bai\.txt\b", r"\bai packets?\b",
        r"\bcritter\.dat\b", r"\bmaster\.dat\b", r"\bcontent\.cfg\b", r"\bfallout\.cfg\b",
        r"\bdata folder\b",
    ],
    "tools": [
        r"\bcompilers?\b", r"\bmapper\b", r"\beditors?\b", r"\bFSE\b", r"\bsetup\b",
        r"\bdecompil\w*", r"\bint2ssl\b", r"\bsfall_script_editor\b", r"\bfpattern\b",
        r"\bdat ?tool\b", r"\bfile manager\b", r"\bsslc\.exe\b",
    ],
    "recipes": [
        r"\bhow to\b", r"\bhow-to\b", r"\btutorial\b", r"\bstep \d+\b", r"\bstep by step\b",
        r"\bexamples?\b", r"\b(?:make|making|create|creating) an? (?:npc|quest|shop|item|perk|event)\b",
    ],
    "pitfalls": [
        r"\bbugs?\b", r"\btraps?\b", r"\bpitfalls?\b", r"\bcrash\w*", r"\berrors?\b",
        r"\bwarnings?\b", r"\bgotchas?\b", r"\bdoes ?n'?o?t work\b", r"\bcareful\b",
        r"\bcaution\b", r"\bsymptoms?\b", r"\bproblems?\b", r"\bcorrupt\w*", r"\bmust not\b",
    ],
}
TOPIC_PATTERNS = {topic: [re.compile(p, re.IGNORECASE) for p in pats]
                  for topic, pats in TOPIC_RULES.items()}

FO1_RE = re.compile(r"fallout\s?1\b|\bFO1\b|fallout one\b", re.IGNORECASE)
FO2_RE = re.compile(r"fallout\s?2\b|\bFO2\b|fallout two\b", re.IGNORECASE)


@dataclass
class Piece:
    start: int  # first line index (inclusive)
    end: int    # last line index (exclusive)
    level: int  # heading level, 0 when the piece has no heading
    title: str


def read_lines(path: Path):
    text = path.read_bytes().decode("utf-8")
    parts = text.split("\n")
    lines = [part + "\n" for part in parts[:-1]]
    if parts[-1]:
        lines.append(parts[-1])
    return text, lines


def find_headings(lines):
    """Return {line index: (level, text)} for ATX headings outside code fences."""
    heads = {}
    in_fence = False
    for index, raw in enumerate(lines):
        line = raw.rstrip("\r\n")
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = HEADING_RE.match(line)
        if match:
            heads[index] = (len(match.group(1)), match.group(2).strip())
    return heads


def size(lines, start, end):
    return sum(len(line) for line in lines[start:end])


def primary_level(heads):
    counts = Counter(level for level, _ in heads.values())
    repeated = sorted(level for level, count in counts.items() if count >= 2)
    if repeated:
        return repeated[0]
    if counts:
        return min(counts)
    return None


def pieces_from_cuts(heads, start, end, own_title, own_level, cuts):
    bounds = [start] + cuts + [end]
    pieces = []
    for k in range(len(bounds) - 1):
        piece_start, piece_end = bounds[k], bounds[k + 1]
        if k == 0:
            pieces.append(Piece(piece_start, piece_end, own_level, own_title))
        else:
            level, title = heads[piece_start]
            pieces.append(Piece(piece_start, piece_end, level, title))
    return pieces


def paragraph_split(lines, piece):
    """Split at blank-line borders near PARAGRAPH_TARGET_CHARS. Long lines are cut too."""
    blocks = []
    block_start = piece.start
    for i in range(piece.start, piece.end):
        if lines[i].strip() == "":
            blocks.append((block_start, i + 1))
            block_start = i + 1
    if block_start < piece.end:
        blocks.append((block_start, piece.end))

    expanded = []
    for block_s, block_e in blocks:
        if size(lines, block_s, block_e) <= PARAGRAPH_TARGET_CHARS:
            expanded.append((block_s, block_e))
            continue
        chunk_s, acc = block_s, 0
        for i in range(block_s, block_e):
            length = len(lines[i])
            if acc + length > PARAGRAPH_TARGET_CHARS and i > chunk_s:
                expanded.append((chunk_s, i))
                chunk_s, acc = i, 0
            acc += length
        expanded.append((chunk_s, block_e))

    packed = []
    cur_s = cur_e = None
    for s, e in expanded:
        if cur_s is None:
            cur_s, cur_e = s, e
        elif size(lines, cur_s, e) > PARAGRAPH_TARGET_CHARS:
            packed.append((cur_s, cur_e))
            cur_s, cur_e = s, e
        else:
            cur_e = e
    if cur_s is not None:
        packed.append((cur_s, cur_e))

    return [Piece(s, e, piece.level, f"{piece.title} (part {k + 1})")
            for k, (s, e) in enumerate(packed)]


def split_big(lines, heads, piece):
    if size(lines, piece.start, piece.end) <= SPLIT_OVER_CHARS:
        return [piece]
    deeper = [(i, heads[i][0]) for i in heads
              if piece.start < i < piece.end and heads[i][0] > piece.level]
    if not deeper:
        return paragraph_split(lines, piece)
    deepest_needed = min(level for _, level in deeper)
    cuts = sorted(i for i, level in deeper if level == deepest_needed)
    result = []
    for sub in pieces_from_cuts(heads, piece.start, piece.end, piece.title, piece.level, cuts):
        result.extend(split_big(lines, heads, sub))
    return result


def merge_small(lines, pieces):
    merged = []
    for piece in pieces:
        if merged and size(lines, piece.start, piece.end) < MERGE_BELOW_CHARS:
            prev = merged[-1]
            merged[-1] = Piece(prev.start, piece.end, prev.level, prev.title)
        else:
            merged.append(piece)
    if len(merged) > 1 and size(lines, merged[0].start, merged[0].end) < MERGE_BELOW_CHARS:
        first, nxt = merged[0], merged[1]
        merged = [Piece(first.start, nxt.end, nxt.level, nxt.title)] + merged[2:]
    return merged


def segment(lines, heads, doc_title):
    level = primary_level(heads)
    if level is None:
        top = [Piece(0, len(lines), 0, doc_title)]
    else:
        cuts = sorted(i for i, (lvl, _) in heads.items() if lvl == level and i > 0)
        if 0 in heads and heads[0][0] == level:
            own_title, own_level = heads[0][1], level
        else:
            own_title, own_level = doc_title, 0
        top = pieces_from_cuts(heads, 0, len(lines), own_title, own_level, cuts)

    pieces = top
    for _ in range(6):
        pieces = merge_small(lines, pieces)
        next_pieces, changed = [], False
        for piece in pieces:
            if size(lines, piece.start, piece.end) > SPLIT_OVER_CHARS:
                next_pieces.extend(split_big(lines, heads, piece))
                changed = True
            else:
                next_pieces.append(piece)
        pieces = next_pieces
        if not changed:
            break
    return merge_small(lines, pieces)


def clean_title(text):
    """Strip markdown links, wiki edit links and escapes from a heading for titles and slugs."""
    text = re.sub(r"\[\[\]\([^)]*\)\]", "", text)
    text = re.sub(r"\[\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\\?\[\\?\]", "", text)
    text = text.replace("\\", "")
    return " ".join(text.split())


def slugify(text, limit=60):
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")[:limit].strip("-")
    return slug or "section"


def fo1_flag(text):
    fo1_hits = len(FO1_RE.findall(text))
    fo2_hits = len(FO2_RE.findall(text))
    if fo1_hits == 0:
        return "no"
    return "mixed" if fo2_hits else "yes"


def rule_topics(title, text):
    topics = []
    for topic, patterns in TOPIC_PATTERNS.items():
        hits = sum(len(p.findall(text)) for p in patterns)
        title_hit = any(p.search(title) for p in patterns)
        if hits >= 2 or title_hit:
            topics.append(topic)
    return topics


def documents():
    """Yield (group, path, trust)."""
    for path in sorted((ROOT / "scraped-docs").glob("*.md")):
        if path.name in EXCLUDED_SCRAPED:
            continue
        trust = "low" if path.name == TRANSCRIPT_NAME else "medium"
        yield "scraped-docs", path, trust
    for path in sorted((ROOT / "fallout2-docs" / "content" / "pages").glob("*.md")):
        if path.name in EXCLUDED_FALLOUT2_PAGES:
            continue
        yield "fallout2-docs", path, "high"
    for path in sorted((ROOT / "sfall" / "docs").glob("*.md")):
        yield "sfall-docs", path, "high"


def main():
    if SECTIONS_DIR.exists():
        shutil.rmtree(SECTIONS_DIR)
    SECTIONS_DIR.mkdir(parents=True)

    manifest = []
    section_number = 0
    report_lines = []
    all_ok = True

    for group, path, trust in documents():
        text, lines = read_lines(path)
        heads = find_headings(lines)
        doc_title = heads[min(heads)][1] if heads else path.stem

        pieces = segment(lines, heads, doc_title)
        doc_slug = f"{group}__{slugify(path.stem, 80)}"
        doc_dir = SECTIONS_DIR / doc_slug
        doc_dir.mkdir(parents=True, exist_ok=True)

        joined_parts = []
        for index, piece in enumerate(pieces, start=1):
            section_text = "".join(lines[piece.start:piece.end])
            joined_parts.append(section_text)
            section_number += 1
            title = clean_title(piece.title) or clean_title(doc_title) or path.stem
            file_name = f"{index:03d}-{slugify(title)}.md"
            (doc_dir / file_name).write_bytes(section_text.encode("utf-8"))
            manifest.append({
                "id": f"S{section_number:04d}",
                "group": group,
                "doc": f"{group}/{path.name}",
                "doc_dir": doc_slug,
                "file": f"{doc_slug}/{file_name}",
                "title": title,
                "level": piece.level,
                "chars": len(section_text),
                "trust": trust,
                "fo1": fo1_flag(section_text),
                "rule_topics": rule_topics(piece.title, section_text),
                "starts": " ".join(section_text[:400].split()),
            })

        joined = "".join(joined_parts)
        exact = joined == text
        compact_ok = re.sub(r"\s+", "", joined) == re.sub(r"\s+", "", text)
        ok = exact or compact_ok
        all_ok = all_ok and ok
        status = "EXACT" if exact else ("OK (whitespace-only diff)" if compact_ok else "MISMATCH")
        over = sum(1 for p in pieces if size(lines, p.start, p.end) > SPLIT_OVER_CHARS)
        report_lines.append(
            f"{status:28} sections={len(pieces):3d} chars={len(text):7d} over15k={over} {group}/{path.name}"
        )

    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")

    print("\n".join(report_lines))
    print(f"documents={len(report_lines)} sections={section_number}")
    print("ALL DOCUMENTS VERIFIED" if all_ok else "VERIFICATION FAILURES PRESENT")


if __name__ == "__main__":
    main()
