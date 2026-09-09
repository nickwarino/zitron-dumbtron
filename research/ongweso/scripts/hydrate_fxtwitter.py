#!/usr/bin/env python3
"""Resumably hydrate exact @bigblackjacobin status IDs through FxTwitter.

Example:
  python3 hydrate_fxtwitter.py --input ../tweets_live.json \
    --output ../tweets_hydrated_live.json --raw-prefix live

The script uses only the public endpoint, two workers by default, writes each
raw response immediately, and atomically checkpoints the normalized output.
It accepts either ``id`` or ``tweet_id`` in input records and never accepts a
response whose status ID or author handle does not match the requested post.
"""
import argparse
import glob
import json
import os
import urllib.error
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

HANDLE = "bigblackjacobin"
AUTHOR_ID = "1135622396"
URL_RE = re.compile(r"(?:https?://)?(?:www\.)?(?:x|twitter)\.com/" + HANDLE + r"/status/(\d+)", re.I)


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def exact_ids(payload):
    rows = payload.get("records", []) if isinstance(payload, dict) else payload
    selected, rejected = {}, []
    for row in rows:
        rid = str(row.get("id") or row.get("tweet_id") or "")
        match = URL_RE.search(str(row.get("url", "")))
        if not rid and match:
            rid = match.group(1)
        if not rid or (match and match.group(1) != rid):
            rejected.append(row)
            continue
        selected.setdefault(rid, row)
    return selected, rejected


def slim_author(author):
    return {k: author.get(k) for k in ("name", "screen_name", "id") if author.get(k) is not None}


