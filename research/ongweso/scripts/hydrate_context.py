#!/usr/bin/env python3
"""Resumably fetch one-hop parent/quote context for a hydrated status file."""
import argparse
import json
import os
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def slim(a):
    return {k: a.get(k) for k in ("name", "screen_name", "id") if a.get(k) is not None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--raw-dir", default=None)
    ap.add_argument("--max-workers", type=int, default=2)
    args = ap.parse_args()
    source = load(args.input, {})
    refs = {}
    for row in source.get("records", []) + source.get("supplemental_records", []):
        parent = row.get("parent") or {}
        if parent.get("replying_to_status"):
            refs.setdefault(str(parent["replying_to_status"]), []).append({"source_id": row["id"], "relationship": "parent"})
        quote = row.get("quote") or {}
        if quote.get("id"):
            refs.setdefault(str(quote["id"]), []).append({"source_id": row["id"], "relationship": "quote"})
    raw_dir = args.raw_dir or os.path.join(os.path.dirname(args.output), "raw")
    os.makedirs(raw_dir, exist_ok=True)
    state = load(args.output, {})
    known = {str(r["id"]): r for r in state.get("records", []) if r.get("id")}
    failures = {str(r["id"]): r for r in state.get("failures", []) if r.get("id")}

    def fetch(tid):
        raw_path = os.path.join(raw_dir, f"fxtwitter_context_{tid}.json")
        obj = load(raw_path, {})
        if obj.get("code") != 200:
            try:
                url = f"https://api.fxtwitter.com/status/{tid}"
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 audit context hydration"})
                with urllib.request.urlopen(req, timeout=30) as response:
                    body, status = response.read(), response.status
                obj = json.loads(body.decode("utf-8", "replace")); obj["_http_status"] = status; obj["_fetched_url"] = url
                with open(raw_path, "w", encoding="utf-8") as f: json.dump(obj, f, ensure_ascii=False, indent=2); f.write("\n")
            except urllib.error.HTTPError as exc:
                if exc.code == 429:
                    try:
                        body = exc.read(); obj = json.loads(body.decode("utf-8", "replace"))
                    except Exception:
                        obj = {"code": 429, "message": str(exc)}
                    obj["_http_status"], obj["_fetched_url"] = exc.code, url
                    with open(raw_path, "w", encoding="utf-8") as f: json.dump(obj, f, ensure_ascii=False, indent=2); f.write("\n")
                    return tid, None, {"id": tid, "error": "rate_limited", "http_status": exc.code, "raw_path": raw_path}
                return tid, None, {"id": tid, "error": f"HTTPError: {exc}", "http_status": exc.code, "raw_path": raw_path}
            except Exception as exc:
                return tid, None, {"id": tid, "error": f"{type(exc).__name__}: {exc}", "raw_path": raw_path}
        tweet = obj.get("tweet")
        if obj.get("code") != 200 or not tweet or str(tweet.get("id")) != tid:
            return tid, None, {"id": tid, "error": obj.get("message", "invalid response"), "raw_path": raw_path}
        author = tweet.get("author") or {}
        return tid, {"id": tid, "url": tweet.get("url"), "author": slim(author), "timestamp": tweet.get("created_at"), "timestamp_epoch": tweet.get("created_timestamp"), "text": tweet.get("text"), "quote": tweet.get("quote") or tweet.get("quoted_tweet"), "parent": {"replying_to": tweet.get("replying_to"), "replying_to_status": tweet.get("replying_to_status")}, "media": tweet.get("media") or tweet.get("media_extended"), "relationships": refs[tid], "is_ongweso": author.get("screen_name") == "bigblackjacobin"}, None

    def save():
        state.update({"scope": {"input": args.input, "purpose": "one-hop parent and quoted status context", "endpoint": "api.fxtwitter.com/status/{id}", "max_concurrency": args.max_workers}, "captured_at": state.get("captured_at") or datetime.now(timezone.utc).isoformat(), "relationships": refs, "records": sorted(known.values(), key=lambda r: int(r["id"]), reverse=True), "failures": sorted(failures.values(), key=lambda r: int(r["id"]), reverse=True), "stats": {"references": len(refs), "success": len(known), "failure": len(failures)}})
        tmp = args.output + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f: json.dump(state, f, ensure_ascii=False, indent=2); f.write("\n")
        os.replace(tmp, args.output)

    with ThreadPoolExecutor(max_workers=args.max_workers) as pool:
        for future in as_completed([pool.submit(fetch, tid) for tid in sorted(refs, key=int, reverse=True) if tid not in known]):
            tid, row, failure = future.result()
            if row: known[tid] = row; failures.pop(tid, None)
            elif failure: failures[tid] = failure
            save()
            if failure and failure.get("error") == "rate_limited":
                break
    save(); print(json.dumps(state["stats"], sort_keys=True))


if __name__ == "__main__": main()
