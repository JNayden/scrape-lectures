from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any


def build_structure_html(structure: dict[str, Any]) -> str:
    summary = structure["summary"]
    sections = [
        _summary_section(summary),
        _series_section(structure["series"]),
        _timeline_section(structure["timeline"]),
        _themes_section(structure["themes"]),
        _related_section(structure["related"]),
    ]

    return f"""<!DOCTYPE html>
<html lang="bg">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Structure Report – Mangurov</title>
  <link rel="stylesheet" href="static/site.css">
</head>
<body>
  <header class="page-header">
    <h1>Structure Report</h1>
    <nav><a href="index.html">&larr; Index</a> <a href="golgota.html">Голгота</a> <a href="search.html">Търсене</a></nav>
  </header>
  <main>
    {"".join(sections)}
  </main>
</body>
</html>
"""


def _summary_section(summary: dict[str, Any]) -> str:
    cards = [
        ("Total posts", summary["total_posts"]),
        ("With YouTube", f'{summary["with_youtube"]} ({summary["with_youtube_pct"]}%)'),
        ("With lecture intro", summary["with_lecture_intro"]),
        ("With delivery date", summary["with_delivery_date"]),
    ]

    cards_html = "".join(
        f'<div class="stat-card"><div class="value">{html.escape(str(v))}</div>'
        f'<div class="label">{html.escape(k)}</div></div>'
        for k, v in cards
    )

    avg_rows = "".join(
        f"<tr><td>{html.escape(cat)}</td><td>{count}</td></tr>"
        for cat, count in sorted(
            summary["avg_word_count_by_category"].items(),
            key=lambda x: -x[1],
        )
    )

    return f"""<section>
  <h2>Summary</h2>
  <div class="stats-grid">{cards_html}</div>
  <h3>Average word count by category</h3>
  <table>
    <thead><tr><th>Category</th><th>Avg words</th></tr></thead>
    <tbody>{avg_rows}</tbody>
  </table>
</section>"""


def _series_section(series: dict[str, Any]) -> str:
    parts = ['<section><h2>Series</h2>']

    for category, data in series.items():
        gaps = data["gaps"]
        duplicates = data["duplicates"]
        lo, hi = data["expected_range"]

        note_parts = []
        if gaps:
            note_parts.append(f"Gaps: {', '.join(map(str, gaps))}")
        if duplicates:
            note_parts.append(f"Duplicates: {', '.join(duplicates.keys())}")
        note = f'<p><em>{html.escape("; ".join(note_parts))}</em></p>' if note_parts else ""

        rows = []
        gap_set = set(gaps)
        dup_set = {int(k) for k in duplicates}

        for entry in data["entries"]:
            num = entry["number"]
            row_class = ""
            if num in gap_set:
                row_class = ' class="gap"'
            elif num in dup_set:
                row_class = ' class="duplicate"'

            rows.append(
                f"<tr{row_class}>"
                f'<td>{num}</td>'
                f'<td><a href="{html.escape(entry["local_path"])}">'
                f'{html.escape(entry["title"])}</a></td>'
                f'<td>{html.escape(entry.get("delivery_date") or "")}</td>'
                f"</tr>"
            )

        parts.append(f"""<h3>{html.escape(category)} (expected {lo}–{hi})</h3>
{note}
<table>
  <thead><tr><th>#</th><th>Title</th><th>Delivery date</th></tr></thead>
  <tbody>{"".join(rows)}</tbody>
</table>""")

    parts.append("</section>")
    return "".join(parts)


def _timeline_section(timeline: list[dict]) -> str:
    rows = "".join(
        f"<tr>"
        f'<td>{html.escape(e["delivery_date"])}</td>'
        f'<td><a href="{html.escape(e["local_path"])}">{html.escape(e["title"])}</a></td>'
        f'<td>{html.escape(e.get("venue") or "")}</td>'
        f"</tr>"
        for e in timeline[:100]
    )

    return f"""<section>
  <h2>Timeline (by delivery date)</h2>
  <table>
    <thead><tr><th>Date</th><th>Title</th><th>Venue</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
</section>"""


def _themes_section(themes: dict[str, Any]) -> str:
    tags = "".join(
        f'<a class="theme-tag" href="#theme-{html.escape(term, quote=True)}">'
        f'{html.escape(term)} <span class="count">({data["count"]})</span></a>'
        for term, data in themes["terms"].items()
    )

    term_sections = []
    for term, data in themes["terms"].items():
        items = "".join(
            f'<li><a href="{html.escape(p["local_path"])}">{html.escape(p["title"])}</a></li>'
            for p in data["posts"]
        )
        term_sections.append(
            f'<h3 id="theme-{html.escape(term, quote=True)}">{html.escape(term)} ({data["count"]})</h3>'
            f"<ul>{items}</ul>"
        )

    cooc_rows = "".join(
        f"<tr><td>{html.escape(' + '.join(p['terms']))}</td><td>{p['count']}</td></tr>"
        for p in themes["cooccurrence"]
    )

    return f"""<section>
  <h2>Themes</h2>
  <div>{tags}</div>
  {"".join(term_sections)}
  <h3>Top co-occurring term pairs</h3>
  <table>
    <thead><tr><th>Terms</th><th>Lectures</th></tr></thead>
    <tbody>{cooc_rows}</tbody>
  </table>
</section>"""


def _related_section(related: list[dict]) -> str:
    items = "".join(
        f'<div class="related-pair">'
        f'<a href="{html.escape(r["post_a"]["local_path"])}">{html.escape(r["post_a"]["title"])}</a>'
        f" &harr; "
        f'<a href="{html.escape(r["post_b"]["local_path"])}">{html.escape(r["post_b"]["title"])}</a>'
        f'<br><small>{html.escape(", ".join(r["shared_terms"]))} ({r["shared_count"]} shared)</small>'
        f"</div>"
        for r in related[:30]
    )

    return f"""<section>
  <h2>Related lectures (3+ shared themes)</h2>
  {items or "<p>No strongly related pairs found.</p>"}
</section>"""


def write_structure_report(structure: dict[str, Any], output_dir: Path) -> None:
    json_path = output_dir / "structure.json"
    json_path.write_text(json.dumps(structure, ensure_ascii=False, indent=2), encoding="utf-8")

    html_path = output_dir / "structure.html"
    html_path.write_text(build_structure_html(structure), encoding="utf-8")