def normalize(tweet, source):
    author = tweet.get("author") or {}
    quote = tweet.get("quote") or tweet.get("quoted_tweet")
    if isinstance(quote, dict) and isinstance(quote.get("author"), dict):
        quote = dict(quote)
        quote["author"] = slim_author(quote["author"])
    return {
        "id": str(tweet["id"]),
        "url": tweet.get("url") or f"https://x.com/{author.get('screen_name', 'i')}/status/{tweet['id']}",
        "author": slim_author(author),
        "timestamp": tweet.get("created_at"),
        "timestamp_epoch": tweet.get("created_timestamp"),
        "text": tweet.get("text"),
        "quote": quote,
        "parent": {"replying_to": tweet.get("replying_to"), "replying_to_status": tweet.get("replying_to_status")},
        "media": tweet.get("media") or tweet.get("media_extended"),
        "source_record": source,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--raw-dir", default=None)
    ap.add_argument("--raw-prefix", default="live")
    ap.add_argument("--max-workers", type=int, default=2)
    ap.add_argument("--ascending", action="store_true", help="Request IDs oldest-first")
    args = ap.parse_args()
    payload = load(args.input, {})
    selected, rejected = exact_ids(payload)
    raw_dir = args.raw_dir or os.path.join(os.path.dirname(args.output), "raw")
    os.makedirs(raw_dir, exist_ok=True)
    state = load(args.output, {})
    known = {str(r["id"]): r for r in state.get("records", []) if r.get("id")}
    failures = {str(r["id"]): r for r in state.get("failures", []) if r.get("id")}

    def fetch(rid, source):
        raw_path = os.path.join(raw_dir, f"fxtwitter_{args.raw_prefix}_{rid}.json")
        # Reuse the shared raw cache across live/extra/context prefixes.
        cached_paths = [raw_path] + [p for p in glob.glob(os.path.join(raw_dir, f"fxtwitter_*{rid}.json")) if p != raw_path]
        for cached_path in cached_paths:
            cached = load(cached_path, {})
            tw = cached.get("tweet")
            if cached.get("code") == 200 and tw and str(tw.get("id")) == rid and (tw.get("author") or {}).get("screen_name") == HANDLE and str((tw.get("author") or {}).get("id")) == AUTHOR_ID:
                return rid, normalize(tw, source), None
            if cached.get("code") == 200 and tw:
                return rid, None, {"id": rid, "error": "ID/author mismatch", "returned_id": str(tw.get("id")), "returned_author": (tw.get("author") or {}).get("screen_name"), "raw_path": cached_path}
            if cached.get("_http_status") == 404 or cached.get("code") == 404:
                return rid, None, {"id": rid, "error": cached.get("message", "not found"), "http_status": 404, "raw_path": cached_path}
        url = f"https://api.fxtwitter.com/status/{rid}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 audit hydration"})
            with urllib.request.urlopen(req, timeout=30) as response:
                body, status = response.read(), response.status
            obj = json.loads(body.decode("utf-8", "replace"))
            obj["_http_status"], obj["_fetched_url"] = status, url
            with open(raw_path, "w", encoding="utf-8") as f:
                json.dump(obj, f, ensure_ascii=False, indent=2)
                f.write("\n")
            tw = obj.get("tweet")
            if status == 429 or obj.get("code") == 429:
                return rid, None, {"id": rid, "error": "rate_limited", "raw_path": raw_path}
            if obj.get("code") != 200 or not tw or str(tw.get("id")) != rid or ((tw.get("author") or {}).get("screen_name") != HANDLE or str((tw.get("author") or {}).get("id")) != AUTHOR_ID):
                return rid, None, {"id": rid, "error": "ID/author mismatch" if tw else obj.get("message", "no tweet returned"), "returned_id": str(tw.get("id")) if tw else None, "returned_author": (tw.get("author") or {}).get("screen_name") if tw else None, "raw_path": raw_path}
            return rid, normalize(tw, source), None
        except urllib.error.HTTPError as exc:
            # Preserve a rate-limit body and stop the caller's queue cleanly.
            if exc.code == 429:
                try:
                    body = exc.read()
                    obj = json.loads(body.decode("utf-8", "replace"))
                except Exception:
                    obj = {"code": 429, "message": str(exc)}
                obj["_http_status"], obj["_fetched_url"] = exc.code, url
                with open(raw_path, "w", encoding="utf-8") as f:
                    json.dump(obj, f, ensure_ascii=False, indent=2)
                    f.write("\n")
                return rid, None, {"id": rid, "error": "rate_limited", "http_status": exc.code, "raw_path": raw_path}
            return rid, None, {"id": rid, "error": f"HTTPError: {exc}", "http_status": exc.code, "raw_path": raw_path}
        except Exception as exc:
            return rid, None, {"id": rid, "error": f"{type(exc).__name__}: {exc}", "raw_path": raw_path}

    def save():
        state.update({
            "scope": {"input": args.input, "exact_handle_filter": True, "endpoint": "api.fxtwitter.com/status/{id}", "max_concurrency": args.max_workers, "ascending": args.ascending, "raw_dir": raw_dir},
            "captured_at": state.get("captured_at") or datetime.now(timezone.utc).isoformat(),
            "records": sorted(known.values(), key=lambda r: int(r["id"]), reverse=True),
            "failures": sorted(failures.values(), key=lambda r: int(r["id"]), reverse=True),
            "rejected_input_records": rejected,
            "stats": {"selected_unique": len(selected), "success": len(known), "failure": len(failures), "unattempted": len(set(selected) - set(known) - set(failures)), "rate_limited": any(r.get("error") == "rate_limited" for r in failures.values())},
        })
        tmp = args.output + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, args.output)

    save()
    pending = [rid for rid in sorted(selected, key=int, reverse=not args.ascending) if rid not in known and not (failures.get(rid, {}).get("http_status") in (401,404) or failures.get(rid, {}).get("error") == "ID/author mismatch")]
    with ThreadPoolExecutor(max_workers=args.max_workers) as pool:
        futures = [pool.submit(fetch, rid, selected[rid]) for rid in pending]
        for future in as_completed(futures):
            rid, row, failure = future.result()
            if row:
                known[rid] = row
                failures.pop(rid, None)
            elif failure:
                failures[rid] = failure
            save()
            if failure and failure.get("error") == "rate_limited":
                for other in futures:
                    if not other.done():
                        other.cancel()
                break
    save()
    print(json.dumps(state["stats"], sort_keys=True))


if __name__ == "__main__":
    main()
