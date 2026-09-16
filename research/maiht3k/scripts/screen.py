"""Create a reproducible candidate index. Matches are leads, not verdicts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = {
 'categorical': r"\b(can(?:not|'t|’t)|never|impossible|nothing|no way|isn't|aren't|doesn't|don't|not capable|not possible|will not|won't)\b",
 'capability': r'\b(reason(?:ing)?|intelligen\w*|understand\w*|learn\w*|creativ\w*|generaliz\w*|capabilit\w*|concept\w*|knowledge|know\w*|think\w*|AGI|superintelligen\w*|conscious\w*|sentien\w*|solv\w*|scien\w*|math\w*|coding|programming|useful|usefulness|productiv\w*)\b',
 'mechanism': r'\b(next[- ](?:word|token)|predict\w*|probabili\w*|stochastic|pattern match\w*|memor\w*|regurgitat\w*|autocomplete|auto.complete|training data|training set)\b',
 'evaluation': r'\b(benchmark\w*|evaluat\w*|construct validity|log scale|logarithm\w*|Codeforces|Elo|GPQA|GPT-?4|o1|scaling|scale|exponential|improv\w*|accuracy)\b',
 'uncertainty': r'\b(hallucinat\w*|bullshit|lie|lying|truth|fact\w*|reliab\w*|correct\w*|citation\w*|retrieval|RAG|search engine)\b',
}
RX = {k: re.compile(v,re.I) for k,v in PATTERNS.items()}

def paragraphs(text):
    lines = text.splitlines(); out=[]; speaker=''; timestamp=None
    buf=[]; start=1
    def flush():
        if buf: out.append(dict(line=start,speaker=speaker,timestamp=timestamp,text=' '.join(buf)))
    for n,line in enumerate(lines,1):
        vtt_time = re.match(r'^(\d\d:\d\d:\d\d\.\d+) (.*)', line)
        if vtt_time: line = vtt_time.group(2)
        label = re.match(r'^((?:EMILY M\. BENDER|ALEX HANNA|EMILY|ALEX)(?::|\s)|(?:Emily M\. Bender|Alex Hanna|[A-Z][^:]{2,55}):)\s*(.*)',line)
        if label:
            flush();buf=[];start=n;speaker=label.group(1).strip().rstrip(':');timestamp=None
            if vtt_time: timestamp=vtt_time.group(1)
            if label.group(2):buf.append(label.group(2))
        elif re.fullmatch(r'\d{1,2}:\d{2}(?::\d{2})?',line): timestamp=line
        else:
            if not buf:start=n
            buf.append(line)
    flush(); return out

def main():
    (ROOT/'review').mkdir(exist_ok=True)
    inv=json.loads((ROOT/'inventory.json').read_text()); rows=[]
    for e in inv['episodes']:
        if e['status']!='downloaded':continue
        ps=paragraphs((ROOT/e['transcript_file']).read_text())
        for i,p in enumerate(ps):
            tags=[k for k,rx in RX.items() if rx.search(p['text'])]
            if 'capability' not in tags and not ('mechanism' in tags or 'evaluation' in tags):continue
            score=len(tags)+2*('categorical' in tags)+2*('mechanism' in tags)
            row=dict(id=e['id'],episode=e['episode'],date=e['recording_date'],title=e['title'],
                     transcript_url=e['transcript_url'],file=e['transcript_file'],**p,tags=tags,score=score,
                     before=ps[i-1]['text'] if i else '',after=ps[i+1]['text'] if i+1<len(ps) else '')
            rows.append(row)
    (ROOT/'review/candidates.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False))
    print('Candidate passages',len(rows))

if __name__=='__main__':main()
