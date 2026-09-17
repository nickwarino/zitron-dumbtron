"""Validate full-line review ledgers; never infer semantic completeness from counts."""
import argparse
import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / 'line_audit'

def load_all():
    manifest = json.loads((AUDIT / 'manifest.json').read_text())
    sources = {}
    for path in sorted((AUDIT / 'evidence').glob('*.json')):
        for key, value in json.loads(path.read_text()).items():
            if key in sources and sources[key] != value:
                raise ValueError(f'Conflicting evidence ID: {key}')
            sources[key] = value
    episodes = {}
    for path in sorted((AUDIT / 'episodes').glob('*.json')):
        episodes[path.stem] = json.loads(path.read_text())
    return manifest, sources, episodes

def validate(manifest, sources, episodes):
    errors = []
    missing = []
    claims = []
    completed = []
    capability_lines = 0
    global_ids = set()
    manifest_ids = {entry['id'] for entry in manifest}
    for eid in set(episodes) - manifest_ids:
        errors.append(f'{eid}: episode absent from manifest')
    for entry in manifest:
        eid = entry['id']
        if eid not in episodes:
            missing.append(eid)
            continue
        e = episodes[eid]
        before = len(errors)
        n = len((ROOT / entry['file']).read_text().splitlines())
        if e.get('id') != eid or e.get('line_count') != n:
            errors.append(f'{eid}: identity or line-count mismatch')
        if e.get('episode') != entry['episode'] or e.get('sequence') != entry['sequence']:
            errors.append(f'{eid}: episode or sequence mismatch')
        if not e.get('complete'):
            missing.append(eid)
            continue
        read = set()
        for start, end in e.get('read_ranges', []):
            if start < 1 or end < start or end > n:
                errors.append(f'{eid}: invalid read range {start}-{end}')
            read.update(range(start, end + 1))
        if read != set(range(1, n + 1)):
            errors.append(f'{eid}: read_ranges do not cover every line')
        local = {c['id']: c for c in e.get('claims', [])}
        if len(local) != len(e.get('claims', [])):
            errors.append(f'{eid}: duplicate claim IDs')
        seen = collections.Counter()
        cap = set()
        indexed = collections.defaultdict(set)
        for d in e.get('dispositions', []):
            start, end = d['start'], d['end']
            if start < 1 or end < start or end > n:
                errors.append(f'{eid}: invalid disposition {start}-{end}')
            seen.update(range(start, end + 1))
            if d['kind'] not in ('capability', 'context', 'other', 'unclear'):
                errors.append(f'{eid}: invalid kind {d["kind"]}')
            if d['kind'] == 'capability':
                cap.update(range(start, end + 1))
                if not d.get('claim_ids'):
                    errors.append(f'{eid}: capability span lacks claim IDs')
            for cid in d.get('claim_ids', []):
                if cid not in local:
                    errors.append(f'{eid}: disposition references missing {cid}')
                indexed[cid].update(range(start, end + 1))
        if set(seen) != set(range(1, n + 1)) or any(v != 1 for v in seen.values()):
            errors.append(f'{eid}: dispositions have gaps or overlap')
        for claim in e.get('claims', []):
            if claim['id'] in global_ids:
                errors.append(f'{eid}: globally duplicated claim ID {claim["id"]}')
            global_ids.add(claim['id'])
            for key in ('id', 'speaker', 'speaker_role', 'speech_act', 'topic', 'claim',
                        'assessment', 'then', 'since', 'analysis', 'confidence'):
                if not claim.get(key):
                    errors.append(f'{eid}: {claim.get("id")} lacks {key}')
            if not claim.get('lines'):
                errors.append(f'{eid}: {claim["id"]} lacks line locations')
            claim_lines = set()
            for start, end in claim.get('lines', []):
                claim_lines.update(range(start, end + 1))
                if start < 1 or end < start or end > n:
                    errors.append(f'{eid}: {claim["id"]} invalid location')
                if not set(range(start, end + 1)).issubset(cap):
                    errors.append(f'{eid}: {claim["id"]} not indexed in capability spans')
            if claim_lines != indexed[claim['id']]:
                errors.append(f'{eid}: {claim["id"]} claim/disposition line mismatch')
            for key in claim.get('evidence_ids', []):
                if key not in sources:
                    errors.append(f'{eid}: {claim["id"]} missing evidence {key}')
                elif not sources[key].get('verified'):
                    errors.append(f'{eid}: {claim["id"]} uses unverified evidence {key}')
            if claim.get('assessment') not in ('supported', 'contradicted', 'overstated', 'mixed', 'unresolved', 'not_testable', 'not_endorsed'):
                errors.append(f'{eid}: {claim["id"]} invalid assessment')
            claims.append(dict(**claim, episode_id=eid, episode=entry['episode'],
                               date=entry['date'], sequence=entry['sequence']))
        capability_lines += len(cap)
        if len(errors) == before:
            completed.append(entry)
    return dict(episodes_complete=len(completed), episodes_total=len(manifest),
                reviewed_lines=sum(e['lines'] for e in completed),
                total_lines=sum(e['lines'] for e in manifest),
                reviewed_words=sum(e['words'] for e in completed),
                total_words=sum(e['words'] for e in manifest),
                capability_lines=capability_lines, claims=len(claims),
                assessments=dict(collections.Counter(c['assessment'] for c in claims)),
                lanes=dict(collections.Counter(e['lane'] for e in completed)),
                evidence_records=len(sources), missing=missing, errors=errors,
                validation_scope='Structural checks only; reviewer attestations require editorial scrutiny'), claims

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--require-complete', action='store_true')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    manifest, sources, episodes = load_all()
    status, claims = validate(manifest, sources, episodes)
    if args.write:
        (AUDIT / 'status.json').write_text(json.dumps(status, indent=2) + '\n')
    print(json.dumps({k: v for k, v in status.items() if k != 'missing'}, indent=2))
    if status['errors'] or (args.require_complete and status['episodes_complete'] != len(manifest)):
        raise SystemExit(1)

if __name__ == '__main__':
    main()
