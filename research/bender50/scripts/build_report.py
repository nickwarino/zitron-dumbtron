#!/usr/bin/env python3
"""Build a portable, offline-first editorial report from checked rankings."""
import json,html,re,collections
from pathlib import Path
R=Path(__file__).resolve().parents[1]
esc=lambda x:html.escape(str(x),quote=True)
allrows=json.loads((R/'consensus_all.json').read_text());byid={x['id']:x for x in allrows}
selection=json.loads((R/'selection.json').read_text())
rows=[dict(byid[e['id']],editorial=e,rank=i+1) for i,e in enumerate(selection['selected'])]
assert len(rows)==50 and len({x['id'] for x in rows})==50
assert all(x['qualifies'] for x in rows)
assert [x['consensus'] for x in rows]==sorted([x['consensus'] for x in rows],reverse=True)
fmt=lambda x:f'{x:.5f}'.rstrip('0').rstrip('.')
headline=lambda x:f'{x:.1f}'.rstrip('0').rstrip('.')
for c in rows:
 tied=[x['rank'] for x in rows if x['consensus']==c['consensus']]
 c['score_tie_rank']=min(tied)
 c['score_tie_positions']=tied
judgenames={'empirical':'Evidence judge','context':'Context judge','transformative':'Impact judge'}
sourcequotes=collections.Counter();quotes={}
for c in rows:
 fragments=c['editorial'].get('quotes',c.get('quote_fragments',[]))
 chosen=[]
 for frag in fragments:
  n=len(frag.split())
  if sourcequotes[c['source_url']]+n<=25:
   chosen.append(frag);sourcequotes[c['source_url']]+=n
 quotes[c['id']]=chosen
(R/'quote_budget.json').write_text(json.dumps(dict(sourcequotes),indent=2)+'\n')
usedsources={}
def links(c):
 out=[]
 for k,e in c.get('evidence',{}).items():
  url=e['url'];key='ev-'+str(list(usedsources).index(url)+1) if url in usedsources else 'ev-'+str(len(usedsources)+1)
  if url not in usedsources:usedsources[url]=dict(e,key=key)
  out.append(f'<a href="#{key}">{esc(e["title"])}</a>')
 return ' · '.join(out)
def timeline(c,later):
 entries=[]
 for e in c.get('evidence',{}).values():
  date=str(e.get('date',''))
  year=re.search(r'(?:19|20)\d{2}',date)
  if not year:continue
  stamp=date if re.fullmatch(r'\d{4}-\d{2}-\d{2}',date) else year.group()+'-12-31'
  if (stamp>c['date'])==later:entries.append(f'<a href="{esc(e["url"])}">{esc(e["title"])}</a> ({esc(date)})')
 return '<br>'.join(entries) or ('No separate later source attached; the criticism rests on the earlier evidence and stated scope.' if later else 'The attached counterevidence is later, or its exact contemporary availability is not established here.')
