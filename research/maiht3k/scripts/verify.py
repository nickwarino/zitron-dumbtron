"""Mechanical integrity checks; these do not replace editorial fact-checking."""
import collections
import csv
import hashlib
import importlib.util
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main():
    inv = json.loads((ROOT / 'inventory.json').read_text())['episodes']
    findings = json.loads((ROOT / 'findings.json').read_text())
    assert len(inv) == 87
    assert {e['episode'] for e in inv if e['episode']} == set(range(1, 85))
    assert len({e['id'] for e in inv}) == 87
    assert sum(e['episode'] is None for e in inv) == 3
    assert [e['sort_date'] for e in inv] == sorted(e['sort_date'] for e in inv)
    spec = importlib.util.spec_from_file_location('download', ROOT / 'scripts/download.py')
    downloader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(downloader)
    for e in inv:
        assert e['status'] == 'downloaded', e['id']
        text = (ROOT / e['transcript_file']).read_text()
        assert len(text.split()) == e['words'] and e['words'] > 1000, e['id']
        vtt = e['episode'] == 81
        raw = (ROOT / 'raw' / (e['id'] + ('.vtt' if vtt else '.html'))).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == e['sha256'], e['id']
        if vtt:
            normalized = downloader.caption_text(raw)
        else:
            parser = downloader.TextParser()
            parser.feed(raw.decode('utf-8'))
            normalized = parser.text()
        assert normalized.strip() == text.strip(), ('normalization drift', e['id'])
    quoted = collections.Counter()
    assert len(findings['findings']) == 32
    assert [f['date'] for f in findings['findings']] == sorted(f['date'] for f in findings['findings'])
    for i, f in enumerate(findings['findings'], 1):
        assert f['id'] == f'F{i:02}'
        lines = (ROOT / f['transcript_file']).read_text().splitlines()
        locations = [f['line']] + f['other_lines']
        assert all(0 < n <= len(lines) for n in locations)
        if f['quote']:
            assert any(f['quote'] in lines[n - 1] for n in locations), ('quote location', f['id'])
            quoted[f['episode']] += len(f['quote'].split())
        assert f['analysis'] and f['qualification']
        assert all(k in findings['sources'] for k in f['evidence'])
    assert max(quoted.values()) <= 25, quoted
    coverage = list(csv.DictReader((ROOT / 'coverage.csv').open()))
    assert len(coverage) == len(inv)
    assert sum(int(r['words']) for r in coverage) == sum(e['words'] for e in inv)
    for row, e in zip(coverage, inv):
        assert row['sha256'] == e['sha256']
        assert row['date'] == e['sort_date']
        assert row['transcript_url'] == e['transcript_url']
    report = (ROOT / 'REPORT.md').read_text()
    for link in re.findall(r'\]\(([^)]+)\)', report):
        if link.startswith(('http://', 'https://')):
            continue
        if link.startswith('#'):
            assert f'id="{link[1:]}"' in report, link
        else:
            assert (ROOT / link).is_file(), link
    with zipfile.ZipFile(ROOT / 'maiht3k-transcripts.zip') as archive:
        assert archive.testzip() is None
        names = archive.namelist()
        assert sum(name.startswith('maiht3k/transcripts/') for name in names) == 87
        for e in inv:
            assert archive.read('maiht3k/' + e['transcript_file']) == (ROOT / e['transcript_file']).read_bytes()
        assert archive.read('maiht3k/REPORT.md') == (ROOT / 'REPORT.md').read_bytes()
    print('PASS: 87 entries; episodes 1–84 plus 3 specials; hashes and text parity;')
    print('32 located findings; quote budgets; chronology; coverage; links; ZIP integrity.')
    print('Maximum report quotation words from one episode:', max(quoted.values()))

if __name__ == '__main__':
    main()
