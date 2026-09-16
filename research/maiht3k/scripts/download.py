"""Archive the public feed and its transcripts; stdlib only, resumable."""
import concurrent.futures
import datetime as dt
import hashlib
import json
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NS = {'i': 'http://www.itunes.com/dtds/podcast-1.0.dtd',
      'p': 'https://podcastindex.org/namespace/1.0'}
FEED = 'https://feeds.buzzsprout.com/2126417.rss'
FALLBACKS = {'19535278': 'https://peertube.dair-institute.org/lazy-static/video-captions/b5b65229-a660-4421-8b13-36471442357f-en.vtt'}

def get_bytes(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Public transcript research archive (Python urllib)'})
    with urllib.request.urlopen(req, timeout=50) as response:
        return response.read()

def caption_text(data):
    blocks = re.split(r'\n\s*\n', data.decode('utf-8').replace('\r\n', '\n'))
    lines = []
    for block in blocks:
        parts = block.splitlines()
        for i, line in enumerate(parts):
            if ' --> ' in line:
                lines.append(line.split(' --> ')[0] + ' ' + ' '.join(parts[i + 1:]))
                break
    return '\n'.join(lines)

class TextParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts = []; self.skip = 0
    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style'): self.skip += 1
        if tag in ('p', 'div', 'br', 'li', 'h1', 'h2'): self.parts.append('\n')
    def handle_endtag(self, tag):
        if tag in ('script', 'style'): self.skip -= 1
        if tag in ('p', 'div', 'li'): self.parts.append('\n')
    def handle_data(self, data):
        if not self.skip: self.parts.append(data)
    def text(self):
        return '\n'.join(x.strip() for x in ''.join(self.parts).splitlines() if x.strip())

def recording_date(title, published):
    m = re.search(r'(20\d\d)[.](\d\d)[.](\d\d)', title)
    if m: return '-'.join(m.groups())
    m = re.search(r'([A-Z][a-z]+) (\d{1,2}),? (20\d\d)', title)
    if m:
        s = ' '.join(m.groups())
        for fmt in ('%B %d %Y', '%b %d %Y'):
            try: return dt.datetime.strptime(s, fmt).date().isoformat()
            except ValueError: pass
    return None

def fetch(row):
    vtt = row['id'] in FALLBACKS
    if vtt:
        row.update(transcript_url=FALLBACKS[row['id']], format='official VTT captions')
    path = ROOT / 'raw' / (row['id'] + ('.vtt' if vtt else '.html'))
    try:
        if not path.exists():
            for retry in range(3):
                try:
                    data = get_bytes(row['transcript_url'])
                    path.write_bytes(data); break
                except Exception:
                    if retry == 2: raise
                    time.sleep(2)
        data = path.read_bytes()
        if vtt:
            text = caption_text(data)
        else:
            parser = TextParser(); parser.feed(data.decode('utf-8'))
            text = parser.text()
        if len(text.split()) < 100:
            raise ValueError('Transcript unexpectedly short; inspect response')
        target = ROOT / 'transcripts' / (row['id'] + '.txt')
        target.write_text(text)
        row.update(status='downloaded', words=len(text.split()), sha256=hashlib.sha256(data).hexdigest(), transcript_file=str(target.relative_to(ROOT)))
    except Exception as e: row.update(status='error', error=str(e))
    print(row['episode'], row['status'], row.get('words', 0), flush=True)
    return row

def main():
    (ROOT / 'raw').mkdir(parents=True, exist_ok=True)
    (ROOT / 'transcripts').mkdir(exist_ok=True)
    if not (ROOT / 'raw/feed.xml').exists():
        (ROOT / 'raw/feed.xml').write_bytes(get_bytes(FEED))
    rows = []
    for item in ET.parse(ROOT / 'raw/feed.xml').findall('./channel/item'):
        title = item.findtext('title')
        eid = item.findtext('guid').replace('Buzzsprout-', '')
        m = re.match(r'(?:Mystery AI Hype Theater 3000, )?Episode (\d+)', title)
        ep = int(m.group(1)) if m else item.findtext('i:episode', namespaces=NS)
        ts = [x.attrib for x in item.findall('p:transcript', NS)]
        html_url = next((x['url'] for x in ts if x.get('type') == 'text/html'), f'https://www.buzzsprout.com/2126417/{eid}/transcript')
        rows.append(dict(id=eid, episode=int(ep) if ep else None, title=title,
                         recording_date=recording_date(title, item.findtext('pubDate')),
                         published=item.findtext('pubDate'), description_html=item.findtext('description'),
                         episode_url=f'https://www.buzzsprout.com/2126417/episodes/{eid}',
                         transcript_url=html_url, transcript_links=ts,
                         advertised_transcript=bool(ts)))
    for row in rows:
        row['sort_date'] = row['recording_date'] or parsedate_to_datetime(row['published']).date().isoformat()
    rows.sort(key=lambda x: (x['sort_date'], x['episode'] or 0, x['id']))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: rows = list(pool.map(fetch, rows))
    (ROOT / 'inventory.json').write_text(json.dumps({'retrieved_utc': dt.datetime.now(dt.timezone.utc).isoformat(), 'episodes': rows}, indent=2, ensure_ascii=False))
    print('TOTAL', len(rows), 'DOWNLOADED', sum(x['status'] == 'downloaded' for x in rows))

if __name__ == '__main__': main()
