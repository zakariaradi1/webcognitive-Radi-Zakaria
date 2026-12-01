"""Recette finale reproductible sans LLM ; la génération réelle est un test séparé."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    from fastapi.testclient import TestClient
    from src.backend.app import create_app
    from src.backend.service import CorpusService
    commands = {}
    for name, command in [('automated_tests', [sys.executable, '-m', 'pytest', 'tests', '-q']),
                           ('artifact_integrity', [sys.executable, 'src/verify.py'])]:
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
        commands[name] = {'returncode': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr}
        if result.returncode:
            raise RuntimeError(name+' a échoué : '+result.stdout+result.stderr)
    service = CorpusService()
    checks = {}
    with TestClient(create_app(service)) as client:
        index = client.post('/api/index', json={})
        assert index.status_code == 200, index.text
        checks['indexation_api'] = index.json()
        for path in ['/', '/docs', '/openapi.json', '/api/stats', '/api/documents', '/api/analytics',
                     '/assets/app.js', '/assets/analytics.js', '/assets/plotly.min.js']:
            response = client.get(path)
            assert response.status_code == 200, (path, response.status_code)
            checks[path] = response.status_code
        analysis = client.get('/api/analytics').json()
        assert analysis['summary']['chunks'] == index.json()['chunks']
        assert analysis['summary']['documents'] == index.json()['documents']
        assert sum(b['count'] for b in analysis['chunk_lengths']['bins']) == index.json()['chunks']
        assert len(analysis['figures']) == 5
        checks['analytics_consistent_with_index'] = True
    reopened = CorpusService()
    checks['index_reopened'] = reopened.index()
    assert checks['index_reopened']['reused']
    report = {'executed_at': datetime.now(timezone.utc).isoformat(), 'status': 'passed',
              'environment': {'platform': sys.platform, 'python': sys.version.split()[0]},
              'commands': commands, 'checks': checks, 'llm_executed': False, 'query_embedding_executed': False,
              'rebuild_full_corpus_executed': False,
              'limitations': ['La reconstruction complète est couverte par des tests à encodeur contrôlé.',
                              'Les tests réels de recherche et RAG archivés datent du 12 octobre 2026.',
                              'Relancer validate_project.py --rag sur la machine équipée des modèles pour la recette réelle des dix questions.',
                              'La précision des réponses nécessite une revue humaine : elle n’est pas déduite des tests unitaires.']}
    out = ROOT/'docs/recette_finale.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print('Recette réussie :', out)
    print(commands['automated_tests']['stdout'].strip())

if __name__ == '__main__':
    main()
