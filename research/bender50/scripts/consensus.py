#!/usr/bin/env python3
"""Validate three independent score sheets and compute their median products."""
import json,statistics,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
blob=(R/'judge_packet.json').read_bytes()
assert hashlib.sha256(blob).hexdigest()==json.loads((R/'freeze.json').read_text())['sha256']
packet=json.loads(blob); candidates=packet['candidates'];ids={x['id'] for x in candidates}
sheets={}
for name in ['empirical','context','transformative']:
 data=json.loads((R/'judgments'/f'{name}.json').read_text())
 rows=data['judgments'] if isinstance(data,dict) else data
 assert len(rows)==len(ids),(name,len(rows),len(ids))
 assert {x['id'] for x in rows}==ids,name
 for x in rows:
  assert x['disposition'] in ['eligible','qualified','exclude']
  assert 0<=x['wrongness']<=10 and 0<=x['consequence']<=10 and 0<=x['confidence']<=1
  assert abs(x['score']-x['wrongness']*x['consequence'])<.001,(name,x)
  assert x['rationale'] and x['strongest_defense']
 sheets[name]={x['id']:x for x in rows}
overrides=json.loads((R/'evidence_overrides.json').read_text())
for c in candidates:
 for k,e in c.get('evidence',{}).items():
  e.update(overrides.get(k,{}))
results=[]
for c in candidates:
 votes={n:s[c['id']] for n,s in sheets.items()}
 med=lambda key: statistics.median(x[key] for x in votes.values())
 results.append(dict(**c,judges=votes,consensus=med('score'),median_wrongness=med('wrongness'),median_consequence=med('consequence'),median_confidence=med('confidence'),range=[min(x['score'] for x in votes.values()),max(x['score'] for x in votes.values())],qualifies=sum(x['disposition']!='exclude' for x in votes.values())>=2 and med('wrongness')>=4 and med('confidence')>=.55))
results.sort(key=lambda x:(-x['consensus'],-x['median_wrongness'],-x['median_consequence'],x['date'],x['id']))
(R/'consensus_all.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
print(len(results),'scored;',sum(x['qualifies'] for x in results),'meet numerical threshold')
for c in [x for x in results if x['qualifies']][:85]:print(c['id'],c['consensus'],c['episode'],c['claim_family'],c['paraphrase'][:125])
