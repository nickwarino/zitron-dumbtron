#!/usr/bin/env python3
"""Freeze explorer candidates with evidence metadata for blinded judging."""
import json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
archive=json.loads((ROOT.parent/'maiht3k/line_audit/combined.json').read_text())
claims=[]
for lane in ['early','middle','late','external']:
 p=ROOT/'candidates'/f'{lane}.json'
 rows=json.loads(p.read_text())
 assert isinstance(rows,list) and rows
 if lane!='external': assert len(rows)>=100,(lane,len(rows))
 claims+=rows
assert len({x['id'] for x in claims})==len(claims),'Duplicate IDs'
missing=[]
for c in claims:
 for key in ['id','speaker','date','source_url','paraphrase','context','strongest_defense','claim_family']:
  assert c.get(key),(c['id'],key)
 assert 'Bender' in c['speaker'],(c['id'],c['speaker'])
 c['evidence']={k:archive['sources'][k] for k in c.get('evidence_ids',[]) if k in archive['sources']}
 missing += [(c['id'],k) for k in c.get('evidence_ids',[]) if k not in archive['sources']]
 c.pop('assessment',None)
packet=dict(cutoff='2026-09-16',count=len(claims),candidates=sorted(claims,key=lambda x:(x['date'],x['id'])),missing_evidence_ids=missing)
blob=(json.dumps(packet,indent=2,ensure_ascii=False)+'\n').encode()
(ROOT/'judge_packet.json').write_bytes(blob)
(ROOT/'freeze.json').write_text(json.dumps(dict(sha256=hashlib.sha256(blob).hexdigest(),candidates=len(claims),lanes={k:sum(c['explorer']==k for c in claims) for k in set(c['explorer'] for c in claims)}),indent=2)+'\n')
print('Frozen',len(claims),'candidates.',len(missing),'missing evidence IDs:',missing)
