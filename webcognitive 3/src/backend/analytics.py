"""Analyse descriptive locale ; les fréquences sont calculées sans chevauchement."""
from collections import Counter
import json
from pathlib import Path
import re
import statistics
import unicodedata

THEMES = {
    'Reconnaissance des émotions': ['reconnaissance des emotions', 'reconnaissance emotionnelle', 'emotion recognition'],
    'Informatique affective': ['informatique affective', 'affective computing'],
    'Agents conversationnels': ['agent conversationnel', 'agents conversationnels', 'chatbot', 'chatbots'],
    'Compagnons virtuels': ['compagnon virtuel', 'compagnons virtuels', 'compagnon ia', 'compagnons ia', 'replika'],
    'Données personnelles': ['donnees personnelles', 'donnees biometriques', 'personal data', 'biometric data', 'privacy'],
    'Éthique': ['ethique', 'ethics', 'ethical'],
    'Réglementation': ['ai act', 'reglement', 'regulation'],
    'Manipulation et dépendance': ['manipulation', 'dependance', 'dependency', 'addiction'],
}


def normalize(text):
    text = unicodedata.normalize('NFKD', text.casefold())
    text = ''.join(c for c in text if not unicodedata.combining(c))
    return re.sub(r'[^\w]+', ' ', text).strip()


def count_themes(text):
    text = normalize(text)
    return {label: len(re.findall(r'\b(?:' + '|'.join(re.escape(v) for v in variants) + r')\b', text))
            for label, variants in THEMES.items()}


def document_text(document, records, data_dir):
    # Le JSON nettoyé est la référence. Les offsets des segments sont le repli.
    path = Path(data_dir) / 'processed' / (document['filename'] + '.json')
    try:
        parsed = json.loads(path.read_text(encoding='utf-8'))
        if parsed.get('document_id') == document['document_id'] and isinstance(parsed.get('text'), str):
            return parsed['text'], 'processed'
    except (OSError, ValueError):
        pass
    parts = []
    end = 0
    for record in sorted(records, key=lambda r: r['start_char']):
        start = record['start_char']
        if start > end:
            parts.append('\n')
        parts.append(record['text'][max(0, end - start):])
        end = max(end, record['end_char'])
    return ''.join(parts), 'merged_chunks'


