#!/usr/bin/env python3
"""Parse already-downloaded classic Twitter Wayback HTML without networking."""
import argparse
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
from recover_wayback import AUTHOR, AUTHOR_ID, parse_page  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--metadata", required=True)
    ap.add_argument("--raw-dir", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    metadata = {str(r["id"]): r for r in json.load(open(args.metadata, encoding="utf-8")).get("records", [])}
    pages = []
    failures = []
    paths = sorted(glob.glob(os.path.join(args.raw_dir, "probe_*.html")) + glob.glob(os.path.join(args.raw_dir, "wayback_*.html")))
    for path in paths:
        match = re.search(r"(?:probe|wayback)_(\d+)\.html$", path)
        if not match:
            continue
        target_id = match.group(1)
        try:
            body = open(path, "rb").read()
            targets, page_tweets = parse_page(body, target_id)
            target = targets[0] if targets else None
            pages.append({"target_id": target_id, "raw_path": path, "archive_record": (metadata.get(target_id) or {}).get("archive_record"), "target_recovered": bool(target), "target": target, "page_tweets": page_tweets, "foreign_context": [r for r in page_tweets if r.get("author_handle") != AUTHOR or r.get("author_id") != AUTHOR_ID]})
        except Exception as exc:
            failures.append({"target_id": target_id, "raw_path": path, "error": f"{type(exc).__name__}: {exc}"})
    recovered = sum(1 for p in pages if p["target_recovered"])
    foreign = sum(len(p["foreign_context"]) for p in pages)
    state = {"scope": {"input": args.raw_dir, "metadata": args.metadata, "network": "none; local HTML only", "author_handle": AUTHOR, "author_id": AUTHOR_ID, "purpose": "incidental same-author and foreign-author page context"}, "pages": pages, "failures": failures, "stats": {"html_pages": len(pages), "target_recovered": recovered, "target_unrecovered": len(pages) - recovered, "parse_failures": len(failures), "foreign_context_nodes": foreign}}
    tmp = args.output + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, args.output)
    print(json.dumps(state["stats"], sort_keys=True))


if __name__ == "__main__":
    main()
