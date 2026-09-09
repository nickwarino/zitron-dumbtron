# Recovery coverage and gaps

Snapshot: 2026-09-09T02:02:25.734038+00:00

The saved archive index contains **10,710 distinct status IDs** created within September 8, 2020–September 8, 2026 Pacific. Index pagination remains incomplete. These are not all his tweets, and not all indexed IDs are his authored text.

Across live searches, mirrors and saved pages, the collection recovers **1,911 authored posts** (including media/quote-only posts) and **2,119 explicit repost events**. These totals include discoveries outside the partial archive index.

| Outcome within archive index | Distinct IDs |
|---|---:|
| Own post recovered | 1,748 |
| Explicit repost recovered; original author retained | 2,119 |
| Mirror unavailable (401/404); no text recovered | 1,150 |
| Body recovery not attempted | 2,811 |
| Other unresolved retrieval/attribution | 4 |
| Transport failure; no text recovered | 2,878 |

A failed mirror request does not prove deletion. A failed Wayback connection does not prove that its saved page lacks the text. An explicit repost is a successful recovery even when the mirror returns the original author’s status rather than the requested repost ID. The raw hydration scripts conservatively log that ID mismatch; this reconciliation classifies verified `reposted_by` matches separately.

## Remaining coverage limits

- Whole-account export unavailable; public searches and archival captures are incomplete.
- Broad archive pagination stopped at page 19 with HTTP 502/503. Year and quarter partitions recovered more IDs but also encountered repeated endpoint failures. Saved cursors are in `raw/archive/`.
- Most old Wayback page fetches failed at the transport layer. Some 2020–21 pages and incidental thread posts were recovered from saved HTML; numeric author IDs were checked.
- 2022–23 original text remains especially sparse. Older missing text must not be interpreted as an absence of statements.
- Images and audio have not received a complete OCR/transcription audit. A media-only post can be recovered without its content being interpreted.
- Article inventories include previews and podcast listings. These do not establish a full six-year transcript audit.

See [the tweet audit](TWEET_AUDIT.md), [AI/driving discovery index](AI_DRIVERLESS_INDEX.md), [authored-post catalog](TWEET_CATALOG.md), and [repost catalog](REPOST_CATALOG.md).
