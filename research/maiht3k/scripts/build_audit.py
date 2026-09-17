"""Integrate reviewed episodes into a searchable local artifact and durable database."""
import collections
import datetime as dt
import html
import json
import sqlite3
from pathlib import Path
from audit_status import AUDIT, ROOT, load_all, validate

def main():
    manifest, sources, episodes = load_all()
    status, claims = validate(manifest, sources, episodes)
    if status['errors']:
        raise ValueError('\n'.join(status['errors']))
    claims.sort(key=lambda c: (c['sequence'], c['lines'][0][0], c['id']))
    payload = {'built_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
               'cutoff': '2026-09-16', 'status': status, 'manifest': manifest,
               'sources': sources, 'claims': claims, 'episodes': episodes}
    (AUDIT / 'combined.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n')
    status_path = AUDIT / 'status.json'
    status_path.write_text(json.dumps(status, indent=2) + '\n')
    with sqlite3.connect(AUDIT / 'audit.sqlite') as db:
        db.executescript('''DROP TABLE IF EXISTS episodes; DROP TABLE IF EXISTS claims;
        DROP TABLE IF EXISTS evidence; DROP TABLE IF EXISTS lines;
        CREATE TABLE episodes(id TEXT PRIMARY KEY, sequence INTEGER, episode INTEGER,
          date TEXT, title TEXT, reviewed INTEGER, review_json TEXT);
        CREATE TABLE claims(id TEXT PRIMARY KEY, episode_id TEXT, speaker TEXT,
          role TEXT, speech_act TEXT, topic TEXT, assessment TEXT, claim TEXT,
          evidence_then TEXT, evidence_since TEXT, analysis TEXT, detail_json TEXT);
        CREATE TABLE evidence(id TEXT PRIMARY KEY, url TEXT, date TEXT, detail_json TEXT);
        CREATE TABLE lines(episode_id TEXT, line INTEGER, text TEXT,
          disposition TEXT, claim_ids TEXT, PRIMARY KEY(episode_id,line));''')
        for e in manifest:
            review = episodes.get(e['id'], {})
            db.execute('INSERT INTO episodes VALUES(?,?,?,?,?,?,?)',
                (e['id'], e['sequence'], e['episode'], e['date'], e['title'],
                 int(bool(review.get('complete'))), json.dumps(review, ensure_ascii=False)))
            dispositions = {}
            for d in review.get('dispositions', []):
                for n in range(d['start'], d['end'] + 1):
                    dispositions[n] = d
            for n, text in enumerate((ROOT / e['file']).read_text().splitlines(), 1):
                d = dispositions.get(n, {})
                db.execute('INSERT INTO lines VALUES(?,?,?,?,?)',
                    (e['id'], n, text, d.get('kind', 'unreviewed'), json.dumps(d.get('claim_ids', []))))
        for c in claims:
            db.execute('INSERT INTO claims VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',
                (c['id'], c['episode_id'], c['speaker'], c['speaker_role'], c['speech_act'],
                 c['topic'], c['assessment'], c['claim'], c['then'], c['since'], c['analysis'],
                 json.dumps(c, ensure_ascii=False)))
        for k, s in sources.items():
            db.execute('INSERT INTO evidence VALUES(?,?,?,?)',
                       (k, s['url'], s.get('date'), json.dumps(s, ensure_ascii=False)))
        assert db.execute('SELECT COUNT(*) FROM lines').fetchone()[0] == status['total_lines']
        assert db.execute('SELECT COUNT(*) FROM claims').fetchone()[0] == len(claims)
    summary = [
        '# MAIHT3k full-line capability review', '',
        f"Reading coverage: **{status['episodes_complete']}/{len(manifest)} episodes**, "
        f"**{status['reviewed_lines']:,}/{status['total_lines']:,} transcript lines**. "
        f"Claim entries: **{len(claims):,}**. Evidence cutoff: September 16, 2026.", '',
        'This record includes supported, contradicted, overstated, mixed, unresolved and non-testable claims. Counts are not a tally of errors. Quotations and guest comments are distinguished from host assertions. A claim marked unresolved has not been proved false.', '',
        '[Open the searchable claim explorer](explorer.html) · [Structured record](combined.json) · [Protocol](PROTOCOL.md)', '',
        'Reading coverage is based on the reviewers’ saved line-by-line records, validated for gaps and overlaps. Mechanical coverage checks do not prove that a reviewer identified every semantic claim correctly. Empirical judgments retain their source-specific limitations; many anecdotes do not have a directly verified later test.', '',
        '| Sequence | Episode | Recording date | Lines read | Claim entries |',
        '|---:|---|---|---:|---:|',
    ]
    by_ep = collections.Counter(c['episode_id'] for c in claims)
    for e in manifest:
        complete = episodes.get(e['id'], {}).get('complete', False)
        summary.append(f"| {e['sequence']} | {e['episode'] or 'Special'} | {e['date']} | "
            f"{e['lines'] if complete else 0}/{e['lines']} | {by_ep[e['id']]} |")
    summary += ['', '## Assessments by category', '']
    for key, value in sorted(status['assessments'].items()):
        summary.append(f'- {key.replace("_", " ")}: {value}')
    summary += ['', '## Complete claim register', '']
    last = None
    lookup = {e['id']: e for e in manifest}
    for c in claims:
        e = lookup[c['episode_id']]
        if last != e['id']:
            summary += ['', f"### {e['date']} — {e['title']}", '']
            last = e['id']
        loc = ', '.join(str(a) if a == b else f'{a}–{b}' for a, b in c['lines'])
        summary += [f"**{c['id']} · {c['speaker']} · {c['assessment'].replace('_', ' ')}**", '',
            f"{c['claim']} ({c['speech_act']}; [transcript]({e['url']}), lines {loc}.)", '',
            f"**At the time:** {c['then']}", '', f"**Since:** {c['since']}", '', c['analysis'], '']
        if c.get('evidence_ids'):
            summary += ['Sources: ' + '; '.join(f"[{sources[k]['title']}]({sources[k]['url']})" for k in c['evidence_ids']) + '.', '']
    (AUDIT / 'REVIEW.md').write_text('\n'.join(line.rstrip() for line in summary).rstrip() + '\n')
    highlights = json.loads((AUDIT / 'highlights.json').read_text())
    claim_lookup = {c['id']: c for c in claims}
    guide = [
        '# Start here: the clearest capability errors', '',
        '[Start with the sweeping LLM claims](BOLD_CLAIMS.md): direct quotations about usefulness, information, learning, reasoning and real work. The selections below focus more on source-reading errors and specific overstatements.', '',
        'The strongest criticism is a recurring move from legitimate limitations to categorical incapability, combined with several direct misreadings of the research being criticized. This record does not support treating everything skeptical as wrong.', '',
        f"Coverage: {status['episodes_complete']}/{len(manifest)} complete transcripts; "
        f"{status['reviewed_lines']:,}/{status['total_lines']:,} lines; "
        f"{status['reviewed_words']:,}/{status['total_words']:,} words. "
        f"The full register contains {len(claims):,} entries, including repetitions, guests, quotations, supported claims and unresolved assertions. These are not {len(claims):,} errors.", '',
        '[Search all claims and read their transcript context](explorer.html) · [Complete chronological register](REVIEW.md) · [Download the complete local package](full-line-audit.zip)', '',
        'The selections below are brief original paraphrases, not verbatim quotations. Each links to the archived transcript location in the explorer, the official transcript, and the primary evidence used in the underlying assessment. Dates are recording dates where available. Evidence cutoff: September 16, 2026.', '',
        '## Selected findings, earliest to latest', '',
    ]
    for item in highlights:
        c = claim_lookup[item['claim_id']]
        e = lookup[c['episode_id']]
        loc = ', '.join(str(a) if a == b else f'{a}–{b}' for a, b in c['lines'])
        guide += [f"### Episode {e['episode']} · {e['date']} · {item['title']}", '',
                  f"**{c['speaker']} — {c['assessment']}.** {item['comment']}", '',
                  f"[Read context](explorer.html#{c['id']}) · [Official transcript]({e['url']}), lines {loc} · `{c['id']}`.", '',
                  'Evidence: ' + '; '.join(f"[{sources[k]['title']}]({sources[k]['url']})" for k in c['evidence_ids']) + '.', '']
    guide += [
        '## Where their criticism survives scrutiny', '',
        '- Hallucinations and fabricated quotations are real. Bender’s episode 28 account of a quotation falsely attributed to her was subsequently confirmed by the publisher.',
        '- A benchmark score is not a clinical outcome. Physician participation in HealthBench corrects their description of its design, but does not establish that public chatbot use improves health.',
        '- Productivity is conditional. The METR study of experienced open-source developers found a slowdown with the early-2025 tools in that setting; positive writing or support studies do not erase it.',
        '- Specific optimistic predictions can fail. AI 2027’s authors acknowledged missing the mid-2025 SWE-bench target, and later revised their timelines. Most 2027–2035 scenario events are still future at this audit’s cutoff.',
        '- Poor scientific attribution remains a valid criticism even when an AI-assisted mathematical result is correct or novel. Episode 84’s citation complaint should not be rebutted merely by pointing to successful proof checks.',
        '- Surveillance and discrimination objections often concern what a system is used for. Better technical performance does not refute an ethical objection to that use.', '',
        'These points have their full sources and limits in the chronological register. They are included to distinguish a strong capability critique from a collection of hostile quotations.', '',
        '## How to use the full record', '',
        'In the explorer, choose “Hosts’ own claims only,” then select “contradicted” for the clearest factual conflicts or “overstated” for claims whose scope exceeds the evidence. “Mixed” records contain an important valid component or contextual qualification. “Unresolved” is not an error verdict. Search accepts a claim ID as well as words such as coding, research, summarization or autonomy.', '',
        'Each entry separates evidence available at recording from evidence published later. Many clear source-reading errors were already wrong at the time; later progress is not needed to refute them. Conversely, recent episodes leave little time for predictions to resolve.', '',
        'All transcript lines have a saved reading/disposition record in completed episodes. This is an agent-conducted research audit with structural validation and targeted independent editorial checks, not a guarantee of perfect semantic extraction. The team did not independently reproduce every cited experiment, listen to all audio, or authenticate every anecdote. Unverified incidents and ambiguous claims remain explicitly labeled.', '',
        '[Review protocol](PROTOCOL.md) · [Coverage status](status.json) · [Parent checks](parent_checks.json) · [Machine-readable archive](combined.json)', '',
    ]
    (AUDIT / 'GUIDE.md').write_text('\n'.join(line.rstrip() for line in guide).rstrip() + '\n')
    payload['transcripts'] = {e['id']: (ROOT / e['file']).read_text().splitlines() for e in manifest}
    template = (ROOT / 'scripts/audit_explorer.html').read_text()
    blob = json.dumps(payload, ensure_ascii=False).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    (AUDIT / 'explorer.html').write_text(template.replace('__AUDIT_DATA__', blob))
    print(f"Built {len(claims)} claims; {status['episodes_complete']}/87 episodes; database and browser artifact")

if __name__ == '__main__':
    main()
