import argparse
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.backend.analytics import analyze_corpus


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', help='Nom exact du fichier')
    parser.add_argument('--format', choices=['pdf', 'html', 'docx', 'txt'])
    parser.add_argument('--output', type=Path, default=ROOT/'docs/analytics_report.json')
    args = parser.parse_args()
    docs = json.loads((ROOT/'docs/corpus_manifest.json').read_text())
    if args.source and not any(d['filename'] == args.source for d in docs):
        parser.error('Document inconnu.')
    records = json.loads((ROOT/'data/chunks.json').read_text())
    result = analyze_corpus(docs, records, ROOT/'data', args.source, args.format)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result['summary'], ensure_ascii=False))
    print('Rapport :', args.output)

if __name__ == '__main__':
    main()
