# Bender 50 research and scoring protocol

Subject: Emily M. Bender. Cutoff: 2026-09-16. User requests 50 statements ranked by wrongness multiplied by consequence for whether AI/LLMs are transformative, with explorer and judge teams and a local HTML report.

The source base is the complete 87-entry MAIHT3k transcript archive, supplemented by attributable public writings/interviews. This is a ranking within recovered sources, not proof of complete lifetime coverage. Judge statements, not personal intelligence. Preserve words, dates, context, qualifications, and corrections. Quoted third-party assertions, guests, satire and literal questions are not her assertions unless she explicitly endorses them.

## Explorers

Three explorer lanes independently produce 100–130 candidates each, drawn from assigned transcript ranges. Inspect original context for every selected candidate; do not merely export old assessments. Prioritize broad utility, learning, reasoning, information, coding, scientific discovery, generality and sustained progress. Include lower-scoring and potentially defensible cases so judges can reject them. Do not fill a quota with variants of one sentence. Include supported/ambiguous candidates as stress tests, flagged. Existing source library is usable, but inspect source metadata and limitations. External source claims require primary browsing.

Write only candidates/<lane>.json; do not edit Site files, invoke Sites skills/tools, initialize projects or spawn agents. Do not commit.

Each candidate: id (use existing claim ID where possible), origin_claim_ids, speaker, date, episode, source_url, transcript_file, lines, quote_fragments (exact short spans, up to 20 words per candidate, original exact ASCII/Unicode; final selection will have an aggregate 25-word budget per episode source), paraphrase, context, scope, topic, then, since, counterargument, strongest_defense, evidence_ids (from existing library), evidence_urls (external if needed), confidence (0–1), eligibility_notes, claim_family (semantic grouping label for duplicate control), explorer. Include distinct utterances/repetitions but group shared proposition families; final ranking avoids packing with near-identical repetitions.

## Judges

Three independent judges score every frozen candidate without seeing each other's ratings or previous numerical scores. Read source context available in candidate packets and original transcripts when interpretation matters. Verify strong contenders or doubtful evidence against primary sources as needed. No forced 50 finding minimum: mark weaker candidates, guests, misattributions and semantic disputes appropriately. Do not change candidate files.

Score wrongness W and consequence C separately on 0–10 scales (halves allowed), plus evidentiary confidence Q on 0–1. Individual score = W × C (0–100). W: 0 supported/nonempirical/not attributable; 2 reasonable concern with mild overstatement; 4 ambiguous/scope-dependent objection; 6 materially overstated or weakly grounded denial; 8 clear contradiction on meaningful capability; 10 categorical denial decisively falsified by independent or checkable evidence. C: 1 trivia; 3 narrow metric/source-reading detail; 5 single application; 7 substantial domain such as coding/education; 9 broad information, learning, reasoning, scientific utility; 10 central claims of no useful work, no general utility or permanent inability relevant to transformative potential. Fame or offensiveness does not increase C.

A disputed definition of thinking is not automatically a proved operational error. A limited benchmark gain does not establish broad autonomy or AGI. System-level evidence cannot silently be credited to a bare model. A beneficial application does not establish profit, net social welfare, or universal usefulness. Unsupported empirical claims are not automatically false.

Per candidate: id, wrongness, consequence, confidence, disposition (eligible|qualified|exclude), score, rationale, strongest_defense, evidence_basis, flags. Judges have distinct review lenses but the same rubric. Preserve disagreements.

Consensus = median of the three individual product scores. Show W, C, confidence and each judge's score, plus min–max range. Rank descending consensus; tie-break by median wrongness then median consequence then date/id. Main ranking requires at least two eligible/qualified judgments and median W>=4, median Q>=0.55. Consolidate clear semantic duplicates before selecting 50. Root verifies attribution/context/evidence for selected 50, records adjudications without silently rewriting judge votes. If fewer than 50 meet threshold, report the limit rather than fabricate or pad. Scores are editorial judgments, not objective scientific measurements or independent human consensus.
