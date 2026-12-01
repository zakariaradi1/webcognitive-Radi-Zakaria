'use strict';
(() => {
  const el = id => document.getElementById(id);
  let current = null, sequence = 0, controller = null;
  const ids = ['formats', 'documents', 'lengths', 'keywords', 'themes'];
  const config = {responsive: true, displaylogo: false, scrollZoom: false,
    modeBarButtonsToRemove: ['lasso2d', 'select2d'], toImageButtonOptions: {format: 'png', scale: 2}};
  const number = n => Number(n).toLocaleString('fr-FR');
  function sourceFilter(name) {
    if ([...el('analytics-source').options].some(o => o.value === name)) {
      el('analytics-source').value = name;
      load();
    }
  }
  function definitions(data) {
    const list = document.createElement('ul');
    data.keywords.forEach(term => {
      const li = document.createElement('li');
      li.textContent = `${term.label} : ${term.variants.join(', ')} — présent dans ${term.documents} document(s).`;
      list.append(li);
    });
    el('keyword-definitions').replaceChildren(list);
    el('analysis-sources').replaceChildren();
    data.by_document.forEach(doc => {
      const row = document.createElement('tr');
      [doc.filename, number(doc.words), number(doc.chunks)].forEach(value => {
        const cell = document.createElement('td'); cell.textContent = value; row.append(cell);
      });
      const cell = document.createElement('td'), link = document.createElement('a');
      link.href = doc.download_url; link.textContent = 'Télécharger ↗'; link.setAttribute('download', '');
      cell.append(link); row.append(cell); el('analysis-sources').append(row);
    });
  }
  async function draw(data) {
    for (const id of ids) {
      const target = el(id + '-chart');
      if (!data.summary.documents) {
        if (window.Plotly && target.data) Plotly.purge(target);
        target.textContent = 'Aucun document pour ces filtres.';
        continue;
      }
      const fig = data.figures[id];
      // Axes raccourcis pour les écrans étroits, noms complets dans les infobulles.
      const layout = JSON.parse(JSON.stringify(fig.layout));
      layout.font = {...layout.font, family: '-apple-system, BlinkMacSystemFont, Segoe UI, Arial, sans-serif', color: '#385463', size: 11};
      layout.paper_bgcolor = 'rgba(0,0,0,0)';
      layout.plot_bgcolor = 'rgba(0,0,0,0)';
      const traces = JSON.parse(JSON.stringify(fig.data));
      for (const trace of traces) {
        if (trace.type === 'bar') trace.marker = {...trace.marker, color: id === 'lengths' ? '#76b8a7' : '#087c75'};
        if (trace.type === 'pie') trace.marker = {...trace.marker, colors: ['#087c75', '#6d9eb6', '#c4cfae', '#dfbd92']};
        if (trace.type === 'heatmap') trace.colorscale = [[0, '#f4f8f7'], [1, '#087c75']];
      }
      if (window.innerWidth < 620) {
        layout.font.size = 9;
        layout.margin.l = ['documents', 'keywords', 'themes'].includes(id) ? 115 : 40;
        layout.margin.r = id === 'themes' ? 65 : 15;
        if (layout.yaxis?.ticktext) layout.yaxis.ticktext = layout.yaxis.ticktext.map(x => x.length > 16 ? x.slice(0, 15) + '…' : x);
        if (id === 'themes') { layout.height = 525; layout.xaxis.tickangle = -60; layout.margin.b = 155; }
      }
      await Plotly.react(target, traces, layout, config);
      if (['documents', 'themes'].includes(id)) {
        target.removeAllListeners('plotly_click');
        target.on('plotly_click', event => {
          const name = event.points?.[0]?.customdata;
          if (typeof name === 'string') sourceFilter(name);
        });
      }
    }
  }
  async function load() {
    const request = ++sequence;
    if (controller) controller.abort();
    controller = new AbortController();
    current = null; el('analytics-export').disabled = true;
    el('analytics-status').textContent = 'Calcul des indicateurs…';
    const query = new URLSearchParams();
    if (el('analytics-format').value) query.set('format', el('analytics-format').value);
    if (el('analytics-source').value) query.set('source', el('analytics-source').value);
    query.set('normalized', el('analytics-normalized').value);
    try {
      const response = await fetch('/api/analytics?' + query, {signal: controller.signal});
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || 'Analyse indisponible.');
      if (request !== sequence) return;
      if (!window.Plotly) throw new Error('La bibliothèque graphique locale est indisponible. Installez les dépendances du projet.');
      await draw(data);
      if (request !== sequence) return;
      current = data; definitions(data);
      const s = data.summary, lengths = data.chunk_lengths;
      el('analytics-status').textContent = `${number(s.documents)} documents · ${number(s.chunks)} passages · ${number(s.words)} mots analysés · fréquences sans chevauchement`;
      el('length-summary').textContent = `Min. ${number(lengths.min)} · médiane ${number(lengths.median)} · moyenne ${number(lengths.mean)} · max. ${number(lengths.max)} caractères.`;
      el('analytics-export').disabled = false;
    } catch (error) {
      if (error.name === 'AbortError' || request !== sequence) return;
      el('analytics-status').textContent = error.message;
      for (const id of ids) {
        const target = el(id + '-chart');
        if (window.Plotly && target.data) Plotly.purge(target);
        target.textContent = 'Analyse non disponible.';
      }
      el('analysis-sources').replaceChildren(); el('keyword-definitions').replaceChildren();
      el('length-summary').textContent = '';
    }
  }
  document.addEventListener('corpus-updated', event => {
    const selected = el('analytics-source').value;
    el('analytics-source').replaceChildren(new Option('Tout le corpus', ''));
    event.detail.by_document.forEach(d => el('analytics-source').append(new Option(d.filename, d.filename)));
    if ([...el('analytics-source').options].some(o => o.value === selected)) el('analytics-source').value = selected;
    load();
  });
  el('analytics-filters').addEventListener('submit', event => event.preventDefault());
  ['format', 'source', 'normalized'].forEach(id => el('analytics-' + id).addEventListener('change', load));
  el('analytics-reset').addEventListener('click', () => {
    el('analytics-format').value = ''; el('analytics-source').value = ''; el('analytics-normalized').value = 'false'; load();
  });
  el('analytics-export').addEventListener('click', () => {
    if (!current) return;
    const {figures, ...data} = current;
    const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], {type: 'application/json'}));
    const link = document.createElement('a'); link.href = url; link.download = 'analyse_webcognitive.json';
    document.body.append(link); link.click(); link.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
  const resize = () => { if (location.hash === '#dashboard') ids.forEach(id => {
    const target = el(id + '-chart'); if (window.Plotly && target.data) Plotly.Plots.resize(target);
  }); };
  window.addEventListener('hashchange', () => requestAnimationFrame(resize));
  // Si /api/stats a répondu avant le chargement de ce script.
  if (typeof stats !== 'undefined' && stats) {
    document.dispatchEvent(new CustomEvent('corpus-updated', {detail: stats}));
  }
})();
