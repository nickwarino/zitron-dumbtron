"""Reconcile archive IDs, authored posts, repost events, failures and unattempted IDs."""
import json
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
def read(name):
 p=ROOT/name
 return json.loads(p.read_text()) if p.exists() else {}
index=read('tweets_archive_ids.json')
own={r['id']:r for r in read('tweets_recovered.json').get('records',[])}
reposts={r['repost_id']:r for r in read('tweets_reposts.json').get('records',[])}
failures={}
for name in ('tweets_archive_hydrated.json','tweets_archive_recent_hydrated.json','tweets_archive_extra_hydrated.json','tweets_wayback_recovered.json','archive/tweets_archive_hydrated.json','raw/archive/tweets_archive_hydrated_2020_21.json'):
 for f in read(name).get('failures',[]):
  if f.get('id'):failures.setdefault(str(f['id']),[]).append({'file':name,'error':f.get('error'),'http_status':f.get('http_status')})
rows=[]
for r in index['records']:
 rid=r['id'];fs=failures.get(rid,[])
 if rid in own:status='authored_post_recovered'
 elif rid in reposts:status='explicit_repost_recovered'
 elif any(f.get('http_status') in (401,404) or '404' in str(f.get('error')) or '401' in str(f.get('error')) or 'not found' in str(f.get('error','')).lower() for f in fs):status='mirror_unavailable_no_text_recovered'
 elif any('Connection refused' in str(f.get('error')) or 'URLError' in str(f.get('error')) or 'timed out' in str(f.get('error')) for f in fs):status='transport_failure_no_text_recovered'
 elif fs:status='other_unresolved_retrieval'
 else:status='not_attempted_body_recovery'
 rows.append({'id':rid,'url':r['url'],'status':status,'retrieval_issues':fs})
counts=dict(Counter(r['status'] for r in rows))
metadata={'as_of_utc':datetime.now(timezone.utc).isoformat(),'scope':'Saved partial archive index; statuses are retrieval outcomes, not proof of deletion or estimates of account output','indexed_ids':len(rows),'index_outcomes':counts,'all_recovered_authored_posts':len(own),'all_recovered_explicit_reposts':len(reposts),'records':rows}
(ROOT/'recovery_status.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n')
lines=['# Recovery coverage and gaps','',f"Snapshot: {metadata['as_of_utc']}",'',f"The saved archive index contains **{len(rows):,} distinct status IDs** created within September 8, 2020–September 8, 2026 Pacific. Index pagination remains incomplete. These are not all his tweets, and not all indexed IDs are his authored text.",'',f"Across live searches, mirrors and saved pages, the collection recovers **{len(own):,} authored posts** (including media/quote-only posts) and **{len(reposts):,} explicit repost events**. These totals include discoveries outside the partial archive index.",'','| Outcome within archive index | Distinct IDs |','|---|---:|']
labels={'authored_post_recovered':'Own post recovered','explicit_repost_recovered':'Explicit repost recovered; original author retained','mirror_unavailable_no_text_recovered':'Mirror unavailable (401/404); no text recovered','transport_failure_no_text_recovered':'Transport failure; no text recovered','other_unresolved_retrieval':'Other unresolved retrieval/attribution','not_attempted_body_recovery':'Body recovery not attempted'}
for key,n in sorted(counts.items()):lines.append(f'| {labels[key]} | {n:,} |')
lines += ['','A failed mirror request does not prove deletion. A failed Wayback connection does not prove that its saved page lacks the text. An explicit repost is a successful recovery even when the mirror returns the original author’s status rather than the requested repost ID. The raw hydration scripts conservatively log that ID mismatch; this reconciliation classifies verified `reposted_by` matches separately.','','## Remaining coverage limits','','- Whole-account export unavailable; public searches and archival captures are incomplete.','- Broad archive pagination stopped at page 19 with HTTP 502/503. Year and quarter partitions recovered more IDs but also encountered repeated endpoint failures. Saved cursors are in `raw/archive/`.','- Most old Wayback page fetches failed at the transport layer. Some 2020–21 pages and incidental thread posts were recovered from saved HTML; numeric author IDs were checked.','- 2022–23 original text remains especially sparse. Older missing text must not be interpreted as an absence of statements.','- Images and audio have not received a complete OCR/transcription audit. A media-only post can be recovered without its content being interpreted.','- Article inventories include previews and podcast listings. These do not establish a full six-year transcript audit.','','See [the tweet audit](TWEET_AUDIT.md), [AI/driving discovery index](AI_DRIVERLESS_INDEX.md), [authored-post catalog](TWEET_CATALOG.md), and [repost catalog](REPOST_CATALOG.md).','']
(ROOT/'RECOVERY_STATUS.md').write_text('\n'.join(lines));print(json.dumps({k:v for k,v in metadata.items() if k!='records'}))
