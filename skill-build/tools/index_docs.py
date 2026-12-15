#!/usr/bin/env python3
"""Build _research/extract/INDEX.tsv from the split manifest and the manual topic overrides.

Run after split_docs.py: python skill-build/tools/index_docs.py
"""

import collections
import json
import os
from pathlib import Path

ROOT = Path(os.environ.get("F2_WORKSPACE") or Path(__file__).resolve().parents[3])
EXTRACT_DIR = ROOT / "_research" / "extract"
MANIFEST_PATH = EXTRACT_DIR / "sections" / "_manifest.json"
OVERRIDES_PATH = Path(__file__).with_name("topic_overrides.tsv")
INDEX_PATH = EXTRACT_DIR / "INDEX.tsv"
VALID_TOPICS = {"ssl-language", "script-model", "dialogue-msg", "sfall-ce", "data-config",
                "tools", "recipes", "pitfalls", "skip"}


def clean(value):
    return " ".join(str(value).split())


def load_overrides():
    overrides = {}
    for line in OVERRIDES_PATH.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        section_id, topics = line.split("\t")[:2]
        assert section_id not in overrides, f"duplicate override {section_id}"
        overrides[section_id] = [t.strip() for t in topics.split(",") if t.strip()]
    return overrides


def main():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    overrides = load_overrides()
    rows = []
    topic_counts = collections.Counter()
    topic_chars = collections.Counter()
    for entry in manifest:
        topics = overrides.get(entry["id"], entry["rule_topics"])
        assert topics and all(t in VALID_TOPICS for t in topics), (entry["id"], topics)
        topic_list = topics
        for topic in topic_list:
            topic_counts[topic] += 1
            topic_chars[topic] += entry["chars"]
        rows.append([
            f"sections/{entry['file']}",
            entry["group"],
            clean(entry["title"]),
            str(entry["chars"]),
            ",".join(topic_list),
            entry["trust"],
            entry["fo1"],
        ])
    header = ["path", "source", "title", "chars", "topics", "trust", "fo1"]
    lines = ["\t".join(header)] + ["\t".join(row) for row in rows]
    INDEX_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"rows={len(rows)} overrides_applied={sum(1 for e in manifest if e['id'] in overrides)}")
    for topic in sorted(VALID_TOPICS):
        print(f"{topic:14} sections={topic_counts[topic]:4d} chars={topic_chars[topic]:7d}")


if __name__ == "__main__":
    main()