def card(c):
 e=c['editorial'];j=c['judges'];n=c['rank'];q=quotes[c['id']]
 transcript=c.get('transcript_file')
 local=f'../../maiht3k/line_audit/explorer.html#{c["id"]}' if transcript else c['source_url']
 ep=f'Episode {c["episode"]}' if isinstance(c['episode'],int) else ('Special episode' if c['episode'] is None else str(c['episode']))
 line='; '.join(str(a) if a==b else f'{a}–{b}' for a,b in c.get('lines',[]))
 loc=f' · transcript lines {line}' if line else ' · '+c.get('source_locator','public primary source')
 quote='<blockquote class="quote">'+ ' … '.join('“'+esc(t)+'”' for t in q) +'<span class="quote-label">Exact excerpt'+('s' if len(q)>1 else '')+' · '+esc(c['speaker'])+'</span></blockquote>' if q else '<p class="quote"><span class="quote-label">Statement paraphrased; full wording linked below</span>'+esc(c['paraphrase'])+'</p>'
 qual=e.get('qualified',False) or c['median_wrongness']<7 or any(x['disposition']=='exclude' for x in j.values())
 label='Qualified criticism' if qual else 'Strong contradiction / overstatement'
 votes=''.join(f'<span><i class="dot j{i+1}"></i>{esc(name.split()[0])} <b>{fmt(j[k]["score"])}</b></span>' for i,(k,name) in enumerate(judgenames.items()))
 judgeblocks=''.join(f'<div class="judge"><h4>{esc(name)} · {fmt(j[k]["score"])}/100</h4><p>Wrongness {fmt(j[k]["wrongness"])}/10 · consequence {fmt(j[k]["consequence"])}/10 · arrogance {fmt(j[k]["arrogance"])}/10 · evidence confidence {j[k]["confidence"]:.0%} · {esc(j[k]["disposition"])}</p><p><b>Arrogance rationale:</b> {esc(j[k]["arrogance_rationale"])}</p></div>' for k,name in judgenames.items())
 tie_note=f'Score tied across positions {min(c["score_tie_positions"])}–{max(c["score_tie_positions"])}; shared rank shown at left; entry order uses the published tie rules.' if len(c['score_tie_positions'])>1 else ''
 topic=e.get('category',c.get('topic','Other'))
 return f'''<article class="claim" id="rank-{n}" data-topic="{esc(topic)}" data-search="{esc((e['title']+' '+c['paraphrase']+' '+topic).lower())}">
 <div class="claim-head"><div class="rank" aria-label="Rank {c['score_tie_rank']}{' tied' if len(c['score_tie_positions'])>1 else ''}">{c['score_tie_rank']:02}{'=' if len(c['score_tie_positions'])>1 else ''}<span class="entry-number">Entry {n:02}</span></div><div><div class="meta">{esc(c['date'])} · {esc(ep)}</div><h3>{esc(e['title'])}</h3></div><div class="score">{headline(c['consensus'])}<small>consensus /100</small></div></div>
 <div class="claim-body">{quote}<p class="meta">{esc(tie_note)}</p><span class="verdict {'qualified' if qual else ''}">{label}</span>
 <div class="argument"><strong>Why it ranks here</strong><p>{esc(e['why'])}</p><strong>Why it matters</strong><p>{esc(e['stakes'])}</p><strong>The strongest defense</strong><p>{esc(e.get('defense',c['strongest_defense']))}</p></div>
 <div class="score-strip"><span>Wrongness <b>{fmt(c['median_wrongness'])}/10</b></span><span>Consequence <b>{fmt(c['median_consequence'])}/10</b></span><span>Arrogance <b>{fmt(c['median_arrogance'])}/10</b></span><span>Judge range <b>{fmt(c['range'][0])}–{fmt(c['range'][1])}</b></span><span>Evidence confidence <b>{c['median_confidence']:.0%}</b></span><div class="judge-points">{votes}</div></div>
 <div class="references"><a href="{esc(c['source_url'])}" target="_blank" rel="noopener">Original statement ↗</a><a href="{esc(local)}">{'Local transcript & claim' if transcript else 'Source location'} ↗</a></div>
 <details><summary>Context, timeline & all three scores</summary><p class="meta">{esc(c['id'])}{esc(loc)}</p><div class="detail-grid"><div><strong class="detail-label">Context at the time</strong><p>{esc(c['context'])}</p><strong class="detail-label">Evidence then</strong><p>{timeline(c,False)}</p></div><div><strong class="detail-label">Evidence since</strong><p>{timeline(c,True)}</p><strong class="detail-label">Scope</strong><p>{esc(c['scope'])}</p></div></div><div class="judges">{judgeblocks}</div><p class="meta"><a href="../consensus_all.json">Read the complete judge rationales in the candidate data</a> · search for {esc(c['id'])}.</p></details>
 <details><summary>Evidence sources & limitations</summary><p class="ledevidence">{links(c)}</p></details></div></article>'''
