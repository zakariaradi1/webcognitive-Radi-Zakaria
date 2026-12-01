"""Compare les tailles sur le même sous-corpus contrôlé, sans modifier l’index."""
import importlib.util
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('chunk',ROOT/'src/chunking/chunk_embed.py')
chunk=importlib.util.module_from_spec(spec);spec.loader.exec_module(chunk)
def main():
    from sentence_transformers import SentenceTransformer
    report=json.loads((ROOT/'docs/vectorization_report.json').read_text())
    questions=[q for q in json.loads((ROOT/'docs/questions_validation.json').read_text()) if q['status']=='verified']
    ingestion=json.loads((ROOT/'docs/ingestion_report.json').read_text())
    # Même sélection documentaire et mêmes fenêtres pour toutes les tailles.
    documents=[]
    for item in ingestion['documents']:
        d=json.loads((ROOT/'data/processed'/item['output']).read_text())
        ranges=[(0,min(1000,len(d['text'])))]
        for q in questions:
            if q['source']==d['filename']:
                ranges.append((max(0,q['start_char']-400),min(len(d['text']),q['end_char']+400)))
        ranges.sort();merged=[]
        for a,b in ranges:
            if merged and a<=merged[-1][1]:merged[-1]=(merged[-1][0],max(b,merged[-1][1]))
            else:merged.append((a,b))
        documents.extend((d['filename'],d['text'][a:b]) for a,b in merged)
    model=SentenceTransformer(report['model'],device='cpu',local_files_only=True)
    model.max_seq_length=min(512,model[0].auto_model.config.max_position_embeddings)
    queries=model.encode([q['question'] for q in questions],normalize_embeddings=True,convert_to_numpy=True)
    results=[]
    for size in [300,500,800]:
        records=[{'source':source,'text':text} for source,window in documents for text in chunk.chunk_text(window,size,size//5)]
        token_lengths=[len(model.tokenizer.encode(r['text'],truncation=False)) for r in records]
        if max(token_lengths)>model.max_seq_length:raise ValueError('Configuration tronquant les tokens')
        vectors=model.encode([r['text'] for r in records],batch_size=32,normalize_embeddings=True,convert_to_numpy=True)
        scores=queries@vectors.T;checks=[]
        for q,row in zip(questions,scores):
            top=np.argsort(row)[-3:][::-1]
            checks.append({'question':q['question'],'expected_source':q['source'],'hit_top3':any(records[i]['source']==q['source'] for i in top),'sources':[records[i]['source'] for i in top]})
        results.append({'size':size,'overlap':size//5,'chunks_in_sample':len(records),'source_recall_at_3':sum(c['hit_top3'] for c in checks)/len(checks),'checks':checks})
    output={'sample_documents':len(ingestion['documents']),'sample_characters':sum(len(w) for _,w in documents),'questions':len(questions),'selection':'Premiers 1000 caractères par document et fenêtres autour des preuves de validation ; mêmes fenêtres pour chaque taille.', 'limitation':'Sous-corpus de validation contrôlé, enrichi en réponses : résultats exploratoires, pas une mesure indépendante de généralisation. Rappel de source, pas exactitude de réponse.', 'results':results}
    (ROOT/'docs/embedding_size_comparison.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
    print([(r['size'],r['source_recall_at_3']) for r in results])
if __name__=='__main__':main()
