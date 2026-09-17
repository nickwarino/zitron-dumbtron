# Emily Bender:50 capability claims

Open [the local HTML report](site/emily-bender-50-capability-claims.html). All50 entries, score breakdowns, context, evidence links and the363-candidate ledger are embedded in the HTML; no server or external assets are needed.

The report ranks statements about AI/LLM capability, not personal intelligence. Its scope is the complete87-entry MAIHT3k transcript archive plus7 additional public primary sources, not all of Bender's lifetime output. Coauthored statements are labeled.

## Research record

- candidates/:120 early,116 middle,115 late and12 external candidates.
- judge_packet.json and freeze.json:fixed363-candidate packet and SHA256.
- PROTOCOL.md:wrongness × consequence rubric, thresholds and tie rules.
- POST_FREEZE_CORRECTIONS.md:identical factual/editorial corrections supplied to all judges.
- judgments/:three independent fresh-agent score sheets,363 entries each.
- consensus_all.json:all1,089 judgments and computed medians.
- dedup_groups.json:explicit consolidation of repeated propositions.
- selection.json:ranked50 and source-review/deduplication decisions.
- editorials.json:claim-specific explanations for the report.
- evidence_overrides.json:corrected source metadata and historically pinned versions.
- REVIEW.md:coverage, provenance and source-check record.
- ranked50.json:full data backing the50 rendered entries.

## Rebuild

Run from this directory:

```sh
python3 scripts/consensus.py
python3 scripts/select.py
python3 scripts/build_report.py
python3 scripts/verify_report.py
node scripts/check_interaction.js
```

Do not rerun freeze.py when reproducing the delivered ranking:the frozen input is part of its provenance. That script is for a new judging round.

The original downloaded transcripts, full prior line audit and ZIP packages remain under ../maiht3k/. The report links to that local explorer for original transcript context. Agent judgments are editorial assessments, not independent human expert review or objective scientific measurements.
