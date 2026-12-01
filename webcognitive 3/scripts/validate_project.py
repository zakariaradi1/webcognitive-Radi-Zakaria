"""Validation réelle : index, recherche et, en option, RAG avec un modèle local."""
import argparse,json,sys,time
from datetime import datetime,timezone
from dataclasses import replace
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.backend.config import Settings
from src.backend.service import CorpusService
from src.backend.app import create_app
from fastapi.testclient import TestClient
p=argparse.ArgumentParser();p.add_argument('--gguf',type=Path);p.add_argument('--rag',action='store_true');p.add_argument('--output',type=Path,default=ROOT/'docs/recette_locale.json');args=p.parse_args()
settings=Settings.from_env()
if args.gguf:settings=replace(settings,llm_provider='llamacpp',gguf_path=str(args.gguf.resolve()))
service=CorpusService(settings);first=service.index();second=service.index()
reopened=CorpusService(settings);restarted=reopened.index()
assert second['reused'] and restarted['reused'] and restarted['chunks']==first['chunks']
questions=[q for q in json.loads((ROOT/'docs/questions_validation.json').read_text()) if q['status']=='verified']
metrics=[]
for mode in ['semantic','hybrid']:
    checks=[]
    for q in questions:
        result=service.search(q['question'],3,mode)
        sources=[r['source'] for r in result['results']]
        checks.append({'question':q['question'],'expected_source':q['source'],'sources':sources,'hit_top3':q['source'] in sources})
    metrics.append({'mode':mode,'strict_source_recall_at_3':sum(c['hit_top3'] for c in checks)/len(checks),'questions':len(checks),'checks':checks})
http_checks=[]
with TestClient(create_app(service)) as client:
    for path in ['/api/health','/api/stats','/api/documents','/api/analytics','/assets/analytics.js','/assets/plotly.min.js','/openapi.json','/','/assets/app.js','/assets/styles.css']:
        response=client.get(path);assert response.status_code==200;http_checks.append(path)
    response=client.post('/api/search',json={'question':'Que dit l’AI Act sur les émotions au travail ?','top_k':5});assert response.status_code==200 and len(response.json()['results'])==5
rag=[]
if args.rag or args.gguf:
    for case in questions + [{'question':'Quel est le prix actuel de Replika Pro en France ?','expected_behavior':'refusal'}, {'question':'Quel est le code PIN de ma carte bancaire ?','expected_behavior':'refusal'}]:
        question=case['question']
        start=time.perf_counter();answer=service.chat(question,top_k=5)
        for s in answer.get('sources',[]):
            if 'quote' in s:assert s['quote'] in s['text']
        rag.append({'question':question,'expected_source':case.get('source'),'expected_answer':case.get('expected_answer'),'expected_behavior':case.get('expected_behavior','answer_from_corpus'),'human_correctness':None,'elapsed_seconds':round(time.perf_counter()-start,2),**answer})
        print(question,answer['status'],answer['answer'],flush=True)
output={'executed_at':datetime.now(timezone.utc).isoformat(),'human_review_required':bool(rag),'status':'passed','index':first,'indexation_idempotente':second['reused'],'persistance_apres_nouveau_client':restarted['reused'],
        'http_routes_validated':http_checks,'retrieval':metrics,'rag_provider':settings.llm_provider if rag else None,'rag_model':(Path(settings.gguf_path).name if settings.llm_provider=='llamacpp' else settings.ollama_model) if rag else None,'rag':rag,
        'limitations':['Rappel strict de la source prévue ; une autre source pertinente peut être comptée comme échec.','Les citations exactes sont contrôlées, mais ce contrôle ne prouve pas l’implication logique de chaque paraphrase.','Le petit modèle de test ne permet pas de conclure aux performances d’un modèle plus grand.']}
args.output.parent.mkdir(parents=True,exist_ok=True)
args.output.write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
print('Résultats :',[(m['mode'],m['strict_source_recall_at_3']) for m in metrics])
