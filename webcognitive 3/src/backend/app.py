from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import FileResponse,JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field,ConfigDict,field_validator
from .config import ROOT
from .service import CorpusService,ServiceError

class Query(BaseModel):
    model_config=ConfigDict(extra='forbid')
    question: str=Field(min_length=3,max_length=2000)
    top_k: int=Field(default=5,ge=1,le=10)
    source: str|None=Field(default=None,max_length=255)
    @field_validator('question')
    @classmethod
    def clean_question(cls,value):
        value=value.strip()
        if len(value)<3:raise ValueError('Écrire au moins trois caractères.')
        return value
class IndexRequest(BaseModel):
    model_config=ConfigDict(extra='forbid')
    rebuild: bool=False

class SearchQuery(Query):
    mode: Literal['hybrid','semantic']='hybrid'

def create_app(service=None):
    service=service or CorpusService()
    @asynccontextmanager
    async def lifespan(app):
        try:service.index();app.state.index_error=None
        except Exception as exc:app.state.index_error=str(exc)
        yield
    app=FastAPI(docs_url=None,redoc_url=None,title='WebCognitive Engine',version='1.1.0',description='Recherche documentaire et RAG local - IA et émotions',lifespan=lifespan)
    app.state.service=service;app.state.index_error=None
    @app.exception_handler(ServiceError)
    async def service_error(request,exc):return JSONResponse(status_code=exc.status,content={'detail':str(exc)})
    @app.get('/api/health')
    @app.get('/health',include_in_schema=False)
    def health():
        return {'status':'ready' if service.collection is not None else 'not_indexed','index_ready':service.collection is not None,'index_error':app.state.index_error,'llm':service.llm_status()}
    @app.post('/api/index')
    @app.post('/index',include_in_schema=False)
    def index(payload:IndexRequest|None=None):
        try:
            result=service.rebuild_index() if payload and payload.rebuild else service.index()
        except ServiceError as exc:
            app.state.index_error=str(exc);raise
        app.state.index_error=None;return result
    @app.post('/api/search')
    @app.post('/search',include_in_schema=False)
    def search(q:SearchQuery):return service.search(q.question,q.top_k,q.mode,q.source)
    @app.post('/api/chat')
    @app.post('/chat',include_in_schema=False)
    def chat(q:Query):return service.chat(q.question,q.top_k,q.source)
    @app.get('/api/stats')
    @app.get('/stats',include_in_schema=False)
    def stats():return service.stats()
    @app.get('/api/analytics')
    def analytics(source:str|None=None,format:Literal['pdf','html','docx','txt']|None=None,normalized:bool=False):
        return service.analytics(source,format,normalized)
    @app.get('/api/documents')
    def documents():
        service.ready();return list(service.documents.values())
    @app.get('/api/documents/{document_id}/download')
    def download(document_id:str):
        service.ready();document=service.documents.get(document_id)
        if document is None:raise HTTPException(404,'Document inconnu.')
        raw=(service.settings.data_dir/'raw').resolve();file=(raw/document['filename']).resolve()
        if file.parent!=raw or not file.is_file():raise HTTPException(404,'Fichier source indisponible.')
        return FileResponse(file,filename=document['filename'],media_type='application/octet-stream',content_disposition_type='attachment')
    @app.middleware('http')
    async def security_headers(request:Request,call_next):
        response=await call_next(request)
        response.headers['X-Content-Type-Options']='nosniff'
        response.headers['Referrer-Policy']='no-referrer'
        response.headers['X-Frame-Options']='DENY'
        if request.url.path in {'/','/docs'} or request.url.path.startswith('/assets/'):
            response.headers['Content-Security-Policy']="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'"
        return response
    @app.get('/assets/plotly.min.js',include_in_schema=False)
    def plotly_bundle():
        import plotly
        return FileResponse(Path(plotly.__file__).parent/'package_data/plotly.min.js',media_type='application/javascript')
    @app.get('/docs',include_in_schema=False)
    def api_docs():return FileResponse(ROOT/'web/api-docs.html')
    @app.get('/',include_in_schema=False)
    def home():return FileResponse(ROOT/'web/index.html')
    app.mount('/assets',StaticFiles(directory=ROOT/'web'),name='assets')
    return app
app=create_app()
