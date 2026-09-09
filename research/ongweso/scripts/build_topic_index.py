"""Keyword discovery index; deliberately does not infer stance or endorsement."""
import json,re
from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
data=json.loads((ROOT/'tweets_recovered.json').read_text())
patterns={
'AI / language models':re.compile(r'\b(ai|agi|superintelligence|compute|llms?|gpt\w*|chatgpt|openai|anthropic|claude|generative|stochastic parrots?|machine learning|artificial intelligence|moltbook|deepseek)\b',re.I),
'Driving / Tesla':re.compile(r'\b(waymo|tesla|driverless|self[ -]driving|autonomous (?:cars?|vehicles?|driving)|robotaxis?)\b',re.I),
'Automation / robotics':re.compile(r'\b(automation|automating|robots?|robotics|luddites?)\b',re.I)}
lines=['# AI and driving discovery index','','This keyword index is a reading aid, **not a list of endorsed claims**. A match can occur in a quoted post that Ongweso disputes. Tesla matches can concern labor or finance rather than autonomous driving. Replies with no matching words can be missed. See [the assessed tweet audit](TWEET_AUDIT.md) for contextual interpretation.','']
counts={}
for label,pattern in patterns.items():
 rows=[]
 for r in data['records']:
  own=r.get('text') or '';quoted=(r.get('quote') or {}).get('text') or ''
  if pattern.search(own) or pattern.search(quoted):rows.append((r,'own text' if pattern.search(own) else 'quoted post only'))
 counts[label]=len(rows)
 lines.extend([f'## {label}', '',f'{len(rows)} keyword matches; categories overlap.','','| Pacific date | Post | Match location |','|---|---|---|'])
 for r,route in rows:
  dt=datetime.fromtimestamp(((int(r['id'])>>22)+1288834974657)/1000,timezone.utc).astimezone(ZoneInfo('America/Los_Angeles'))
  lines.append(f"| {dt:%Y-%m-%d} | [{r['id']}]({r['url']}) | {route} |")
 lines.append('')
(ROOT/'AI_DRIVERLESS_INDEX.md').write_text('\n'.join(lines).rstrip()+'\n')
print(json.dumps(counts))
