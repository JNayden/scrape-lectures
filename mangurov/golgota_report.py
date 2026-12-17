from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

TYPE_LABELS = {
    "first": "Първа Голгота",
    "second": "Втора Голгота",
    "third": "Трета Голгота",
    "general": "Голгота (общо)",
}


def _definitions_section(definitions: dict[str, dict[str, str]]) -> str:
    rows = []
    for key in ("first", "second", "third"):
        d = definitions[key]
        rows.append(
            f"<tr id=\"def-{key}\">"
            f"<th><a href=\"#golgota-{key}\">{html.escape(d['title'])}</a></th>"
            f"<td>{html.escape(d['when'])}</td>"
            f"<td>{html.escape(d['where'])}</td>"
            f"<td>{html.escape(d['actor'])}</td>"
            f"<td>{html.escape(d['fruit'])}</td>"
            f"</tr>"
        )

    return f"""<section>
  <h2>Трите Голготи — според лекциите на Мангуров</h2>
  <p>Кратко ръководство преди пасажите по-долу. Един параграф може да се отнася до повече от една Голгота.</p>
  <table>
    <thead>
      <tr><th></th><th>Кога</th><th>Къде</th><th>Кой</th><th>Какво се ражда</th></tr>
    </thead>
    <tbody>{"".join(rows)}</tbody>
  </table>
  <p><small>
    Втората Голгота е дело на Христос в свръхсетивния свят (края на XIX век);
    1899 г. е краят на малката Кали Юга.
    Третата е свързана с жертвата на Беинса Дуно през 1936 г. и раждането на нови морални сили.
    На физически план следствие от Втората е и Рождественското събрание на Щайнер (1925).
  </small></p>
</section>"""


def build_golgota_html(data: dict[str, Any]) -> str:
    summary = data["summary"]
    by_type = summary["by_type"]
    definitions = data.get("definitions", {})

    stats = "".join(
        f'<div class="stat-card"><div class="value">{by_type.get(k, 0)}</div>'
        f'<div class="label"><a href="#golgota-{k}">{html.escape(TYPE_LABELS[k])}</a></div></div>'
        for k in ("first", "second", "third", "general")
    )

    sections = []
    for gtype in ("first", "second", "third", "general"):
        items = [p for p in data["passages"] if gtype in p["golgota_types"]]
        if not items:
            continue
        sections.append(_type_section(gtype, items, definitions.get(gtype, {})))

    intro = _definitions_section(definitions) if definitions else ""

    return f"""<!DOCTYPE html>
<html lang="bg">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Трите Голготи — Mangurov</title>
  <link rel="stylesheet" href="static/site.css">
</head>
<body>
  <header class="page-header">
    <h1>Трите Голготи</h1>
    <p>Извлечени пасажи от лекциите на Димитър Мангуров</p>
    <nav>
      <a href="index.html">&larr; Index</a>
      <a href="search.html">Търсене</a>
      <a href="structure.html">Structure</a>
    </nav>
  </header>
  <main>
    {intro}
    <section>
      <h2>Обобщение</h2>
      <p>{summary["total_passages"]} пасажа в {summary["posts_with_golgota"]} лекции.</p>
      <div class="stats-grid">{stats}</div>
    </section>
    {"".join(sections)}
  </main>
</body>
</html>
"""


def _type_section(gtype: str, passages: list[dict], definition: dict[str, str]) -> str:
    label = TYPE_LABELS[gtype]
    blurb = ""
    if definition:
        blurb = (
            f'<p class="meta"><a href="#def-{gtype}">'
            f'{html.escape(definition.get("when", ""))} · '
            f'{html.escape(definition.get("actor", ""))} · '
            f'{html.escape(definition.get("fruit", ""))}'
            f"</a></p>"
        )

    blocks = []
    for p in passages:
        title = html.escape(p["title"])
        link = html.escape(p["local_path"])
        text = html.escape(p["text"])
        cat = html.escape(", ".join(p.get("categories") or []))
        date = html.escape(p.get("date") or "")
        blocks.append(
            f'<article class="golgota-passage">'
            f'<header><a href="{link}"><strong>{title}</strong></a>'
            f'<span class="meta"> — {date} · {cat}</span></header>'
            f'<p>{text}</p></article>'
        )

    return f"""<section id="golgota-{gtype}">
  <h2>{html.escape(label)} ({len(passages)} пасажа)</h2>
  {blurb}
  {"".join(blocks)}
</section>"""


def write_golgota_report(data: dict[str, Any], output_dir: Path) -> None:
    json_path = output_dir / "golgota.json"
    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    html_path = output_dir / "golgota.html"
    html_path.write_text(build_golgota_html(data), encoding="utf-8")
