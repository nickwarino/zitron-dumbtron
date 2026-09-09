#!/usr/bin/env python3
"""Fetch and parse a bounded set of old Twitter Wayback replays.

The parser uses the archived classic Twitter ``.tweet`` markup.  It records
the requested target only when the page contains the exact ID and the
archived author handle/user ID; other tweet nodes on the page are retained as
page context and are never attributed to the target.
"""
import argparse
import html as htmlmod
import json
import os
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from lxml import html

AUTHOR = "bigblackjacobin"
AUTHOR_ID = "1135622396"


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def text_from_node(node):
    """Recover link targets instead of classic Twitter's hidden URL fragments."""
    raw = html.tostring(node, encoding="unicode")
    raw = re.sub(r'<a\b[^>]*data-expanded-url=["\']([^"\']+)["\'][^>]*>.*?</a>', lambda m: " " + htmlmod.escape(m.group(1)), raw, flags=re.I | re.S)
    return " ".join(html.fromstring(raw).text_content().split())


def parse_page(body, target_id):
    doc = html.fromstring(body)
    page_tweets = []
    for node in doc.xpath("//div[contains(concat(' ', normalize-space(@class), ' '), ' tweet ')]"):
        rid = node.get("data-tweet-id") or node.get("data-item-id")
        if not rid:
            continue
        text_nodes = node.xpath(".//*[contains(concat(' ', normalize-space(@class), ' '), ' tweet-text ')]")
        text = text_from_node(text_nodes[0]) if text_nodes else None
        row = {"id": str(rid), "author_handle": node.get("data-screen-name"), "author_name": node.get("data-name"), "author_id": node.get("data-user-id"), "text": text}
        page_tweets.append(row)
    targets = [r for r in page_tweets if r["id"] == str(target_id) and r["author_handle"] == AUTHOR and r["author_id"] == AUTHOR_ID]
    return targets, page_tweets


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--metadata", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--raw-dir", required=True)
    ap.add_argument("--limit", type=int, default=10, help="Use 0 for every 2020-21 candidate")
    ap.add_argument("--years", default="2020,2021", help="Comma-separated archive years, or 'all'")
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    meta = load(args.metadata, {})
    candidates = []
    years = None if args.years == "all" else {y.strip() for y in args.years.split(",") if y.strip()}
    for row in meta.get("records", []):
        ar = row.get("archive_record") or {}
        ts = ar.get("archived_timestamp", "")
        if years is not None and ts[:4] not in years or ar.get("archived_statuscode") not in {"200", "302"} or not ar.get("archived_tweet_url"):
            continue
        candidates.append({"id": str(row["id"]), "url": ar["archived_tweet_url"], "archived_timestamp": ts, "archived_length": int(ar.get("archived_length") or 0), "archived_statuscode": ar.get("archived_statuscode")})
    candidates = sorted(candidates, key=lambda r: (-r["archived_length"], r["archived_timestamp"]))
    if args.limit:
        candidates = candidates[: args.limit]
    os.makedirs(args.raw_dir, exist_ok=True)
    state = load(args.output, {})
    records = {str(r["id"]): r for r in state.get("records", []) if r.get("id")}
    failures = {str(r["id"]): r for r in state.get("failures", []) if r.get("id")}

    def save():
        selected_ids = {c["id"] for c in candidates}
        # Preserve pending IDs from an earlier broader checkpoint when a
        # filtered retry is used; successful/failing IDs are removed below.
        prior_unattempted = set(state.get("unattempted_ids", []))
        unattempted = sorted((selected_ids | prior_unattempted) - set(records) - set(failures), key=int)
        selected_recovered = len(selected_ids & set(records))
        selected_failed = len(selected_ids & set(failures))
        state.update({"scope": {"metadata": args.metadata, "selection": "status 200/302 captures sorted by archived_length descending", "years": sorted(years) if years is not None else "all", "limit": args.limit, "author_handle": AUTHOR, "author_id": AUTHOR_ID, "workers": args.workers}, "records": sorted(records.values(), key=lambda r: r["archived_timestamp"]), "failures": sorted(failures.values(), key=lambda r: r.get("archived_timestamp", "")), "unattempted_ids": unattempted, "stats": {"selected": len(candidates), "attempted": selected_recovered + selected_failed, "recovered": selected_recovered, "failure": selected_failed, "unattempted": len(unattempted), "total_recovered": len(records), "total_failures": len(failures)}})
        tmp = args.output + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f: json.dump(state, f, ensure_ascii=False, indent=2); f.write("\n")
        os.replace(tmp, args.output)

    def replay(c):
        rid = c["id"]
        old_path = os.path.join(args.raw_dir, f"probe_{rid}.html")
        path = old_path if os.path.exists(old_path) else os.path.join(args.raw_dir, f"wayback_{rid}.html")
        if not os.path.exists(path):
            try:
                req = urllib.request.Request(c["url"], headers={"User-Agent": "Mozilla/5.0 bounded Wayback replay audit"})
                with urllib.request.urlopen(req, timeout=60) as response: body = response.read(); status = response.status
                with open(path, "wb") as f: f.write(body)
            except Exception as exc:
                return rid, None, {**c, "error": f"{type(exc).__name__}: {exc}", "raw_path": path}
        else:
            body = open(path, "rb").read(); status = "cached"
        try:
            targets, page_tweets = parse_page(body, rid)
        except Exception as exc:
            return rid, None, {**c, "error": f"parse {type(exc).__name__}: {exc}", "raw_path": path}
        if not targets or not targets[0].get("text"):
            return rid, None, {**c, "error": "target ID/author markup not recovered", "raw_path": path, "page_tweet_count": len(page_tweets)}
        return rid, {**c, "raw_path": path, "http_status": status, "text": targets[0]["text"], "author": {"name": targets[0]["author_name"], "screen_name": targets[0]["author_handle"], "id": targets[0]["author_id"]}, "page_tweets": page_tweets}, None

    pending = [c for c in candidates if c["id"] not in records]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for future in as_completed([pool.submit(replay, c) for c in pending]):
            rid, row, failure = future.result()
            if row: records[rid] = row; failures.pop(rid, None)
            elif failure: failures[rid] = failure
            save()
    save(); print(json.dumps(state["stats"], sort_keys=True))


if __name__ == "__main__": main()
