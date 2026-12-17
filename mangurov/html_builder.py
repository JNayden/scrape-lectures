from __future__ import annotations

import html

from mangurov.api import Post

# A5 (148×210 mm), ~11–12 pt — типичен плътен български текст
WORDS_PER_A5_PAGE = 300


def format_words(n: int) -> str:
    return f"{n:,}".replace(",", "\u202f")


def a5_page_count(word_count: int) -> int:
    return max(1, (word_count + WORDS_PER_A5_PAGE - 1) // WORDS_PER_A5_PAGE)


def build_post_page(post: Post, content_html: str) -> str:
    title = html.escape(post.title)
    date = html.escape(post.date[:10] if post.date else "")
    categories = html.escape(", ".join(post.categories))
    original = html.escape(post.url)
    word_count = post.structure.get("word_count")
    words_meta = ""
    article_attrs = ""
    progress_block = ""
    if word_count is not None:
        pages = a5_page_count(word_count)
        words_meta = (
            f'\n        <div class="meta">{format_words(word_count)} думи'
            f" · {pages} A5 стр.</div>"
        )
        article_attrs = (
            f' data-word-count="{word_count}"'
            f' data-a5-words-per-page="{WORDS_PER_A5_PAGE}"'
        )
        progress_block = """
  <div class="reading-progress" hidden role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" aria-label="Напредък при четене">
    <div class="reading-progress__track"><div class="reading-progress__fill"></div></div>
    <p class="reading-progress__text"></p>
  </div>
  <script src="../static/reading-progress.js" defer></script>"""

    return f"""<!DOCTYPE html>
<html lang="bg">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <link rel="stylesheet" href="../static/site.css">
</head>
<body>
  <header class="page-header">
    <nav><a href="../index.html">&larr; Index</a> <a href="../golgota.html">Голгота</a> <a href="../search.html">Търсене</a> <a href="../structure.html">Structure</a></nav>
  </header>
  <main>
    <article{article_attrs}>
      <header>
        <h1>{title}</h1>
        <time datetime="{date}">{date}</time>
        <div class="meta">{categories}</div>
        <div class="meta"><a href="{original}">Original</a></div>{words_meta}
      </header>
      {content_html}
    </article>
  </main>{progress_block}
</body>
</html>
"""
