"""Évaluation de rappel documentaire top-3 sur questions ancrées."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
def main():
    from sentence_transformers import SentenceTransformer
    report=json.loads((ROOT/'docs/vectorization_report.json').read_text())
    if report['embedding_status']!='completed':raise SystemExit('Vectorisation non terminée')
    model=SentenceTransformer(report['model'],device='cpu',local_files_only=True)
    chunks=json.loads((ROOT/'data/chunks.json').read_text())
    vectors=np.load(ROOT/'data/vectors.npy')
    if len(chunks)!=len(vectors):raise ValueError('Désalignement chunks/vecteurs')
    questions=json.loads((ROOT/'docs/questions_validation.json').read_text())
    results=[]
    for q in questions:
        if q.get('status')!='verified':continue
        query=model.encode(q['question'],normalize_embeddings=True)
        ids=np.argsort(vectors@query)[-3:][::-1]
        retrieved=[{'source':chunks[i]['source'],'chunk_id':chunks[i]['chunk_id'],'pages':chunks[i]['pages'],'score':float(vectors[i]@query)} for i in ids]
        results.append({'question':q['question'],'expected_source':q['source'],'hit_top3':any(r['source']==q['source'] for r in retrieved),'results':retrieved})
    out={'metric':'source_recall_at_3','count':len(results),'recall':sum(r['hit_top3'] for r in results)/len(results) if results else None,'results':results,'limitation':'Présence de la source, pas validation de la réponse ni absence d’hallucination.'}
    (ROOT/'docs/retrieval_evaluation.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Rappel documentaire top-3 :',out['recall'])
if __name__=='__main__':main()
