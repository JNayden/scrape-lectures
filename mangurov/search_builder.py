from __future__ import annotations

from pathlib import Path


def write_search_page(output_dir: Path) -> None:
    html = """<!DOCTYPE html>
<html lang="bg">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Търсене — Mangurov</title>
  <link rel="stylesheet" href="static/site.css">
  <style>
    .search-box { margin: 1.5rem 0; }
    .search-box input {
      width: 100%;
      max-width: 600px;
      font-size: 1.1rem;
      padding: 0.6rem 0.8rem;
      border: 1px solid #ccc;
      border-radius: 4px;
    }
    .search-filters { margin: 0.75rem 0; }
    .search-filters label { margin-right: 1rem; }
    .result-item {
      background: #fff;
      border: 1px solid #ddd;
      border-radius: 6px;
      padding: 1rem;
      margin-bottom: 1rem;
    }
    .result-item h3 { margin: 0 0 0.35rem; font-size: 1.05rem; }
    .result-meta { color: #666; font-size: 0.85rem; margin-bottom: 0.5rem; }
    .result-snippet { font-size: 0.95rem; line-height: 1.55; }
    .result-snippet mark { background: #fff3cd; padding: 0 2px; }
    #status { color: #666; margin-bottom: 1rem; }
  </style>
</head>
<body>
  <header class="page-header">
    <h1>Търсене в лекциите</h1>
    <nav>
      <a href="index.html">&larr; Index</a>
      <a href="golgota.html">Трите Голготи</a>
      <a href="structure.html">Structure</a>
    </nav>
  </header>
  <main>
    <div class="search-box">
      <input type="search" id="query" placeholder="Търси дума или фраза…" autofocus>
    </div>
    <div class="search-filters">
      <label><input type="checkbox" id="filter-golgota-first" value="first"> Първа Голгота</label>
      <label><input type="checkbox" id="filter-golgota-second" value="second"> Втора Голгота</label>
      <label><input type="checkbox" id="filter-golgota-third" value="third"> Трета Голгота</label>
      <label><input type="checkbox" id="filter-golgota-any" value="golgota"> Всяка Голгота</label>
    </div>
    <p id="status">Зареждане на индекса…</p>
    <div id="results"></div>
  </main>
  <script src="search_index.js"></script>
  <script>
    let index = window.SEARCH_INDEX || null;

    const PRESETS = {
      first: /първ(?:ата|и)?[^\\n]{0,80}?голгот|голгот[^\\n]{0,80}?първ|мистерия(?:та)?\\s+на\\s+голгот/i,
      second: /втор(?:ата|и)?[^\\n]{0,80}?голгот|втората\\s+голгота|беинса\\s+дуно[^\\n]{0,120}?голгот/i,
      third: /трет(?:ата|и)?[^\\n]{0,80}?голгот|тр(?:ите|и)[^\\n]{0,40}?голгот/i,
      golgota: /голгот[аи]/i,
    };

    function escapeHtml(s) {
      return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    }

    function snippet(text, query, radius = 140) {
      const lower = text.toLowerCase();
      const q = query.toLowerCase().trim();
      let pos = lower.indexOf(q);
      if (pos === -1) {
        pos = 0;
      }
      const start = Math.max(0, pos - radius);
      const end = Math.min(text.length, pos + q.length + radius);
      let chunk = text.slice(start, end);
      if (start > 0) chunk = '…' + chunk;
      if (end < text.length) chunk = chunk + '…';
      if (q.length >= 2) {
        const re = new RegExp('(' + q.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\\\$&') + ')', 'gi');
        chunk = escapeHtml(chunk).replace(re, '<mark>$1</mark>');
      } else {
        chunk = escapeHtml(chunk);
      }
      return chunk;
    }

    function activePresets() {
      const keys = [];
      if (document.getElementById('filter-golgota-first').checked) keys.push('first');
      if (document.getElementById('filter-golgota-second').checked) keys.push('second');
      if (document.getElementById('filter-golgota-third').checked) keys.push('third');
      if (document.getElementById('filter-golgota-any').checked) keys.push('golgota');
      return keys;
    }

    function matches(post, query) {
      const presets = activePresets();
      const hay = (post.title + '\\n' + post.text);
      if (presets.length) {
        return presets.some(k => PRESETS[k].test(hay));
      }
      if (!query || query.length < 2) return false;
      return hay.toLowerCase().includes(query.toLowerCase());
    }

    function render() {
      if (!index) return;
      const query = document.getElementById('query').value.trim();
      const presets = activePresets();
      if (!query && !presets.length) {
        document.getElementById('status').textContent = 'Въведете поне 2 символа или изберете филтър.';
        document.getElementById('results').innerHTML = '';
        return;
      }
      const hits = index.posts.filter(p => matches(p, query)).slice(0, 100);
      document.getElementById('status').textContent = hits.length + ' резултата' +
        (hits.length === 100 ? ' (първите 100)' : '');

      const html = hits.map(p => {
        const snip = snippet(p.text, query || 'голгот');
        return '<div class="result-item">' +
          '<h3><a href="' + escapeHtml(p.local_path) + '">' + escapeHtml(p.title) + '</a></h3>' +
          '<div class="result-meta">' + escapeHtml((p.date || '') + ' · ' + (p.categories || []).join(', ')) + '</div>' +
          '<div class="result-snippet">' + snip + '</div></div>';
      }).join('');
      document.getElementById('results').innerHTML = html || '<p>Няма резултати.</p>';
    }

    function initSearch() {
      if (index && index.posts) {
        document.getElementById('status').textContent =
          'Готово — ' + index.posts.length + ' лекции в индекса.';
        return;
      }
      document.getElementById('status').textContent =
        'Грешка при зареждане на search_index.js. ' +
        'Стартирайте: cd output && python -m http.server 8080 ' +
        'и отворете http://localhost:8080/search.html';
    }

    initSearch();

    document.getElementById('query').addEventListener('input', render);
    document.querySelectorAll('.search-filters input').forEach(el => {
      el.addEventListener('change', render);
    });
  </script>
</body>
</html>
"""
    path = output_dir / "search.html"
    path.write_text(html, encoding="utf-8")
