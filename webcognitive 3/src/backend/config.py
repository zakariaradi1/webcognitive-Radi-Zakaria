from dataclasses import dataclass
import os
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parents[2]
def load_env():
    path=ROOT/'.env'
    if path.exists():
        for line in path.read_text(encoding='utf-8').splitlines():
            line=line.strip()
            if not line or line.startswith('#') or '=' not in line:continue
            key,value=line.split('=',1)
            os.environ.setdefault(key.strip(),value.strip().strip('"\''))
load_env()
@dataclass(frozen=True)
class Settings:
    data_dir: Path=ROOT/'data'
    docs_dir: Path=ROOT/'docs'
    db_dir: Path=ROOT/'data/chroma'
    offline: bool=True
    llm_provider: str='ollama'
    ollama_url: str='http://127.0.0.1:11434'
    ollama_model: str='qwen2.5:1.5b'
    gguf_path: str=''
    threads: int=4
    min_similarity: float=0.35
    @classmethod
    def from_env(cls):
        url=os.getenv('OLLAMA_URL','http://127.0.0.1:11434').rstrip('/')
        parsed=urlparse(url)
        if parsed.scheme!='http' or parsed.hostname not in {'localhost','127.0.0.1','::1'} or parsed.username or parsed.password:
            raise ValueError('OLLAMA_URL doit désigner un service HTTP sur cette machine.')
        provider=os.getenv('LLM_PROVIDER','ollama')
        if provider not in {'ollama','llamacpp'}:raise ValueError('LLM_PROVIDER : ollama ou llamacpp')
        return cls(offline=os.getenv('EMBEDDING_OFFLINE','true').lower()=='true',llm_provider=provider,
                   ollama_url=url,ollama_model=os.getenv('OLLAMA_MODEL','qwen2.5:1.5b'),
                   gguf_path=os.getenv('LLAMA_MODEL_PATH',''),threads=max(1,int(os.getenv('CPU_THREADS','4'))),
                   min_similarity=float(os.getenv('MIN_SIMILARITY','0.35')))
