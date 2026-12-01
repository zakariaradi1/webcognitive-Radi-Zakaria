"""Télécharge un modèle Qwen GGUF libre et prépare le moteur llama.cpp local."""
import argparse,hashlib,json,time,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--size',choices=['0.5b','1.5b'],default='1.5b');p.add_argument('--configure',action='store_true');args=p.parse_args()
name=f'qwen2.5-{args.size}-instruct-q4_k_m.gguf';repo=f'Qwen2.5-{args.size[:-1]}B-Instruct-GGUF';url=f'https://huggingface.co/Qwen/{repo}/resolve/main/{name}'
folder=ROOT/'models';folder.mkdir(exist_ok=True);out=folder/name
if not out.exists():
    temp=out.with_suffix('.partial')
    try:
        print('Téléchargement du modèle :',name,flush=True)
        with urllib.request.urlopen(url,timeout=60) as response,temp.open('wb') as target:
            total=int(response.headers.get('Content-Length') or 0);downloaded=0;last=0
            while data:=response.read(1024*1024):
                target.write(data);downloaded+=len(data)
                if time.monotonic()-last>=5:
                    print(f'{downloaded/1024**2:.0f} Mo téléchargés'+(f' / {total/1024**2:.0f} Mo' if total else ''),flush=True);last=time.monotonic()
        with temp.open('rb') as source:
            if source.read(4)!=b'GGUF':raise ValueError('Fichier téléchargé non GGUF')
        temp.replace(out)
    finally:temp.unlink(missing_ok=True)
with out.open('rb') as source:
    if source.read(4)!=b'GGUF':raise ValueError('Fichier local non GGUF')
    source.seek(0);sha=hashlib.file_digest(source,'sha256').hexdigest()
(out.with_suffix('.json')).write_text(json.dumps({'url':url,'sha256':sha,'bytes':out.stat().st_size},indent=2))
if args.configure:
    env=ROOT/'.env';lines=env.read_text().splitlines() if env.exists() else []
    lines=[line for line in lines if not line.startswith(('LLM_PROVIDER=','LLAMA_MODEL_PATH='))]
    lines += ['LLM_PROVIDER=llamacpp','LLAMA_MODEL_PATH='+str(out.resolve())]
    env.write_text('\n'.join(lines)+'\n')
print('Modèle disponible :',out)
print('Configuration locale écrite.' if args.configure else 'Définir LLM_PROVIDER=llamacpp et LLAMA_MODEL_PATH dans .env.')