cards=''.join(card(c) for c in rows)
evidencehtml=''.join(f'<div class="evidence-entry" id="{e["key"]}"><h3><a href="{esc(url)}" target="_blank" rel="noopener">{esc(e["title"])}</a></h3><p>{esc(e.get("supports",""))}</p><p><b>Limit:</b> {esc(e.get("limitations",""))}</p><p class="meta">{esc(e.get("date",""))} · {esc(e.get("type","Primary evidence"))}</p></div>' for url,e in usedsources.items())
selids={x['id'] for x in rows};exclusions=selection.get('decisions',{})
appendix=''.join('<tr><td>'+esc(c['id'])+'</td><td>'+esc(c['paraphrase'])+'</td><td>'+fmt(c['consensus'])+'</td><td>'+esc('Rank '+str(next(x['rank'] for x in rows if x['id']==c['id'])) if c['id'] in selids else exclusions.get(c['id'],'Below selection cutoff' if c['qualifies'] else 'Did not meet eligibility threshold'))+'</td></tr>' for c in allrows)
topics=sorted({c['editorial'].get('category',c.get('topic','Other')) for c in rows})
nav=''.join(f'<a href="#rank-{i}" aria-label="Go to entry {i}">{i:02}</a>' for i in range(1,51))
options=''.join(f'<option value="{esc(x)}">{esc(x)}</option>' for x in topics)
css=(R/'site/report.css').read_text()
page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>Emily Bender: 50 capability claims judged against the evidence</title><style>{css}</style></head><body>
<a class="skip" href="#ranking">Skip to ranked claims</a><header class="masthead"><div class="wrap"><span class="wordmark">The capability audit</span><span class="edition">Research edition · 16 September 2026</span></div></header>
<section class="hero wrap"><div class="eyebrow">Emily M. Bender / statements under review</div><h1>How wrong.<br>And <em>how much it matters.</em></h1><p class="deck">Fifty AI capability claims, ranked by wrongness × consequence, with an arrogance uplift, for whether the technology can do transformative work.</p><p class="scope">The requested “dumb score” judges statements. Three explorer agents nominated claims; three fresh judge agents rescored every candidate independently under the revised arrogance rubric. This is a ranking within recovered sources, not a claim to have found everything Bender has ever said.</p><div class="stats"><div class="stat"><b>{len(allrows)}</b><span>candidate statements scored</span></div><div class="stat"><b>87 + 7</b><span>podcast entries + public sources</span></div><div class="stat"><b>{len(allrows)*3:,}</b><span>independent agent judgments</span></div><div class="stat"><b>50</b><span>ranked, with context and defenses</span></div></div><p class="lead-note">The strongest case concerns sweeping dismissals of useful work, information and scientific contribution. These claims can be tested against outcomes. Arguments about consciousness, social harm or who captures the gains require different evidence.</p></section>
<nav class="toolbar" aria-label="Report controls"><div class="wrap"><label for="search">Find a claim</label><input id="search" type="search" placeholder="Search the 50 claims…"><select id="topic" aria-label="Filter by subject"><option value="">All subjects</option>{options}</select><a href="#method">How scoring works</a><button class="print-btn" id="print">Print</button><span class="count" id="count" aria-live="polite">50 statements</span></div></nav>
<noscript><p class="noscript wrap">All 50 statements are readable below. Search and filtering require JavaScript.</p></noscript>
<div class="wrap layout"><aside class="rail"><p>THE 50 ENTRIES</p><nav class="rank-nav" aria-label="Jump to entry">{nav}</nav><div class="legend"><b>Consensus dumb score</b>Median of three independently assigned wrongness × consequence scores, increased by up to 50% for arrogance and capped at 100. The scale is 0–100.<p>Scores express editorial judgment; they are not measurements of personal intelligence.</p><a href="#method">Read the rubric</a></div></aside><main id="ranking">{cards}<p id="empty" class="empty" hidden>No matching claims. Clear the search or choose another subject.</p></main></div>
<section class="method" id="method"><div class="wrap"><div class="eyebrow">A reproducible editorial judgment</div><h2>Three judges. One published rubric.</h2><div class="columns"><div><div class="formula">Base = wrongness × consequence<br>Score = min(100, base × (1 + arrogance ÷ 20))<br>Consensus = median of 3 scores</div><p>Each judge assigned wrongness (0–10), consequence (0–10), arrogance (0–10), confidence (0–1) and an eligibility decision. Confidence is an editorial assessment, not a calibrated probability. Headline scores are rounded to one decimal; ranking and tie labels use unrounded scores. The displayed dimensions are separate medians; their combined formula can differ from the median of the three judges’ scores.</p><p><b>Wrongness:</b> 0 means supported, nonempirical or not attributable; 4 means scope-dependent; 6 means materially overstated; 8 means a clear capability contradiction; 10 requires a categorical denial decisively falsified by checkable evidence.</p><p><b>Consequence:</b> 3 concerns a narrow detail; 5 a single application; 7 a substantial domain; 9 broad information, learning or scientific utility; 10 central claims of no useful work or permanent inability. Fame and offensiveness do not add consequence points.</p><p><b>Arrogance:</b> 0 means openly tentative; 2 strongly qualified; 4 ordinary confident assertion; 6 categorical certainty; 8 dismissive certainty or ridicule; 10 contemptuous dismissal that treats a substantial empirical question as beneath consideration. This rates the statement’s expressed attitude toward the question, not the speaker’s personality. Profanity alone is insufficient.</p><p><b>The 100 anchor:</b> Arrogance adds 0–50% to baseline severity, capped at 100. Wrongness 9, consequence 9 and arrogance 8 already reach 100 (81 × 1.4 = 113.4 before the cap). A maximally wrong claim about a minor issue scores only 45 even at maximum arrogance (10 × 3 × 1.5). A correct claim remains 0. Multiple sufficiently severe statements can share 100; the cap is intentional. A useful counterexample can falsify a blanket capability denial without proving AGI or economy-wide transformation.</p></div><div><p><b>Independent, with shared limitations.</b> Version 2 used three fresh AI-agent sessions and the same frozen candidate packet with the revised rubric. They did not see the earlier round’s scores. Version 2 scores are not directly comparable with version 1: both the formula and the independent assessments changed. Before publication, the initial three-way product was replaced with this bounded uplift; judges recomputed scores without changing their independently assigned dimensions. One emphasized empirical evidence, one context and attribution, and one transformative significance. They did not see one another’s ratings. Shared model tendencies and source selection can still correlate their errors; this is not an independent human expert panel.</p><p><b>Selection.</b> A statement needed two non-exclusion votes, median wrongness ≥4 and median confidence ≥55%. Clear repetitions were consolidated before taking the top 50. The ceiling can produce tied scores. Ties use median wrongness, median consequence, median arrogance, then date and identifier. Equal consensus scores are explicitly marked as ties; their display order is not a substantive score difference. Root review checked selected statements and recorded exclusions without changing judges’ numerical votes.</p><p><b>Coverage.</b> The underlying archive covers episodes 1–84 and three specials, about 913,000 transcript words. Explorers revisited candidate contexts in chronological lanes. Seven additional primary writings/interviews extend the candidate pool to 2020–2026. Social-media history, every talk, and every paywalled book page were not exhaustively collected.</p><p><b>Fair comparisons.</b> A supervised tool can disprove a blanket no-utility claim without establishing autonomous work, human understanding, AGI, profitability or positive net social impact. Then-versus-since distinctions and contrary evidence stay visible. Quotations are short excerpts; the full original and local transcript are linked.</p></div></div></div></section>
<section class="appendix wrap" id="evidence-library"><h2>Evidence that carries the argument</h2><p class="scope">Primary studies and source documents, with the limits that prevent a counterexample from becoming another overclaim. Evidence metadata comes from the archived audit and the selection review.</p>{evidencehtml}</section>
<section class="appendix wrap"><h2>The full candidate ledger</h2><p class="scope">Every nominated statement received three scores, including defensible controls and rejected candidates. The downloadable data preserves all three rationales and eligibility decisions.</p><p><a href="../consensus_all.json">All candidates and judgments (JSON)</a> · <a href="../PROTOCOL.md">Scoring protocol (v2)</a> · <a href="../history/v1/ranked50.json">Previous ranking (v1)</a> · <a href="../selection.json">Selection and adjudications</a></p><details><summary>Browse all {len(allrows)} candidates</summary><div class="table-scroll"><table><thead><tr><th>Claim ID</th><th>Candidate paraphrase</th><th>Score</th><th>Outcome</th></tr></thead><tbody>{appendix}</tbody></table></div></details></section>
<footer><div class="wrap">Prepared locally · Evidence cutoff 16 September 2026 · Standalone HTML, no analytics or external assets.<br>Research and scoring files live beside this report. External links require an internet connection.</div></footer>
<script>
const search=document.getElementById('search'),topic=document.getElementById('topic'),claims=Array.from(document.querySelectorAll('.claim'));
function applyFilters(){{const q=search.value.trim().toLowerCase(),t=topic.value;let n=0;claims.forEach(c=>{{const visible=(!q||c.dataset.search.includes(q))&&(!t||c.dataset.topic===t);c.hidden=!visible;if(visible)n++;}});document.getElementById('count').textContent=n+' statement'+(n===1?'':'s');document.getElementById('empty').hidden=n!==0;}}
search.addEventListener('input',applyFilters);topic.addEventListener('change',applyFilters);document.getElementById('print').addEventListener('click',()=>window.print());
document.querySelectorAll('.rank-nav a').forEach(a=>a.addEventListener('click',()=>{{search.value='';topic.value='';applyFilters();}}));
</script></body></html>'''
(R/'site/emily-bender-50-capability-claims.html').write_text(page)
(R/'ranked50.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
print('Built',len(rows),'claims,',len(usedsources),'unique evidence sources;',len(page.encode()),'bytes; max quoted words/source',max(sourcequotes.values()))
