"""Reconstruit les artefacts dans un dossier temporaire avant publication."""
from argparse import Namespace
from contextlib import contextmanager
import json
import os
from pathlib import Path
import tempfile
from src.parsing import parse
from src.chunking import chunk_embed

@contextmanager
def module_root(module,root):
    previous=module.ROOT;module.ROOT=root
    try:yield
    finally:module.ROOT=previous

def rebuild_artifacts(settings,report):
    # Les anciennes données restent intactes si le parsing ou le modèle échoue.
    with tempfile.TemporaryDirectory(prefix='webcognitive-build-',dir=settings.data_dir.parent) as directory:
        stage=Path(directory);(stage/'data/processed').mkdir(parents=True);(stage/'docs').mkdir()
        with module_root(parse,stage):
            ingestion=parse.main(settings.data_dir/'raw',stage/'data/processed')
        if not ingestion['documents']:raise ValueError('Aucun document exploitable à indexer.')
        with module_root(chunk_embed,stage):
            chunk_embed.main(Namespace(size=report.get('size',500),overlap=report.get('overlap',100),
                model=report.get('model','sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'),
                offline=settings.offline,chunks_only=False,batch_size=32))
        manifest=[]
        for item in ingestion['documents']:
            document=json.loads((stage/'data/processed'/item['output']).read_text(encoding='utf-8'))
            manifest.append({key:document.get(key) for key in ['document_id','filename','format','title','url','date','sha256']})
        (stage/'docs/corpus_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
        # L'appelant conserve le verrou de service pendant la publication.
        processed=settings.data_dir/'processed';processed.mkdir(exist_ok=True)
        outputs={item['output'] for item in ingestion['documents']}
        for file in (stage/'data/processed').iterdir():os.replace(file,processed/file.name)
        for file in processed.glob('*.json'):
            if file.name not in outputs:file.unlink()
        for name in ['chunks.json','vectors.npy']:os.replace(stage/'data'/name,settings.data_dir/name)
        for name in ['ingestion_report.json','vectorization_report.json','corpus_manifest.json']:
            os.replace(stage/'docs'/name,settings.docs_dir/name)
    return ['parsing','chunking','embeddings','persistance']
