from __future__ import annotations

import html
import json
from collections import defaultdict
from pathlib import Path

from mangurov.api import Post
from mangurov.html_builder import format_words


def _post_to_manifest_entry(post: Post) -> dict:
    return {
        "id": post.id,
        "title": post.title,
        "url": post.url,
        "slug": post.slug,
        "date": post.date,
        "modified": post.modified,
        "categories": post.categories,
        "local_path": post.local_path,
        "structure": post.structure,
    }


def build_manifest(posts: list[Post]) -> list[dict]:
    return [_post_to_manifest_entry(p) for p in posts]


def write_manifest(posts: list[Post], output_dir: Path) -> None:
    manifest = build_manifest(posts)
    path = output_dir / "manifest.json"
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")


def build_index_html(posts: list[Post]) -> str:
    by_category: dict[str, list[Post]] = defaultdict(list)
    for post in posts:
        cat = post.categories[0] if post.categories else "Uncategorized"
        by_category[cat].append(post)

    category_order = [
        "Слънчеви лъчи",
        "Лекции 2016-2017",
        "Лекции 2015-2016 г.",
        "Лекции 2014-2015",
        "28 упражнения",
        "Книги",
        "Преводи на антроп. литература",
        "Uncategorized",
    ]

    sections: list[str] = []
    seen = set(by_category.keys())

    for cat in category_order:
        if cat in by_category:
            sections.append(_category_section(cat, by_category[cat]))
            seen.discard(cat)

    for cat in sorted(seen):
        sections.append(_category_section(cat, by_category[cat]))

    body = "\n".join(sections)

    return f"""<!DOCTYPE html>
<html lang="bg">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Mangurov – Local Mirror</title>
  <link rel="stylesheet" href="static/site.css">
</head>
<body>
  <header class="page-header">
    <h1>Mangurov</h1>
    <p>Публикуване на книги и лекции на Димитър Мангуров</p>
    <nav>
      <a href="structure.html">Structure Report</a>
      <a href="golgota.html">Трите Голготи</a>
      <a href="search.html">Търсене</a>
    </nav>
  </header>
  <main>
    <p>{len(posts)} posts scraped locally.</p>
    {body}
  </main>
</body>
</html>
"""


def _category_section(category: str, posts: list[Post]) -> str:
    sorted_posts = sorted(posts, key=lambda p: p.date, reverse=True)
    items = []
    for post in sorted_posts:
        date = html.escape(post.date[:10] if post.date else "")
        title = html.escape(post.title)
        link = html.escape(post.local_path)
        wc = post.structure.get("word_count")
        words = (
            f' <span class="word-count">{format_words(wc)} думи</span>'
            if wc is not None
            else ""
        )
        items.append(
            f'<li><span class="date">{date}</span>'
            f'<a href="{link}">{title}</a>{words}</li>'
        )

    cat = html.escape(category)
    return f"""<section class="category-section">
  <h2>{cat} ({len(posts)})</h2>
  <ul class="post-list">
    {"".join(items)}
  </ul>
</section>"""


def write_index(posts: list[Post], output_dir: Path) -> None:
    path = output_dir / "index.html"
    path.write_text(build_index_html(posts), encoding="utf-8")
