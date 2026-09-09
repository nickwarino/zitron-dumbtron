#!/usr/bin/env python3
"""Bounded, resumable XArchive index pagination for one calendar year.

This script saves each raw JSON response before inspecting the next cursor.
It stores only XArchive index metadata; it does not fetch tweet bodies.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw" / "archive"
MANIFEST = RAW / "xarchive_year_partitions_manifest.json"
ENDPOINT = "https://xarchive.net/api/archive"


def load_manifest() -> dict:
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text())
    return {"username": "bigblackjacobin", "years": {}}


def save_manifest(data: dict) -> None:
    MANIFEST.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("year", type=int, choices=(2021, 2022, 2023))
    ap.add_argument("--max-pages", type=int, default=100)
    args = ap.parse_args()
    year = str(args.year)
    start = f"{year}-01-01"
    end = f"{args.year}-12-31"
    manifest = load_manifest()
    state = manifest["years"].setdefault(year, {
        "timestamp_from": start,
        "timestamp_to": end,
        "next_page": 1,
        "resumption_key": None,
        "status": "not_started",
        "pages": [],
    })
    page = int(state.get("next_page", 1))
    cursor = state.get("resumption_key")
    state["status"] = "running"
    save_manifest(manifest)

    for _ in range(args.max_pages):
        params = {
            "username": "bigblackjacobin",
            "timestampFrom": start,
            "timestampTo": end,
            "unique": "true",
            "limit": "200",
        }
        if cursor:
            params["resumptionKey"] = cursor
        url = ENDPOINT + "?" + urlencode(params)
        out = RAW / f"{year}_page{page}.json"
        last_error = None
        for attempt in range(2):
            try:
                req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urlopen(req, timeout=45) as response:
                    body = response.read()
                # Save immediately, before parsing or requesting another page.
                out.write_bytes(body)
                payload = json.loads(body)
                last_error = None
                break
            except Exception as exc:  # bounded retry: one retry, then stop
                last_error = repr(exc)
                if attempt == 0:
                    time.sleep(2)
        if last_error:
            state["status"] = "stopped_error"
            state["last_error"] = last_error
            state["failed_url"] = url
            save_manifest(manifest)
            print(f"STOP {year} page {page}: {last_error}")
            return 2

        meta = payload.get("meta", {})
        rows = payload.get("data", [])
        next_cursor = meta.get("resumptionKey")
        state["pages"].append({
            "page": page,
            "file": str(out.relative_to(ROOT.parent)),
            "rows": len(rows),
            "first_timestamp": rows[0].get("archived_timestamp") if rows else None,
            "last_timestamp": rows[-1].get("archived_timestamp") if rows else None,
            "resumption_key_present": bool(next_cursor),
        })
        state["rows"] = sum(p["rows"] for p in state["pages"])
        state["next_page"] = page + 1
        state["resumption_key"] = next_cursor
        state["last_url"] = url
        save_manifest(manifest)
        print(f"SAVED {year} page {page}: {len(rows)} rows; next={bool(next_cursor)}")
        if not rows or not next_cursor or len(rows) < 200:
            state["status"] = "complete"
            save_manifest(manifest)
            return 0
        cursor = next_cursor
        page += 1
    state["status"] = "stopped_page_limit"
    save_manifest(manifest)
    print(f"STOP {year}: max-pages reached")
    return 3


if __name__ == "__main__":
    raise SystemExit(main())
