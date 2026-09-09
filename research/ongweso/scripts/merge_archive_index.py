"""Union saved Xarchive pages; filter on snowflake creation date, not capture date."""
import json,re
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
lo=datetime(2020,9,8,7,tzinfo=timezone.utc).timestamp()
hi=datetime(2026,9,9,7,tzinfo=timezone.utc).timestamp()
rows={}; files=[]
for p in sorted((ROOT/'raw/archive').glob('*.json')):
 d=json.loads(p.read_text())
 if not isinstance(d,dict) or not isinstance(d.get('data'),list): continue
 files.append(str(p.relative_to(ROOT)))
 for r in d['data']:
  if not isinstance(r,dict): continue
  m=re.search(r'/(?:bigblackjacobin)/status/(\d+)',r.get('original_tweet_url',''),re.I)
  if not m:continue
  rid=m[1];ts=((int(rid)>>22)+1288834974657)/1000
  if not lo<=ts<hi:continue
  captures=rows.setdefault(rid,{})
  captures[r.get('archived_tweet_url','')]=r
out=[]
for rid,c in rows.items():
 caps=sorted(c.values(),key=lambda r:int(r.get('archived_length') or 0),reverse=True)
 out.append({'id':rid,'url':f'https://x.com/bigblackjacobin/status/{rid}','archive_record':caps[0],'all_captures':caps})
out.sort(key=lambda r:int(r['id']),reverse=True)
years=Counter(datetime.fromtimestamp(((int(r['id'])>>22)+1288834974657)/1000,timezone.utc).astimezone(ZoneInfo("America/Los_Angeles")).year for r in out)
d={'scope':'Creation date September 8 2020 to September 8 2026 Pacific; partial Xarchive pagination; preferred capture chosen by compressed size, not assumed readable','source_pages':files,'stats':{'unique_ids':len(out),'source_pages':len(files),'creation_years':dict(sorted(years.items()))},'records':out}
p=ROOT/'tweets_archive_ids.json'; temp=p.with_suffix('.tmp');temp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');temp.replace(p)
print(json.dumps(d['stats']))
