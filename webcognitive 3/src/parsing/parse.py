"""Extraction traçable PDF/HTML/DOCX/TXT, sans interruption sur fichier invalide."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[2]
SUPPORTED = {'.pdf', '.html', '.htm', '.docx', '.txt'}

def clean(text):
    try:
        from ftfy import fix_text
        text = fix_text(text)
    except ImportError:
        pass
    text = unicodedata.normalize('NFC', text).replace('\u00ad', '').replace('\xa0', ' ')
    text = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'(?<!\n)\n(?!\n)', ' ', text)
    return re.sub(r'\n{3,}', '\n\n', text).strip()

def read_units(path):
    suffix = path.suffix.lower()
    if suffix == '.pdf':
        import pdfplumber
        with pdfplumber.open(path) as pdf:
            pages = [(p.extract_text() or '').splitlines() for p in pdf.pages]
        # Only repeated margins are removed, never arbitrary repeated body lines.
        margins = Counter()
        for lines in pages:
            margins.update(set(lines[:2] + lines[-2:]))
        repeated = {line for line, n in margins.items() if len(pages) >= 3 and n >= max(3, len(pages)*0.6)}
        units = []
        for i, lines in enumerate(pages):
            kept = [line for j,line in enumerate(lines) if not ((j < 2 or j >= len(lines)-2) and (line in repeated or re.fullmatch(r'\s*(?:Page\s+)?\d+\s*', line, re.I)))]
            units.append({'page': i+1, 'raw_text': '\n'.join(lines), 'text_source': '\n'.join(kept)})
        return units, {}
    if suffix in {'.html', '.htm'}:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(path.read_bytes(), 'html.parser')
        title = soup.title.get_text(' ', strip=True) if soup.title else path.stem
        canonical = soup.find('link', rel='canonical')
        meta = {'title': title, 'url': canonical.get('href') if canonical else None}
        for tag in soup.select('script,style,nav,header,footer,aside,form,noscript,[role="navigation"],.advertisement,.ads'):
            tag.decompose()
        containers = soup.select('.entry-content, .post-content, [itemprop=articleBody]') or soup.select('.article-content')
        main = max(containers, key=lambda node: len(node.get_text()), default=None)
        if main is not None and 'article-content' in main.get('class', []) and len(main.get_text()) < 500:
            main = None
        if main is None:
            candidates = soup.find_all(['main', 'article'])
            main = max(candidates, key=lambda node: len(node.get_text()), default=soup.body or soup)
        return [{'section': 'contenu principal', 'raw_text': main.get_text('\n', strip=True)}], meta
    if suffix == '.docx':
        from docx import Document
        doc = Document(path)
        parts = [p.text for p in doc.paragraphs]
        parts.extend(' | '.join(c.text for c in row.cells) for t in doc.tables for row in t.rows)
        return [{'section': 'document', 'raw_text': '\n\n'.join(parts)}], {}
    data = path.read_bytes()
    try:
        text = data.decode('utf-8-sig')
    except UnicodeDecodeError:
        text = data.decode('cp1252')
    return [{'section': 'document', 'raw_text': text}], {}

def main(raw_dir=None, out_dir=None):
    raw_dir, out_dir = Path(raw_dir or ROOT/'data/raw'), Path(out_dir or ROOT/'data/processed')
    if not raw_dir.is_dir():
        raise FileNotFoundError(raw_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    report = {'documents': [], 'errors': [], 'ignored': []}
    for path in sorted(raw_dir.iterdir()):
        if not path.is_file() or path.name.startswith('.'):
            continue
        if path.suffix.lower() not in SUPPORTED:
            report['ignored'].append(path.name)
            continue
        try:
            units, meta = read_units(path)
            offset = 0
            for unit in units:
                unit['text'] = clean(unit.pop('text_source', unit['raw_text']))
                unit['start_char'] = offset
                unit['end_char'] = offset + len(unit['text'])
                offset = unit['end_char'] + 2
            text = '\n\n'.join(u['text'] for u in units)
            if not text.strip():
                raise ValueError('Aucun texte : OCR requis si PDF scanné')
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            doc = {'document_id': digest[:16], 'filename': path.name, 'format': path.suffix[1:].lower(),
                   'date': datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(),
                   'sha256': digest, **meta, 'raw_text': '\n\n'.join(u['raw_text'] for u in units), 'text': text, 'units': units}
            output = out_dir/(path.name+'.json')
            output.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding='utf-8')
            report['documents'].append({'filename': path.name, 'output': output.name, 'characters': len(text), 'units': len(units), 'empty_units': sum(not u['text'] for u in units)})
            print('OK', path.name, len(text))
        except Exception as exc:
            report['errors'].append({'filename': path.name, 'error': str(exc)})
    (ROOT/'docs/ingestion_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    if report['errors']:
        raise SystemExit('Échecs consignés dans docs/ingestion_report.json')
    return report

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--raw-dir', type=Path)
    p.add_argument('--out-dir', type=Path)
    args = p.parse_args()
    main(args.raw_dir, args.out_dir)
