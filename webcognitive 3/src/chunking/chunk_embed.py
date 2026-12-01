"""Chunking avec offsets exacts, embeddings locaux normalisés et rapport."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import numpy as np
ROOT = Path(__file__).resolve().parents[2]

def chunk_spans(text, size=500, overlap=100):
    if size < 2 or not 0 <= overlap < size:
        raise ValueError('Exiger size >= 2 et 0 <= overlap < size')
    start = 0
    while start < len(text):
        end = min(start+size, len(text))
        if end < len(text):
            lower = start + max(size//2, overlap+1)
            boundaries = list(re.finditer(r'[.!?](?:\s|$)|\n\n', text[lower:end]))
            if boundaries:
                end = lower + boundaries[-1].start()+1
            else:
                cut = text.rfind(' ', lower, end)
                if cut != -1:
                    end = cut
        left, right = start, end
        while left < right and text[left].isspace(): left += 1
        while right > left and text[right-1].isspace(): right -= 1
        if right > left:
            yield left, right
        if end >= len(text): break
        start = end-overlap

def chunk_text(text, size=500, overlap=100):
    return [text[a:b] for a,b in chunk_spans(text,size,overlap)]

def build_records(size=500, overlap=100):
    records = []
    ingestion = json.loads((ROOT/'docs/ingestion_report.json').read_text(encoding='utf-8'))
    if ingestion['errors']: raise ValueError('Résoudre les erreurs d’ingestion avant la vectorisation')
    files = [ROOT/'data/processed'/d['output'] for d in ingestion['documents']]
    if not files: raise ValueError('Lancer le parsing avant le chunking')
    for file in files:
        doc = json.loads(file.read_text(encoding='utf-8'))
        for i,(a,b) in enumerate(chunk_spans(doc['text'],size,overlap)):
            loc = [u for u in doc['units'] if u['end_char'] > a and u['start_char'] < b]
            records.append({'source': doc['filename'], 'document_id': doc['document_id'],
                'chunk_id': i, 'id': f"{doc['document_id']}:{i}", 'start_char': a, 'end_char': b,
                'pages': [u['page'] for u in loc if 'page' in u], 'text': doc['text'][a:b]})
    return records

def main(args):
    records = build_records(args.size,args.overlap)
    report = {'size':args.size,'overlap':args.overlap,'chunks':len(records),'documents':len({r['source'] for r in records}),
        'model':args.model,'embedding_status':'not_run'}
    vectors_path = ROOT/'data/vectors.npy'
    # Invalidate old vectors before changing chunk order or content.
    vectors_path.unlink(missing_ok=True)
    (ROOT/'data/chunks.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'docs/vectorization_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    if not args.chunks_only:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(args.model, device='cpu', local_files_only=args.offline)
        # Native positional capacity supports these short character-based segments.
        model.max_seq_length = min(512, model[0].auto_model.config.max_position_embeddings)
        texts = [r['text'] for r in records]
        token_lengths = [len(model.tokenizer.encode(t, truncation=False)) for t in texts]
        if max(token_lengths) > model.max_seq_length:
            raise ValueError('Segments tronqués par le modèle : réduire --size')
        vectors = model.encode(texts,batch_size=args.batch_size,show_progress_bar=True,normalize_embeddings=True,convert_to_numpy=True)
        if vectors.ndim != 2 or vectors.shape[0] != len(records) or not np.isfinite(vectors).all():
            raise ValueError('Matrice de vecteurs invalide')
        np.save(vectors_path,vectors.astype(np.float32))
        report.update(embedding_status='completed',dimensions=int(vectors.shape[1]),max_tokens=max(token_lengths),model_max_seq_length=model.max_seq_length,
            vectors_sha256=hashlib.sha256(vectors_path.read_bytes()).hexdigest())
    (ROOT/'docs/vectorization_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--size',type=int,default=500)
    p.add_argument('--overlap',type=int,default=100)
    p.add_argument('--model',default='sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
    p.add_argument('--offline',action='store_true')
    p.add_argument('--chunks-only',action='store_true')
    p.add_argument('--batch-size',type=int,default=32)
    main(p.parse_args())
