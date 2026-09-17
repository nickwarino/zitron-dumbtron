# Full-transcript capability audit protocol

User request: read every line of all episodes, identify every capability-related line, and assess how contemporaneous and subsequent evidence bears on the claim. Research cutoff: September 16, 2026.

## Required process

Read each assigned transcript completely in sequential, numbered chunks, with no ellipses, keyword filtering, truncation or top-N selection. Check tool output for truncation and reread omitted text. Commit nothing individually. Work in `line_audit/episodes/<id>.json` and a lane-specific evidence file only. Existing first-pass files are context, not a substitute for reading. Save after every episode and notify the parent with concise progress every few episodes.

An episode is complete only when every physical transcript line has been read and classified. Produce a partition of lines 1 through N using inclusive, non-overlapping spans. Use `capability`, `context`, `other`, or `unclear`; every capability span must reference at least one claim. Each distinct capability assertion must have its own claim even when multiple assertions share a source line. Repeated occurrences must retain all locations. Mark host, guest, third-party quotation, question, joke, prediction and endorsement separately. A quotation read aloud is not automatically the host's belief. Retain favorable claims and concessions, not just errors. Include LLM/AI/AGI reasoning, knowledge, learning, memory, creativity, evaluation, reliability, coding, science, usefulness, productivity and autonomy; include safety-risk claims only where they assert a capability or incapability. Purely ethical or economic opinions need not become capability findings. Relevant interpretive context may be retained as non-testable entries, clearly distinguished from empirical capability errors.

Use brief original paraphrases and precise locators rather than copying transcript passages. No verbatim quotations are needed. Where a source-summary budget applies, keep total descriptive paraphrase within it and rely on locators, topic labels and original analysis. Do not pad entries with boilerplate. Evidence discussions should explain the actual entailment and its limits.

## Episode JSON schema

```
{
  "id": "feed id", "episode": 1, "sequence": 1,
  "reviewer": "early", "line_count": 252,
  "read_ranges": [[1,80],[81,160],[161,252]],
  "complete": true,
  "dispositions": [
    {"start":1,"end":10,"kind":"other","claim_ids":[]},
    {"start":11,"end":12,"kind":"capability","claim_ids":["12954384-C001"]}
  ],
  "claims": [
    {
      "id":"12954384-C001",
      "lines":[[11,12]],
      "speaker":"Emily M. Bender",
      "speaker_role":"host",
      "speech_act":"assertion",
      "topic":"reasoning",
      "claim":"Brief original paraphrase; scope in analysis",
      "assessment":"supported|contradicted|overstated|mixed|unresolved|not_testable|not_endorsed",
      "then":"Evidence available at the episode date; do not invent",
      "since":"Dated later evidence, or explicitly no direct later test identified",
      "analysis":"Why evidence bears on exactly this claim; relevant qualifications",
      "evidence_ids":["author-year-key"],
      "confidence":"high|medium|low"
    }
  ],
  "notes": []
}
```

Each lane writes `evidence/<lane>.json` as an object keyed by evidence ID. Each source has `title`, `url`, `date` (ISO when known), `type` (primary paper, documentation, original report), `supports`, `limitations`, and `verified` boolean. Browse primary sources for substantive factual judgments; an already supplied verified source library may be reused after inspecting its content. Never invent future papers. Distinguish subsequent evidence from contemporaneous counterevidence. Logical mistakes may be assessed directly; do not claim an empirical result merely from architecture. Unresolved claims remain unresolved and are not counted as errors. A lack of direct later evidence must be recorded explicitly.

Automatic validation checks ranges and references, not honesty of reading or soundness of judgment. The parent must inspect actual outputs, reconcile evidence, and explicitly report any incomplete coverage.
