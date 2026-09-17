#!/usr/bin/env python3
"""Verify ranking arithmetic, excerpts, links, and completeness of the artifact."""
import json,re,statistics,collections
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
R=Path(__file__).resolve().parents[1];workspace=R.parents[1]
class HTML(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.hrefs=[];self.external_assets=[];self.claims=0;self.quotes=[];self.quote=False
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if 'href' in a:self.hrefs.append(a['href'])
  if 'src' in a:self.external_assets.append(a['src'])
  if tag=='article' and a.get('class')=='claim':self.claims+=1
page=R/'site/emily-bender-50-capability-claims.html';text=page.read_text();p=HTML();p.feed(text)
assert len(p.ids)==len(set(p.ids)),'Duplicate HTML ids'
assert p.claims==50,p.claims
assert not p.external_assets,p.external_assets
for url in p.hrefs:
 u=urlsplit(url)
 if u.scheme:assert u.scheme=='https',url;continue
 if u.path:assert (page.parent/unquote(u.path)).exists(),url
 elif u.fragment:assert u.fragment in p.ids,url
rows=json.loads((R/'ranked50.json').read_text());assert len(rows)==50
allrows=json.loads((R/'consensus_all.json').read_text());assert len(allrows)==363
assert sum(len(c['judges']) for c in allrows)==1089
for c in allrows:
 assert len(c['judges'])==3
 vals=[]
 for j in c['judges'].values():
  assert abs(j['score']-j['wrongness']*j['consequence'])<1e-8
  vals.append(j['score'])
 assert c['consensus']==statistics.median(vals)
for i,c in enumerate(rows):
 assert c['rank']==i+1 and c['qualifies']
 if i:assert rows[i-1]['consensus']>=c['consensus']
 for key in ['title','why','stakes']:assert c['editorial'].get(key),(c['id'],key)
 if c.get('transcript_file'):
  src=(workspace/c['transcript_file']).read_text().splitlines()
  context=' '.join(' '.join(src[a-1:b]) for a,b in c['lines']);norm=lambda t:' '.join(t.split())
  for q in c['editorial'].get('quotes',c['quote_fragments']):assert norm(q) in norm(context),(c['id'],q)
assert max(json.loads((R/'quote_budget.json').read_text()).values())<=25
print('PASS:50 ranked claims;363 candidates;1089 judgment products and medians;source excerpts;local links and anchors;no external assets;quote budgets.')
