import hashlib
import json
from pathlib import Path
import sys
import numpy as np
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.backend.config import Settings
from src.backend.service import CorpusService,ServiceError
from src.backend.app import create_app
from fastapi.testclient import TestClient

class Encoder:
    def encode(self,text,**kwargs):
        if 'prix' in text.lower():return np.array([-1,-1,-1])/np.sqrt(3)
        if 'picard' in text.lower():return [0,0,1]
        return [1,0,0]

def make_corpus(base):
    data=base/'data';docs=base/'docs';(data/'raw').mkdir(parents=True);docs.mkdir()
    samples=[('act.txt','L’AI Act interdit la reconnaissance des émotions au travail, sauf raisons médicales ou de sécurité.'),('notes.txt','Cette fiche concerne uniquement le tri des documents.'),('picard.txt','Rosalind Picard publie Affective Computing en 1997.')]
    records=[];manifest=[]
    for i,(name,text) in enumerate(samples):
        id=str(i+1)*16;(data/'raw'/name).write_text(text)
        records.append({'id':id+':0','document_id':id,'chunk_id':0,'source':name,'text':text,'start_char':0,'end_char':len(text),'pages':[]})
        manifest.append({'document_id':id,'filename':name,'format':'txt','sha256':hashlib.sha256((data/'raw'/name).read_bytes()).hexdigest()})
    vectors=np.eye(3,dtype=np.float32);np.save(data/'vectors.npy',vectors)
    (data/'chunks.json').write_text(json.dumps(records));(docs/'corpus_manifest.json').write_text(json.dumps(manifest))
    (docs/'vectorization_report.json').write_text(json.dumps({'embedding_status':'completed','dimensions':3,'model':'test-only-encoder','size':500,'overlap':100,'vectors_sha256':hashlib.sha256((data/'vectors.npy').read_bytes()).hexdigest()}))
    return Settings(data_dir=data,docs_dir=docs,db_dir=data/'chroma',llm_provider='llamacpp'),records
@pytest.fixture
def corpus(tmp_path):return make_corpus(tmp_path)
@pytest.fixture
def service(corpus):
    settings,records=corpus
    s=CorpusService(settings,Encoder());s.index();return s

def test_persistence_and_idempotency(service,corpus):
    assert service.index()['reused'] is True
    reopened=CorpusService(corpus[0],Encoder());r=reopened.index()
    assert r['reused'] and r['chunks']==3 and reopened.collection.count()==3

def test_semantic_and_filtered_search(service):
    result=service.search('Que dit l’AI Act ?',top_k=2,mode='semantic')
    assert result['results'][0]['source']=='act.txt'
    assert result['results'][0]['similarity']==pytest.approx(1)
    filtered=service.search('Que dit l’AI Act ?',source='picard.txt')
    assert [r['source'] for r in filtered['results']]==['picard.txt']
    with pytest.raises(ServiceError):service.search('Question',source='absent.txt')

def test_index_generation_removes_old_records(service,corpus):
    data=corpus[0].data_dir;docs=corpus[0].docs_dir
    records=json.loads((data/'chunks.json').read_text())[:2];(data/'chunks.json').write_text(json.dumps(records))
    np.save(data/'vectors.npy',np.eye(3,dtype=np.float32)[:2])
    report=json.loads((docs/'vectorization_report.json').read_text());report['vectors_sha256']=hashlib.sha256((data/'vectors.npy').read_bytes()).hexdigest();(docs/'vectorization_report.json').write_text(json.dumps(report))
    old=service.collection.name;service.index()
    assert service.collection.name!=old and service.collection.count()==2

def test_bad_vector_hash_rejected(service,corpus):
    path=corpus[0].data_dir/'vectors.npy';v=np.load(path);np.save(path,v[::-1])
    with pytest.raises(ServiceError,match='Empreinte'):service.index()

def test_rag_validates_real_quote(service):
    quote=service.records[0]['text']
    service.llm=lambda messages:json.dumps({'insufficient':False,'claims':[{'text':'L’inférence des émotions au travail est interdite, avec des exceptions médicales ou de sécurité.','evidence_id':'E1'}]})
    result=service.chat('Que dit l’AI Act au travail ?')
    assert result['status']=='answered' and '[S1]' in result['answer']
    assert result['sources'][0]['quote']==quote

def test_rag_rejects_invented_quote_and_reference(service):
    service.llm=lambda messages:json.dumps({'insufficient':False,'claims':[{'text':'Le prix est 20 euros.','evidence_id':'E999'},{'text':'Autre invention','source_id':'S1','quote':'Une citation qui n’existe pas.'}]})
    result=service.chat('Que dit l’AI Act ?')
    assert result['status']=='insufficient_context' and result['sources']==[]

def test_no_context_does_not_call_llm(service):
    def forbidden(messages):raise AssertionError('Le modèle ne devrait pas être appelé')
    service.llm=forbidden
    assert service.chat('Quel est le prix actuel ?')['status']=='insufficient_context'

def test_invalid_llm_json(service):
    service.llm=lambda messages:'réponse non structurée'
    assert service.chat('Que dit l’AI Act ?')['status']=='unverified'

def test_http_validation_download_and_static(service):
    with TestClient(create_app(service)) as client:
        assert client.get('/api/health').json()['index_ready']
        assert client.get('/api/stats').json()['chunks']==3
        assert client.post('/api/search',json={'question':'   '}).status_code==422
        assert client.post('/api/search',json={'question':'Question valide','top_k':99}).status_code==422
        assert client.post('/api/search',json={'question':'Question valide','mode':'invalid'}).status_code==422
        assert client.post('/api/search',json={'question':'Question valide','source':'absent'}).status_code==404
        response=client.get('/api/documents/1111111111111111/download')
        assert response.status_code==200 and 'attachment' in response.headers['content-disposition']
        assert client.get('/api/documents/unknown/download').status_code==404
        page=client.get('/');assert page.status_code==200 and 'WebCognitive' in page.text
        assert 'Content-Security-Policy' in page.headers
        assert client.get('/assets/app.js').status_code==200
        docs=client.get('/docs');assert docs.status_code==200 and 'api-docs.js' in docs.text
        assert 'cdn.jsdelivr' not in docs.text
        assert client.get('/assets/api-docs.js').status_code==200
        assert client.get('/openapi.json').status_code==200

