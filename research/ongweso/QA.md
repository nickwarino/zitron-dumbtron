# Archive and attribution QA

This is a static review of `scripts/build_catalog.py`, `scripts/merge_archive_index.py`, `scripts/hydrate_fxtwitter.py`, and the recovered JSON as observed during the hydration run. No network calls or output/script mutations were made for this review.

## Findings for root

### High: enforce the numeric author ID in the hydrator

`hydrate_fxtwitter.py` requires the requested status ID and `screen_name == "bigblackjacobin"`, but it does not require the returned author ID to equal **1135622396**. A handle check is strong, but the audit’s attribution rule is numeric ID plus handle. Add the expected ID to both cached-response and newly fetched-response acceptance checks. The successful hydrated records inspected all had the expected author ID, so this is a preventive code fix rather than an observed accepted mismatch.

The same exact-ID check should be retained: several cached `code: 200` responses were retweet wrappers. For example, requested ID `1788060125468545476` returned tweet ID `1787895881171185876` by `facetedcarapace`, with `reposted_by.id == 1135622396`; requested ID `1321145551958740992` returned tweet ID `1321135091490430981` by `gatamchun`, again with Ongweso as `reposted_by`. These prove a retweet by the account, not authorship. They must never enter the author corpus. The current hydrator rejects them, which is correct; the legacy archive output records them with the misleading failure error `OK`, which should be relabeled `retweet_or_ID_mismatch` and retain `returned_id`, `returned_author`, and `reposted_by` when available.

### Medium: apply exact numeric attribution in catalog joins

`build_catalog.py` checks only `author.screen_name` when importing `tweets_context.json`, `tweets_archive_hydrated.json`, and `tweets_archive_recent_hydrated.json`. Its Wayback-page path correctly checks both handle and ID. Make the other imports require both `screen_name == "bigblackjacobin"` and `id == "1135622396"`; otherwise a same-handle or malformed third-party record could enter the catalog. The hydrated output audits found no accepted mismatch, but the guard should be in the code.

### Medium: distinguish archive index counts from readable posts

`merge_archive_index.py` correctly filters by the status snowflake’s creation timestamp and preserves all captures. Its current `tweets_archive_ids.json` contains **10,710 unique IDs from 76 source pages**, with 11,403 capture rows. This is an index count, not a text-recovered count: the captures include 4,593 status-200 rows, 2,325 status-302 rows, 4,404 rows with status `-`, 33 status-404 rows, 29 status-301 rows, 18 status-429 rows, and one 503. Keep the existing “partial” scope and do not describe 10,710 as posts read or AI claims audited.

`archive_record` is selected by largest `archived_length`. That is a deterministic metadata choice, not evidence that the selected capture is the most readable or earliest. Preserve this caveat in downstream reports. The raw page glob currently skips manifest/input/new-ID JSONs because they lack a `data` list; keep that shape guard if more auxiliary JSON is added.

### Low: use timezone-aware year reporting

The boundary timestamps in both scripts deliberately use 07:00 UTC, which matches Pacific daylight time on the September 8 boundaries. `merge_archive_index.py` also subtracts a fixed seven hours when calculating `creation_years`; that can misclassify statuses near a January year boundary during Pacific standard time. Use `ZoneInfo("America/Los_Angeles")` for presentation-year conversion. The current audit-window inclusion itself is correct because both endpoints are in September.

### Pass: media-only and quoted material are retained safely

`hydrate_fxtwitter.py` preserves `media`, `quote`, and `parent` separately from `text`; `build_catalog.py` imports archive records when any of text, quote, or media exists and prints a no-own-text marker for media-only rows. Inspection found one media-only row in the main hydrated set and 18 in the recent archive set. These should remain in the recovery inventory but must not be counted as text claims. Quoted-post authors are preserved separately and are not counted as Ongweso authors in the inspected normalized records.

### Pass: timestamp integrity

For the inspected hydrated outputs, every record had `timestamp_epoch`; the absolute difference between the timestamp implied by its status snowflake and the returned epoch was under one second. This supports using snowflake dates for window filtering, while retaining the API’s human-readable timestamp for display.

### Operational status is mutable

At review time, `tweets_archive_recent_hydrated.json` reported 790 successes, 1,120 failures, and 799 unattempted out of 2,709 selected IDs; `tweets_archive_hydrated.json` reported 60 successes, 275 failures, and 3,200 unattempted out of 3,535. These are live checkpoints, not final coverage. Do not freeze these numbers into the report until the root hydrator exits and its final `stats` object is re-read.

## Recommended acceptance checks

Before treating the archive as reviewable, rerun static checks that assert every `records[*].author.id` is 1135622396, every normalized `records[*].id` equals the requested status ID, every URL contains that same ID, and every `failures[*]` with a returned tweet exposes the returned ID and author. Report separate totals for index IDs, successful author-verified text/media records, retweet wrappers, 404/401 failures, gateway failures, and unattempted IDs. No category should be silently described as a recovered authored tweet.

## Root follow-up validation

The catalog now requires numeric author ID `1135622396` across every joined source. The mirror hydrator also checks that ID. An offline fixture verified rejection of a matching handle with the wrong numeric author ID and of a different returned status ID. A Wayback fixture verified that exact status ID plus author identity is required. Explicit `reposted_by` matches are reconciled separately in `tweets_reposts.json`, so a returned original author is not relabeled as Ongweso. Whitespace/media-only posts are identified in the catalog and manifest rather than presented as authored text. `RECOVERY_STATUS.md` is the canonical aggregate; earlier agent counts are dated working snapshots.

Final validation: 4,149 JSON files parsed, followed by one exact validated input snapshot copy; all research scripts parsed; all 1,911 authored-post records matched numeric author ID and handle, with unique IDs and matching original URLs. The 2,119 explicit repost event IDs are unique and disjoint from authored-post IDs. The 10,710 archive-index outcomes reconcile exactly. Both newer-ID batches finished with zero unattempted IDs.

Whitespace checks cover authored reports and scripts. Raw downloaded HTML/text is preserved verbatim, including source whitespace.
