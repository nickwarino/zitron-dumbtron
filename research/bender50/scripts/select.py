#!/usr/bin/env python3
"""Select highest-scoring eligible representatives; preserve explicit review exclusions."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
rows=json.loads((R/'consensus_all.json').read_text())
groups=json.loads((R/'dedup_groups.json').read_text());group={i:g for g,ids in groups.items() for i in ids}
review=json.loads((R/'adjudications.json').read_text()) if (R/'adjudications.json').exists() else {}
editorial=json.loads((R/'editorials.json').read_text()) if (R/'editorials.json').exists() else {}
seen={};selected=[];decisions={}
for c in rows:
 id=c['id'];g=group.get(id,'family:'+c['claim_family'])
 if id in review:
  decisions[id]='Excluded on source review: '+review[id];continue
 if not c['qualifies']:continue
 if g in seen:
  decisions[id]='Repeated proposition; represented by '+seen[g];continue
 seen[g]=id
 if len(selected)>=50:continue
 selected.append(dict(id=id,**editorial.get(id,{})))
assert len(selected)==50, len(selected)
payload=dict(selected=selected,decisions=decisions,method='Median of three independent min(100, W × C × (1 + A ÷ 20)) scores; published thresholds and tie rules; highest eligible representative per deduplication group or explorer family.')
(R/'selection.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n')
for i,e in enumerate(selected):
 c=next(c for c in rows if c['id']==e['id']);print(i+1,c['id'],c['consensus'],str(c['episode']),c['paraphrase'])
print('Editorials missing:',sum('title' not in e for e in selected))
