"""Diagnostic local, sans modifier la configuration ni télécharger de modèle."""
import importlib.util
import json
import os
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.backend.config import Settings


def diagnose():
    settings = Settings.from_env()
    packages = {name: importlib.util.find_spec(module) is not None for name, module in
                [('fastapi', 'fastapi'), ('chromadb', 'chromadb'), ('plotly', 'plotly'),
                 ('sentence-transformers', 'sentence_transformers'), ('llama-cpp-python', 'llama_cpp')]}
    artifacts = {name: (ROOT/name).is_file() for name in ['launch.py', 'data/chunks.json', 'data/vectors.npy',
                                                        'docs/corpus_manifest.json']}
    llm = {'provider': settings.llm_provider, 'available': False}
    if settings.llm_provider == 'llamacpp':
        model = Path(settings.gguf_path).expanduser() if settings.gguf_path else None
        llm.update(model_path=str(model) if model else None,
                   model_file_exists=bool(model and model.is_file()))
        llm['available'] = llm['model_file_exists'] and packages['llama-cpp-python']
    else:
        llm['model'] = settings.ollama_model
        try:
            import httpx
            with httpx.Client(timeout=2, trust_env=False) as client:
                response = client.get(settings.ollama_url+'/api/tags')
                response.raise_for_status()
                llm['installed_models'] = [m['name'] for m in response.json().get('models', [])]
                llm['available'] = settings.ollama_model in llm['installed_models']
        except Exception as exc:
            llm['error'] = type(exc).__name__
    report = {'python': sys.version.split()[0], 'executable': sys.executable, 'project': str(ROOT),
              'python_supported': (3, 11) <= sys.version_info[:2] <= (3, 12),
              'env_file_exists': (ROOT/'.env').exists(), 'packages': packages, 'artifacts': artifacts,
              'llm': llm, 'gguf_files': [str(p) for p in (ROOT/'models').glob('*.gguf')]}
    report['dashboard_dependencies_ready'] = all(artifacts.values()) and all(packages[k] for k in ['fastapi', 'chromadb', 'plotly'])
    report['notes'] = ['Le contrôle GGUF vérifie la présence du fichier et du binding ; il ne charge pas le modèle.',
                       'Le tableau de bord ne nécessite aucun LLM. La recherche nécessite le modèle d’embedding local.',
                       'Si cette copie ne contient pas votre .env et vos modèles, réutilisez les chemins de l’ancienne copie ou lancez prepare_gguf.py --configure.']
    return report

if __name__ == '__main__':
    print(json.dumps(diagnose(), ensure_ascii=False, indent=2))
