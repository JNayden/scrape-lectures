from __future__ import annotations

import html

from mangurov.api import Post


def build_post_page(post: Post, content_html: str) -> str:
    title = html.escape(post.title)
    date = html.escape(post.date[:10] if post.date else "")
    categories = html.escape(", ".join(post.categories))
    original = html.escape(post.url)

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
    <nav><a href="../index.html">&larr; Index</a> <a href="../structure.html">Structure</a></nav>
  </header>
  <main>
    <article>
      <header>
        <h1>{title}</h1>
        <time datetime="{date}">{date}</time>
        <div class="meta">{categories}</div>
        <div class="meta"><a href="{original}">Original</a></div>
      </header>
      {content_html}
    </article>
  </main>
</body>
</html>
"""
