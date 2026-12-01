"""Vérifie les artefacts réels avant livraison ou indexation."""
import hashlib
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def read(path):return json.loads((ROOT/path).read_text(encoding='utf-8'))
def main():
    ingestion=read('docs/ingestion_report.json')
    assert not ingestion['errors'], 'Erreurs d’ingestion'
    docs={}
    for item in ingestion['documents']:
        d=read('data/processed/'+item['output'])
        assert d['sha256']==hashlib.sha256((ROOT/'data/raw'/d['filename']).read_bytes()).hexdigest()
        assert d['text'].strip()
        for u in d['units']:assert d['text'][u['start_char']:u['end_char']]==u['text']
        docs[d['filename']]=d
    chunks=read('data/chunks.json')
    assert len({r['id'] for r in chunks})==len(chunks)
    for r in chunks:
        d=docs[r['source']]
        assert d['text'][r['start_char']:r['end_char']]==r['text']
        assert r['document_id']==d['document_id']
    for q in read('docs/questions_validation.json'):
        if q['status']=='verified':
            assert docs[q['source']]['text'][q['start_char']:q['end_char']]==q['evidence']
    report=read('docs/vectorization_report.json')
    assert report['embedding_status']=='completed'
    v=np.load(ROOT/'data/vectors.npy')
    assert v.shape==(len(chunks),report['dimensions'])
    assert np.isfinite(v).all()
    assert np.allclose(np.linalg.norm(v,axis=1),1,atol=1e-4)
    assert report['vectors_sha256']==hashlib.sha256((ROOT/'data/vectors.npy').read_bytes()).hexdigest()
    out={'status':'passed','documents':len(docs),'chunks':len(chunks),'vector_shape':list(v.shape),'checks':['Empreintes des sources','Offsets des unités','Identifiants et offsets des segments','Extraits des questions','Alignement et dimensions des vecteurs','Valeurs finies et normes unitaires','Empreinte des vecteurs']}
    (ROOT/'docs/validation_report.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