def analyze_corpus(documents, records, data_dir, source=None, format=None, index_info=None):
    selected = [d for d in documents if (not source or d['filename'] == source)
                and (not format or d['format'] == format)]
    names = {d['filename'] for d in selected}
    chunks = [r for r in records if r['source'] in names]
    by_source = {name: [] for name in names}
    for r in chunks:
        by_source[r['source']].append(r)
    rows = []
    fallback = []
    for d in selected:
        text, origin = document_text(d, by_source[d['filename']], data_dir)
        words = len(normalize(text).split())
        counts = count_themes(text)
        if origin != 'processed':
            fallback.append(d['filename'])
        rows.append({'document_id': d['document_id'], 'filename': d['filename'], 'format': d['format'],
                     'chunks': len(by_source[d['filename']]), 'characters': len(text), 'words': words,
                     'keywords': counts,
                     'per_1000_words': {k: round(v * 1000 / words, 3) if words else 0 for k, v in counts.items()},
                     'download_url': '/api/documents/' + d['document_id'] + '/download'})
    lengths = [len(r['text']) for r in chunks]
    # Intervalles disjoints : [lower, upper_exclusive[.
    width = max(50, ((max(lengths, default=0) // 10 + 49) // 50) * 50)
    bins = []
    for lower in range(0, max(lengths, default=0) + 1, width):
        count = sum(lower <= n < lower + width for n in lengths)
        bins.append({'lower': lower, 'upper_exclusive': lower + width, 'count': count})
    terms = [{'label': label, 'variants': variants,
              'occurrences': sum(r['keywords'][label] for r in rows),
              'documents': sum(r['keywords'][label] > 0 for r in rows)} for label, variants in THEMES.items()]
    return {'filters': {'source': source, 'format': format},
            'summary': {'documents': len(rows), 'chunks': len(chunks),
                        'characters': sum(r['characters'] for r in rows), 'words': sum(r['words'] for r in rows)},
            'formats': dict(Counter(d['format'] for d in selected)),
            'chunk_lengths': {'unit': 'characters', 'min': min(lengths, default=0),
                              'max': max(lengths, default=0), 'mean': round(statistics.mean(lengths), 2) if lengths else 0,
                              'median': statistics.median(lengths) if lengths else 0, 'bins': bins},
            'keywords': terms, 'by_document': rows, 'index': index_info or {},
            'methodology': {'text_basis': 'textes nettoyés ; chevauchements des segments exclus des fréquences',
                            'normalization': 'minuscules, accents et ponctuation normalisés ; mots entiers ; variantes FR/EN explicites',
                            'fallback_documents': fallback,
                            'limitations': ['Les fréquences sont lexicales et ne constituent pas une classification sémantique.',
                                            'La présence d’un terme ne prouve ni une opinion ni la fiabilité du document.',
                                            'Les documents peuvent reprendre une même source ; le corpus n’est pas un échantillon représentatif.',
                                            'Les défauts du parsing et les passages non extraits peuvent affecter les comptes.']}}


def figures(analysis, normalized=False):
    """Figures Plotly sérialisables, sans CDN ni service de génération."""
    import plotly.graph_objects as go
    colors = ['#105d60', '#699b8c', '#bdcba9', '#d5b98f']
    fmt = analysis['formats']
    pie = go.Figure(go.Pie(labels=[s.upper() for s in fmt], values=list(fmt.values()), hole=.64,
                            marker={'colors': colors}, textinfo='label+value', sort=False,
                            hovertemplate='%{label} : %{value} documents (%{percent})<extra></extra>'))
    docs = sorted(analysis['by_document'], key=lambda d: (-d['chunks'], d['filename']))[:10][::-1]
    bar = go.Figure(go.Bar(x=[d['chunks'] for d in docs], y=[d['filename'] for d in docs], orientation='h',
                           customdata=[d['filename'] for d in docs], marker_color=colors[0],
                           hovertemplate='%{y}<br>%{x} passages<extra></extra>'))
    bar.update_layout(yaxis={'ticktext': [d['filename'][:25] + ('…' if len(d['filename']) > 25 else '') for d in docs],
                              'tickvals': [d['filename'] for d in docs]}, xaxis_title='Passages indexés', margin={'l': 185})
    bins = analysis['chunk_lengths']['bins']
    histogram = go.Figure(go.Bar(x=[str(b['lower']) + '–' + str(b['upper_exclusive'] - 1) for b in bins],
                                 y=[b['count'] for b in bins], marker_color=colors[1],
                                 hovertemplate='%{x} caractères<br>%{y} passages<extra></extra>'))
    histogram.update_layout(xaxis_title='Caractères par passage', yaxis_title='Nombre de passages')
    terms = analysis['keywords']
    words = analysis['summary']['words']
    values = [round(t['occurrences'] * 1000 / words, 3) if words else 0 for t in terms] if normalized else [t['occurrences'] for t in terms]
    keyword = go.Figure(go.Bar(x=values[::-1], y=[t['label'] for t in terms][::-1], orientation='h',
                               marker_color=colors[0], hovertemplate='%{y}<br>%{x}<extra></extra>'))
    keyword.update_layout(margin={'l': 185}, xaxis_title='Occurrences / 1 000 mots' if normalized else 'Occurrences lexicales')
    matrix_docs = sorted(analysis['by_document'], key=lambda d: (-sum(d['keywords'].values()), d['filename']))[:12]
    key = 'per_1000_words' if normalized else 'keywords'
    matrix = go.Figure(go.Heatmap(z=[[d[key][t['label']] for t in terms] for d in matrix_docs],
                                  x=[t['label'] for t in terms], y=[d['filename'] for d in matrix_docs],
                                  customdata=[[d['filename']] * len(terms) for d in matrix_docs],
                                  colorscale=[[0, '#f1f5ef'], [1, colors[0]]],
                                  hovertemplate='%{y}<br>%{x} : %{z}<extra></extra>',
                                  colorbar={'title': {'text': '/ 1 000 mots' if normalized else 'Occurrences'}}))
    matrix.update_layout(height=500, margin={'l': 200, 'b': 145}, yaxis={'autorange': 'reversed',
                         'ticktext': [d['filename'][:26] + ('…' if len(d['filename']) > 26 else '') for d in matrix_docs],
                         'tickvals': [d['filename'] for d in matrix_docs]}, xaxis={'tickangle': -28})
    result = {}
    for name, fig in [('formats', pie), ('documents', bar), ('lengths', histogram), ('keywords', keyword), ('themes', matrix)]:
        fig.update_layout(template='none', font={'family': 'Arial, sans-serif', 'size': 11, 'color': '#253539'},
                          paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', height=fig.layout.height or 345,
                          margin={'t': 20, 'r': 22, 'b': fig.layout.margin.b or 60, 'l': fig.layout.margin.l or 55},
                          showlegend=name == 'formats')
        # to_json garantit un contrat JSON standard, indépendant des objets Plotly.
        result[name] = json.loads(fig.to_json())
    return result
