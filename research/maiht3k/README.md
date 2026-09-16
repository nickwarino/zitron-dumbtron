# MAIHT3k transcript archive and capability-claims review

Snapshot: September 16, 2026. Read [the chronological report](REPORT.md).

The local archive contains all 87 entries identified in the official podcast feed: numbered episodes 1–84 and three specials. It includes 86 HTML transcripts and official VTT captions for episode 81, which had no downloadable Buzzsprout transcript. About 913,000 words are preserved. The report contains 32 assessed claims and arguments, with qualifications and evidence links.

The transcript download is complete for that inventory. The claim audit is a broad first pass: automated corpus screening, chronological review of selected passages, and targeted contextual and source checks. It is **not an exhaustive reading or fact-check of every sentence**. An episode with no listed finding has not been certified accurate. Automatic candidate matches include guests, quotations and false positives; they are not findings.

## Contents

| File | Purpose |
|---|---|
| `REPORT.md` | Chronological analysis, short quotations, sources and qualifications |
| `findings.json` | Structured findings and primary-source references |
| `coverage.csv` | One row per feed entry, dates, source URL, hash and review status |
| `maiht3k-transcripts.zip` | Portable local package of all transcripts and research outputs |
| `all-transcripts-chronological.txt` | Complete transcripts in date order |
| `transcripts/` | Individual normalized transcripts |
| `raw/` | Original source downloads, feed and discovery snapshots |
| `inventory.json` | Full feed metadata and download manifest |
| `review/candidates.json` | Search leads with surrounding passages; automatic speaker labels may be wrong |

Dates normally mean recording dates in episode titles. Publication dates are preserved separately. The compilation without a recording date uses its publication date. Source titles give episodes 19 and 20 the same recording date; this is preserved rather than guessed. Older transcripts lack timestamps, so the report gives local line numbers. Transcripts are not corrected to match what a speaker might have intended.

Full third-party texts and the ZIP remain local and are ignored by Git, consistent with this repository's existing corpus policy. The small review, coverage ledger and scripts can be versioned without redistributing full transcripts. Nothing was published or pushed.

## Reproduce

Requires Python 3.9+ and network access only for missing downloads. Run from any directory:

```sh
python3 research/maiht3k/scripts/download.py
python3 research/maiht3k/scripts/screen.py
python3 research/maiht3k/scripts/package.py
python3 research/maiht3k/scripts/verify.py
```

The downloader resumes an existing snapshot and does not refresh a saved feed. On a fresh checkout, it obtains the official feed. To research a later inventory, make a new dated archive rather than silently replacing the snapshot. An explicit fallback supplies episode 81's official captions. The extra episode 18 VTT in the local archive was downloaded to check a passage against official captions.

The packaging script regenerates the report and ZIP from `findings.json`; it does not independently repeat the intellectual review. The verification script checks inventory completeness for this snapshot, hashes, quote locations and budgets, chronology, file references and archive integrity. These mechanical checks cannot establish the correctness of every judgment.
