"""Build the report, coverage ledger and local transcript ZIP from audited findings."""
import collections
import csv
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main():
    inv = json.loads((ROOT / 'inventory.json').read_text())
    episodes = inv['episodes']
    data = json.loads((ROOT / 'findings.json').read_text())
    findings = data['findings']
    candidates = json.loads((ROOT / 'review/candidates.json').read_text())
    counts = collections.Counter(x['id'] for x in candidates)
    by_ep = collections.defaultdict(list)
    for f in findings:
        by_ep[f['episode']].append(f['id'])
    fields = ['sequence', 'episode', 'date', 'date_basis', 'title', 'published',
              'status', 'words', 'candidate_passages', 'review_status', 'findings',
              'transcript_file', 'transcript_url', 'sha256']
    with (ROOT / 'coverage.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        for n, e in enumerate(episodes, 1):
            writer.writerow(dict(sequence=n, episode=e['episode'], date=e['sort_date'],
                date_basis='recording date in title' if e['recording_date'] else 'publication date; recording date unavailable',
                title=e['title'], published=e['published'], status=e['status'], words=e['words'],
                candidate_passages=counts[e['id']],
                review_status='automated screening and selected-passage review; not full-text fact-check',
                findings=';'.join(by_ep[e['episode']]), transcript_file=e['transcript_file'],
                transcript_url=e['transcript_url'], sha256=e['sha256']))
    words = sum(e['words'] for e in episodes)
    report = [
        '# Mystery AI Hype Theater 3000: chronological capability-claims audit',
        '',
        'Research snapshot: September 16, 2026. Hosts: Emily M. Bender and Alex Hanna.',
        '',
        'The strongest criticism supported by this review is that the hosts repeatedly turn valid warnings about unreliability into categorical denials of capability. They also sometimes dismiss empirical results by appealing to the training mechanism, without checking what the evaluation actually establishes. That is a substantive problem; a global judgment about their intelligence is neither necessary nor established.',
        '',
        f'**Archive complete for the identified feed: {len(episodes)} entries, all 84 numbered episodes plus three specials, approximately {words:,} words. This report assesses {len(findings)} selected claims and arguments. It is a broad first-pass audit, not an exhaustive line-by-line review or a claim to have found every error.**',
        '',
        'The archive runs from the August 31, 2022 recording to the August 10, 2026 recording (latest feed publication September 2, 2026). Dates below are recording dates extracted from titles. The compilation without a recording date is placed by publication date. The source gives episodes 19 and 20 the same recording date; that ambiguity is preserved. Numbering takes precedence over an erroneous RSS episode tag for episode 19.',
        '',
        '## Files and scope',
        '',
        '- [All transcripts, original downloads, inventory and report in a ZIP](maiht3k-transcripts.zip).',
        '- [One chronological text file](all-transcripts-chronological.txt).',
        '- [Episode-by-episode coverage ledger](coverage.csv). An episode without a finding has not been certified error-free.',
        '- [Structured findings and evidence links](findings.json).',
        '- [Local candidate index](review/candidates.json): automated leads, including guests and quoted material; these are not 5,000-plus verified errors.',
        '',
        'Discovery used the [DAIR series page](https://dair-institute.org/maiht3k/), the [official podcast feed](https://feeds.buzzsprout.com/2126417.rss), and the official PeerTube channel. There are 86 Buzzsprout HTML transcripts; episode 81 required official video captions. Original files, normalized text, source URLs and SHA-256 hashes are retained. The numbered feed inventory was cross-checked against the video archive. Completeness refers to those identified public listings, not every conceivable unlisted broadcast.',
        '',
        'Every episode entered the chronological screening pass. Keyword searches covered capability, reasoning, learning, knowledge, usefulness, code, benchmarks, retrieval, hallucinations and categorical denials. Selected passages and surrounding turns were then read and the findings below checked against primary papers, documentation or original statements. This can miss claims phrased differently and subtler errors. Speaker labels in automatic search results require manual checking. The findings distinguish hosts from guests and from material the hosts are reading aloud. No full audio-by-audio verification was performed.',
        '',
        '## How to read the judgments',
        '',
        'A technical error is different from an invalid inference, an overstatement, or a debatable forecast. The verdict and qualification under each entry make that distinction explicit. A working example can defeat an absolute impossibility claim without establishing general reliability. Later evidence is marked as later; it is not treated as information the speakers necessarily had at the time.',
        '',
        'None of these findings establishes AGI, consciousness, universal understanding, safe autonomous medicine, or universal economic value. Nor do model failures erase successes on properly specified tasks. Both directions matter.',
        '',
        'The most concrete entries to start with are F08 (DW-NOMINATE), F17 (ARC evaluation), F24 (accuracy improvement versus guarantees), F25 (generated-code semantics), F28 (annual-report chronology), F29 (deception and consciousness), and F31 (AlphaFold value). F03 captures the recurring architecture-versus-capability error.',
        '',
        '## Findings, earliest to latest',
        '',
        '| ID | Recording date | Episode | Claim or argument | Assessment |',
        '|---|---|---:|---|---|',
    ]
    for f in findings:
        report.append(f"| [{f['id']}](#{f['id'].lower()}) | {f['date']} | {f['episode']} | {f['title']} | {f['verdict']} |")
    for f in findings:
        report += ['', f'<a id="{f["id"].lower()}"></a>', '',
            f"### {f['id']} — {f['date']} · Episode {f['episode']}: {f['title']}", '',
            f"**{f['speaker']} · {f['verdict']}.** " + (f"Source timestamp: {f['timestamp']}." if f['timestamp'] else 'No timestamp in the downloaded HTML transcript.'), '']
        if f['quote']:
            report += [f"> {f['quote']}", '']
        report += [f['analysis'], '', '**Qualification:** ' + f['qualification'], '']
        line_info = str(f['line']) + (', ' + ', '.join(map(str, f['other_lines'])) if f['other_lines'] else '')
        report.append(f"**Location:** [Official transcript]({f['transcript_url']}); [local transcript]({f['transcript_file']}), line(s) {line_info}. Quotes are short anchors; consult the surrounding turn for context.")
        if f['evidence']:
            report += ['', '**Evidence:** ' + '; '.join(f"[{data['sources'][k]['title']}]({data['sources'][k]['url']})" for k in f['evidence']) + '.']
        else:
            report += ['', '**Evidence basis:** the quoted inference and the mathematical/programming distinction explained above; no claim of a new empirical experiment.']
    report += [
        '', '## Evidence that cuts against an indiscriminate takedown', '',
        'The hosts do sometimes acknowledge useful applications. In [episode 8](https://www.buzzsprout.com/2126417/13347091/transcript), Bender accepts a small-business owner using GPT-3 to rewrite messages that the owner can check (local lines 69–79). In [episode 22](https://www.buzzsprout.com/2126417/14235115/transcript), she explicitly recognizes translation and summarization uses while questioning whether huge models are necessary (line 38). These passages rule out the blanket claim that she has literally never acknowledged any useful application. They also make the later categorical rhetoric harder to defend.',
        '',
        'Some criticism of AI productivity has substantial empirical support. [METR’s July 2025 randomized study](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/) found experienced open-source developers were slower with the studied early-2025 tools in that setting. The study is not a universal verdict on coding tools, just as positive studies are not universal proof of benefit. [METR’s February 2026 update](https://metr.org/blog/2026-02-24-uplift-update/) discusses difficulties estimating later effects when participation and task selection change.',
        '',
        'Their objections to hallucinated citations, weak contamination checks, misleading professional-equivalence claims, exploitative labor arrangements and unsafe deployment are not refuted simply because an LLM performs well on some tasks. Those questions require separate evidence. Similarly, skepticism about sentience or a particular AGI timeline is not itself an error demonstrated by this review.',
        '',
        'Several tempting excerpts were not promoted into findings. The episode 65 verification remark is entangled with newsroom staffing and novice oversight, making a general impossibility interpretation too strong. Episode 44’s confusion about Elo ratings is a smaller technical aside, not a refutation of their broader benchmark criticism. The episode 81 denial of reasoning and recall repeats the mechanism/terminology dispute but does not establish that the medical study under discussion demonstrates safe clinical deployment.',
        '',
        '## What remains unverified', '',
        'This is not an exhaustive review of all approximately 913,000 words. It does not independently reproduce every cited study, check every claim in every article the hosts discuss, or verify the particular products and corporate events noted in the qualifications. The UN brief returned a 403; the survey’s explicit behavioral definition supports the narrower criticism made here. No inference about motives, dishonesty or overall intelligence is established.',
        '',
        'The reproducible archive and coverage ledger make those limits visible. The best-supported conclusion is narrower and stronger than a personality insult: several confident dismissals do not follow from the mechanism, data or sources invoked to support them.',
        '',
    ]
    (ROOT / 'REPORT.md').write_text('\n'.join(report))
    with (ROOT / 'all-transcripts-chronological.txt').open('w') as stream:
        for n, e in enumerate(episodes, 1):
            stream.write(f"\n{'=' * 80}\n{n:02} | {e['sort_date']} | {e['title']}\nSOURCE: {e['transcript_url']}\n{'=' * 80}\n\n")
            stream.write((ROOT / e['transcript_file']).read_text() + '\n')
    with zipfile.ZipFile(ROOT / 'maiht3k-transcripts.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
        files = list((ROOT / 'raw').glob('*')) + list((ROOT / 'transcripts').glob('*.txt'))
        files += [ROOT / name for name in ['inventory.json', 'coverage.csv', 'findings.json', 'REPORT.md', 'README.md', 'all-transcripts-chronological.txt', 'review/candidates.json']]
        files += list((ROOT / 'scripts').glob('*.py'))
        for path in sorted(files):
            if path.is_file():
                archive.write(path, 'maiht3k/' + str(path.relative_to(ROOT)))
    print(f'Packaged {len(episodes)} transcripts, {len(findings)} findings, {words:,} words')

if __name__ == '__main__':
    main()
