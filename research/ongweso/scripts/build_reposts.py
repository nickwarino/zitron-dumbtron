"""Recover explicit repost events without assigning original authors' words to Ongweso."""
import json,re
from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
lo=datetime(2020,9,8,7,tzinfo=timezone.utc).timestamp();hi=datetime(2026,9,9,7,tzinfo=timezone.utc).timestamp()
records={}
for p in (ROOT/'raw').glob('fxtwitter_*.json'):
 m=re.search(r'_(\d+)\.json$',p.name)
 if not m:continue
 requested=m[1];ts=((int(requested)>>22)+1288834974657)/1000
 if not lo<=ts<hi:continue
 try:d=json.loads(p.read_text())
 except (ValueError,OSError):continue
 t=d.get('tweet') or {}; rep=t.get('reposted_by') or {}
 if d.get('code')!=200 or str(rep.get('id'))!='1135622396' or rep.get('screen_name')!='bigblackjacobin' or str(t.get('id'))==requested:continue
 records[requested]={'repost_id':requested,'repost_url':f'https://x.com/bigblackjacobin/status/{requested}','repost_timestamp_epoch':ts,'reposted_by':{'id':rep['id'],'screen_name':rep['screen_name']},'original_id':str(t.get('id')),'original_url':t.get('url'),'original_author':{k:(t.get('author')or{}).get(k) for k in ('id','name','screen_name')},'original_text':t.get('text'),'raw_path':str(p.relative_to(ROOT))}
rows=sorted(records.values(),key=lambda r:int(r['repost_id']),reverse=True)
(ROOT/'tweets_reposts.json').write_text(json.dumps({'scope':'Explicit reposted_by author matches; original authors retain attribution; reposting alone does not establish agreement with every claim','count':len(rows),'records':rows},ensure_ascii=False,indent=2)+'\n')
lines=['# Recovered reposts','','These are explicit public-mirror `reposted_by` matches for Ongweso. **The words belong to the original authors.** Reposting does not by itself establish agreement with every claim. Original-status creation dates can differ from these repost dates.','',f'Recovered repost events: **{len(rows)}**.','','| Pacific repost date | Repost event | Original author | Original post |','|---|---|---|---|']
for r in rows:
 dt=datetime.fromtimestamp(r['repost_timestamp_epoch'],timezone.utc).astimezone(ZoneInfo('America/Los_Angeles'))
 lines.append(f"| {dt:%Y-%m-%d} | [{r['repost_id']}]({r['repost_url']}) | @{r['original_author']['screen_name']} | [{r['original_id']}]({r['original_url']}) |")
(ROOT/'REPOST_CATALOG.md').write_text('\n'.join(lines)+'\n');print(json.dumps({'explicit_repost_events':len(rows)}))
