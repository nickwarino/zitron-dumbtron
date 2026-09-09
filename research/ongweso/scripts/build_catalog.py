"""Build a linked, short-excerpt reading index from locally recovered tweets."""
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / "tweets_hydrated.json").read_text())
records = {r["id"]: r for r in data["records"]}
for r in data.get("supplemental_records", []):
    if r.get("author", {}).get("screen_name", "").lower() == "bigblackjacobin":
        records.setdefault(r["id"], r)
context_path = ROOT / "tweets_context.json"
if context_path.exists():
    context = json.loads(context_path.read_text())
    for r in context.get("records", []):
        if r.get("author", {}).get("screen_name", "").lower() == "bigblackjacobin":
            if r["id"] not in records:
                r["source_record"] = {"query": "one-hop thread/quote context"}
                records[r["id"]] = r
# Additional exact-ID public mirror recoveries from the archival discovery index.
for filename in ("tweets_archive_hydrated.json", "tweets_archive_recent_hydrated.json", "tweets_archive_extra_hydrated.json"):
    path = ROOT / filename
    if path.exists():
        for r in json.loads(path.read_text()).get("records", []):
            if r.get("author", {}).get("screen_name", "").lower() == "bigblackjacobin" and (r.get("text") or r.get("quote") or r.get("media")):
                records.setdefault(str(r["id"]), r)
# Classic Twitter pages can contain an exact requested tweet and incidental thread
# posts. Check each node's author ID and handle independently of the replay URL.
path = ROOT / "tweets_wayback_recovered.json"
if path.exists():
    pages = json.loads(path.read_text()).get("records", [])
    context_pages = ROOT / "tweets_wayback_context.json"
    if context_pages.exists():
        for cp in json.loads(context_pages.read_text()).get("pages", []):
            pages.append({"id":cp["target_id"], "url":cp.get("archive_record",{}).get("archived_tweet_url"), "raw_path":cp.get("raw_path"), "page_tweets":cp.get("page_tweets",[])})
    for page in pages:
        candidates = list(page.get("page_tweets", []))
        candidates.append({"id":page["id"], "text":page.get("text"),
                           "author_handle":page.get("author",{}).get("screen_name"),
                           "author_name":page.get("author",{}).get("name"),
                           "author_id":page.get("author",{}).get("id")})
        for t in candidates:
            rid = str(t.get("id", ""))
            if not rid.isdigit() or (t.get("author_handle") or "").lower() != "bigblackjacobin" or str(t.get("author_id")) != "1135622396" or not t.get("text"):
                continue
            records.setdefault(rid, {"id":rid, "url":f"https://x.com/bigblackjacobin/status/{rid}",
                 "author":{"screen_name":"bigblackjacobin", "id":"1135622396", "name":t.get("author_name")},
                 "text":t["text"], "timestamp_epoch":((int(rid)>>22)+1288834974657)/1000,
                 "archive_url":page["url"], "raw_path":page.get("raw_path"),
                 "source_record":{"query":"author-verified archived Twitter page"}})
# Incidental thread context can precede the requested six-year window.
low=datetime(2020,9,8,7,tzinfo=timezone.utc).timestamp()
high=datetime(2026,9,9,7,tzinfo=timezone.utc).timestamp()
records={rid:r for rid,r in records.items() if low<=((int(rid)>>22)+1288834974657)/1000<high and str(r.get("author",{}).get("id")) == "1135622396"}
rows = sorted(records.values(), key=lambda r: int(r["id"]), reverse=True)
(ROOT / "tweets_recovered.json").write_text(json.dumps({"scope":"Deduplicated author-verified recovered text; incomplete account archive", "count":len(rows), "records":rows},ensure_ascii=False,indent=2)+"\n")
pacific = ZoneInfo("America/Los_Angeles")
curated = set(re.findall(r"bigblackjacobin/status/(\d+)", (ROOT / "TWEET_AUDIT.md").read_text()))
years = Counter()
lines = [
    "# Recovered tweet catalog",
    "",
    "This is a discovery inventory, **not a complete account archive or a count of substantive AI claims**. Includes incidental search matches and replies. Each opening excerpt is limited to 12 words and can itself contain quoted speech. Read the linked post and surrounding thread before attributing a position.",
    "",
    "See [the assessed examples](TWEET_AUDIT.md) and [the broader writing audit](AUDIT.md). Dates use Pacific time; exact UTC timestamps are retained in the data. Full mirrored text and original accessibility observations are separate research records.",
    "",
    f"Recovered posts in this catalog: **{len(rows)}**. Author checked against `bigblackjacobin`. Historical mirror-only excerpts and unavailable IDs are tracked separately in the archive notes.",
    "",
    "| Pacific date | Original post | Opening excerpt (may quote someone else) | Discovery route |",
    "|---|---|---|---|",
]
for r in rows:
    assert r["author"]["screen_name"].lower() == "bigblackjacobin", r["id"]
    dt = datetime.fromtimestamp(((int(r["id"]) >> 22) + 1288834974657) / 1000, timezone.utc).astimezone(pacific)
    years[dt.year] += 1
    words = (r.get("text") or "").split()
    excerpt_limit = 5 if r["id"] in curated else 12
    excerpt = " ".join(words[:excerpt_limit]) + (" …" if len(words) > excerpt_limit else "")
    if not words:
        excerpt = "[No own text returned; inspect media/quoted post]"
    excerpt = excerpt.replace("|", "\\|").replace("<", "&lt;").replace(">", "&gt;")
    route = r.get("source_record", {}).get("query", "additional exact-ID recovery").replace("|", "\\|")
    lines.append(f"| {dt:%Y-%m-%d} | [{r['id']}]({r['url']}) | {excerpt} | {route} |")
lines += ["", "## Coverage by year", "", "These counts describe this recovery only. A missing year does not mean the author was silent.", ""]
for year in range(2020, 2027):
    lines.append(f"- {year}: {years[year]} recovered posts")
(ROOT / "TWEET_CATALOG.md").write_text("\n".join(lines) + "\n")
(ROOT / "tweet_manifest.json").write_text(json.dumps({
    "scope": "Recovered Ongweso posts (including media/quote-only); not a complete feed or a count of AI claims",
    "count": len(rows),
    "with_own_text": sum(bool((r.get("text") or "").strip()) for r in rows),
    "without_own_text": sum(not bool((r.get("text") or "").strip()) for r in rows),
    "counts_by_pacific_year": dict(sorted(years.items())),
    "records": [{"id": r["id"], "url": r["url"], "timestamp_epoch": r["timestamp_epoch"],
                 "discovery": r.get("source_record", {}).get("query", "additional exact-ID recovery")}
                for r in rows],
}, ensure_ascii=False, indent=2) + "\n")
print(json.dumps({"catalog_records": len(rows), "years": dict(sorted(years.items()))}))
