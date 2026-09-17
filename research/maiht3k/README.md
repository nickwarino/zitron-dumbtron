# MAIHT3k transcript archive and capability audit

Snapshot and evidence cutoff: **September 16, 2026**. Start with [the sweeping LLM claims](line_audit/BOLD_CLAIMS.md) and the [source-reading findings](line_audit/GUIDE.md), then use the [searchable explorer](line_audit/explorer.html) for the complete chronological record and original transcript context.

The archive contains all **87 entries** in the official podcast feed: numbered episodes 1–84 and three specials, totaling **27,167 physical transcript lines and 912,625 words**. There are 86 Buzzsprout HTML transcripts and official PeerTube VTT captions for episode 81. Recording dates run from August 31, 2022 through August 10, 2026; the latest publication in this snapshot is September 2, 2026.

The expanded audit uses three delegated readers plus the primary agent. Every transcript was read sequentially, and every physical line has a saved disposition. The register includes capability claims, repeated occurrences, relevant interpretive context, questions, predictions, concessions, guests and quoted third parties. It separates evidence available at recording from subsequent evidence. Counts are not counts of errors. Use the explorer’s host-only and assessment filters to narrow the record.

Full reading coverage does not make every factual assertion decidable. Unmatched anecdotes, vague predictions, contested philosophical terms and insufficiently verified product claims remain unresolved or non-testable. Structural checks establish that the saved records cover the corpus; they cannot guarantee perfect semantic extraction. The primary agent performed targeted independent source and context checks and incorporated another reader’s review of selected findings. The team did not listen to all audio, reproduce every experiment or independently authenticate every reported incident.

## Open the results

| Artifact | Contents |
|---|---|
| [Sweeping LLM claims](line_audit/BOLD_CLAIMS.md) | 18 forceful claims with exact short quotations, context and evidence |
| [Selected findings](line_audit/GUIDE.md) | Chronological guide to the clearest problems, with qualifications and evidence |
| [Searchable explorer](line_audit/explorer.html) | Offline search, episode/speaker/assessment filters, claim links and full transcript context |
| [Complete register](line_audit/REVIEW.md) | Every saved claim and its assessment in chronological order |
| [Complete ZIP](line_audit/full-line-audit.zip) | Original downloads, transcripts, all audit records, database, explorer and scripts |
| [Coverage status](line_audit/status.json) | Exact final counts and structural validation results |
| [Structured record](line_audit/combined.json) | Claims, manifest, sources and per-line dispositions |
| `line_audit/audit.sqlite` | Queryable episodes, claims, evidence and all original transcript lines |
| [Review protocol](line_audit/PROTOCOL.md) | Reading and assessment rules |
| [Run record](line_audit/RUN.md) | Work allocation and verification scope |
| [Parent checks](line_audit/parent_checks.json) | Targeted primary-source/context checks |
| [Independent checks](line_audit/early_parent_qa.json) | Second reader’s review and recommended corrections |
| [First-pass report](REPORT.md) | Earlier 32-case snapshot, superseded by the expanded audit |

The HTML explorer is self-contained and works without a server or network. Open it in a browser. Its filters, pagination, deep links and context rendering are tested by executing the actual JavaScript in a Node VM; a visual browser inspection was not available in this session.

Dates normally mean recording dates in episode titles; publication dates remain in the download manifest. The compilation without a recording date uses publication date. Episodes 19 and 20 share the date given by the source. Older transcripts lack timestamps, so audit entries use local physical line numbers. These lines vary in length; some are whole turns, while VTT-derived lines are shorter. Original transcript errors are preserved.

Full third-party texts, the embedded explorer, SQLite database and ZIP packages remain local and are ignored by Git. Review records and scripts are versioned. Nothing was published or pushed.

## Reproduce the artifacts

Requires Python 3.9+ and Node for the explorer checks. From the repository root:

```sh
python3 research/maiht3k/scripts/download.py
python3 research/maiht3k/scripts/audit_status.py --write --require-complete
python3 research/maiht3k/scripts/package_audit.py
node research/maiht3k/scripts/check_explorer.js
```

The downloader resumes the saved snapshot rather than silently refreshing its feed. A fresh checkout needs network access to recreate missing downloads. Episode 81 has an explicit official-caption fallback. The extra episode 18 VTT was downloaded to check a disputed passage.

Packaging rebuilds the database, explorer and reports, checks complete reading records, and verifies every ZIP member against a SHA-256 manifest. It does not repeat the intellectual review. `scripts/verify.py` checks the original download/first-pass package separately; `screen.py` and `package.py` are retained for reproducing that earlier snapshot.