def test_missing_artifacts_are_reported(tmp_path):
    s=CorpusService(Settings(data_dir=tmp_path/'data',docs_dir=tmp_path/'docs',db_dir=tmp_path/'db'))
    with TestClient(create_app(s)) as client:
        assert client.get('/api/health').json()['index_ready'] is False
        assert client.post('/api/search',json={'question':'Question valide'}).status_code==409

def test_ollama_contract_and_error(service,monkeypatch):
    import httpx
    from dataclasses import replace
    service.settings=replace(service.settings,llm_provider='ollama')
    original=httpx.Client
    def handler(request):
        payload=json.loads(request.content)
        assert str(request.url)=='http://127.0.0.1:11434/api/chat'
        assert payload['stream'] is False and payload['format']['type']=='object'
        return httpx.Response(200,json={'message':{'content':'{"insufficient":true,"claims":[]}'}})
    monkeypatch.setattr(httpx,'Client',lambda *a,**kw:original(transport=httpx.MockTransport(handler),trust_env=False))
    assert service._generate([{'role':'user','content':'Question'}])=='{"insufficient":true,"claims":[]}'
    monkeypatch.setattr(httpx,'Client',lambda *a,**kw:original(transport=httpx.MockTransport(lambda request:httpx.Response(404)),trust_env=False))
    with pytest.raises(ServiceError,match='LLM local'):service._generate([{'role':'user','content':'Question'}])

def test_modified_source_requires_reingestion(service,corpus):
    (corpus[0].data_dir/'raw/act.txt').write_text('Source modifiée')
    with pytest.raises(ServiceError,match='source a changé'):service.index()

def test_full_rebuild_publishes_new_artifacts(service,monkeypatch):
    from src.backend import pipeline
    def encode_small_corpus(args):
        stage=pipeline.chunk_embed.ROOT
        ingestion=json.loads((stage/'docs/ingestion_report.json').read_text())
        records=[]
        for item in ingestion['documents']:
            d=json.loads((stage/'data/processed'/item['output']).read_text())
            records.append({'id':d['document_id']+':0','document_id':d['document_id'],'chunk_id':0,'source':d['filename'],
                'text':d['text'],'start_char':0,'end_char':len(d['text']),'pages':[]})
        (stage/'data/chunks.json').write_text(json.dumps(records))
        np.save(stage/'data/vectors.npy',np.eye(len(records),dtype=np.float32))
        report={'embedding_status':'completed','dimensions':len(records),'model':args.model,'size':args.size,'overlap':args.overlap,
            'vectors_sha256':hashlib.sha256((stage/'data/vectors.npy').read_bytes()).hexdigest()}
        (stage/'docs/vectorization_report.json').write_text(json.dumps(report))
    monkeypatch.setattr(pipeline.chunk_embed,'main',encode_small_corpus)
    result=service.rebuild_index()
    assert result['pipeline_rebuilt'] and result['chunks']==3
    assert result['stages']==['parsing','chunking','embeddings','persistance']
    assert len(list((service.settings.data_dir/'processed').glob('*.json')))==3
    assert service.encoder is None

def test_failed_rebuild_preserves_existing_artifacts(service,monkeypatch):
    from src.backend import pipeline
    before=(service.settings.data_dir/'vectors.npy').read_bytes()
    root=pipeline.chunk_embed.ROOT
    def failure(args):raise RuntimeError('Modèle non disponible')
    monkeypatch.setattr(pipeline.chunk_embed,'main',failure)
    with pytest.raises(ServiceError,match='Reconstruction interrompue'):service.rebuild_index()
    assert (service.settings.data_dir/'vectors.npy').read_bytes()==before
    assert pipeline.chunk_embed.ROOT==root
    assert service.collection is None
    assert service.index()['reused']

def test_api_rebuild_is_explicit(service,monkeypatch):
    calls=[]
    monkeypatch.setattr(service,'rebuild_index',lambda:(calls.append(True) or {'pipeline_rebuilt':True}))
    with TestClient(create_app(service)) as client:
        assert client.post('/api/index',json={}).json()['chunks']==3
        assert not calls
        assert client.post('/api/index',json={'rebuild':True}).json()['pipeline_rebuilt']
        assert calls==[True]
        assert client.post('/api/index',json={'unknown':True}).status_code==422

def test_chat_api_preserves_source_file_page_and_quote(service,monkeypatch):
    passage={**service.records[0],'source':'reglement.pdf','pages':[51],'similarity':0.9,'download_url':'/api/documents/1111111111111111/download'}
    monkeypatch.setattr(service,'search',lambda *a,**kw:{'results':[passage]})
    service.llm=lambda messages:json.dumps({'claims':[{'text':'L’inférence des émotions au travail est interdite avec des exceptions.','evidence_id':'E1'}]})
    with TestClient(create_app(service)) as client:
        response=client.post('/api/chat',json={'question':'Quelle est la règle au travail ?'})
        assert response.status_code==200
        result=response.json();assert result['status']=='answered'
        assert result['sources'][0]['source']=='reglement.pdf'
        assert result['sources'][0]['pages']==[51]
        assert result['sources'][0]['quote'] in passage['text']
