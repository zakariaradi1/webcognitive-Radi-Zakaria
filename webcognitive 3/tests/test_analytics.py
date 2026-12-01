"""Vérifie les comptes, les filtres et la traçabilité, sans modèle de langage."""
import json
from pathlib import Path
import sys
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.backend.analytics import analyze_corpus, count_themes, figures
from src.backend.app import create_app
from fastapi.testclient import TestClient
from test_backend import make_corpus, Encoder
from src.backend.service import CorpusService


def test_overlap_does_not_inflate_keyword_counts(tmp_path):
    text = 'Replika permet une étude des données personnelles. Replika est un chatbot.'
    doc = {'document_id': 'one', 'filename': 'study.txt', 'format': 'txt'}
    records = [dict(source='study.txt', start_char=0, end_char=56, text=text[:56]),
               dict(source='study.txt', start_char=35, end_char=len(text), text=text[35:])]
    result = analyze_corpus([doc], records, tmp_path)
    assert result['summary']['characters'] == len(text)
    assert result['summary']['chunks'] == 2
    assert result['by_document'][0]['keywords']['Compagnons virtuels'] == 2
    assert result['by_document'][0]['keywords']['Données personnelles'] == 1
    assert result['methodology']['fallback_documents'] == ['study.txt']
    assert sum(b['count'] for b in result['chunk_lengths']['bins']) == 2


def test_clean_text_and_accent_variants(tmp_path):
    (tmp_path/'processed').mkdir()
    doc = {'document_id': 'one', 'filename': 'study.txt', 'format': 'txt'}
    text = 'ÉTHIQUE, ETHICS et ethical ; chatbot, chatbots et chatbotique.'
    (tmp_path/'processed/study.txt.json').write_text(json.dumps({'document_id': 'one', 'text': text}))
    result = analyze_corpus([doc], [], tmp_path)
    assert result['summary']['characters'] == len(text)
    assert result['by_document'][0]['keywords']['Éthique'] == 3
    assert result['by_document'][0]['keywords']['Agents conversationnels'] == 2
    assert not result['methodology']['fallback_documents']
    assert count_themes('la reconnaissance des émotions et emotion recognition')['Reconnaissance des émotions'] == 2


def test_filter_empty_and_normalized_figures(tmp_path):
    docs = [{'document_id': 'one', 'filename': 'a.txt', 'format': 'txt'},
            {'document_id': 'two', 'filename': 'b.pdf', 'format': 'pdf'}]
    records = [{'source': 'a.txt', 'start_char': 0, 'end_char': 7, 'text': 'Replika'},
               {'source': 'b.pdf', 'start_char': 0, 'end_char': 13, 'text': 'Replika ethics'}]
    full = analyze_corpus(docs, records, tmp_path)
    filtered = analyze_corpus(docs, records, tmp_path, format='pdf')
    assert filtered['summary']['documents'] == 1 and filtered['summary']['chunks'] == 1
    assert filtered['by_document'][0]['filename'] == 'b.pdf'
    assert filtered['by_document'][0]['per_1000_words']['Compagnons virtuels'] == 500
    assert full['summary']['words'] == 3
    empty = analyze_corpus(docs, records, tmp_path, source='a.txt', format='pdf')
    assert empty['summary']['documents'] == 0
    assert empty['chunk_lengths']['mean'] == 0
    assert set(figures(empty)) == {'formats', 'documents', 'lengths', 'keywords', 'themes'}
    normalized = figures(filtered, normalized=True)
    assert normalized['keywords']['layout']['xaxis']['title']['text'] == 'Occurrences / 1 000 mots'
    assert normalized['themes']['data'][0]['z'][0][3] == 500


def test_analytics_api_local_graphs_and_export_contract(tmp_path):
    settings, _ = make_corpus(tmp_path)
    service = CorpusService(settings, Encoder())
    with TestClient(create_app(service)) as client:
        result = client.get('/api/analytics').json()
        assert result['summary']['documents'] == 3 and result['summary']['chunks'] == 3
        assert result['index']['indexed_chunks'] == 3
        assert len(result['figures']) == 5
        filtered = client.get('/api/analytics', params={'source': 'picard.txt', 'normalized': True}).json()
        assert filtered['summary']['documents'] == 1 and filtered['normalized']
        assert filtered['by_document'][0]['download_url'].endswith('/download')
        assert client.get('/api/analytics?format=exe').status_code == 422
        assert client.get('/api/analytics?source=unknown').status_code == 404
        assert client.get('/api/analytics?source=picard.txt&format=pdf').json()['summary']['documents'] == 0
        bundle = client.get('/assets/plotly.min.js')
        assert bundle.status_code == 200 and 'plotly.js' in bundle.text[:200]
        assert client.get('/assets/analytics.js').status_code == 200
        page = client.get('/')
        assert '/assets/plotly.min.js' in page.text and 'cdn.plot.ly' not in page.text
        assert "script-src 'self'" in page.headers['content-security-policy']
        assert 'unsafe-eval' not in page.headers['content-security-policy']
