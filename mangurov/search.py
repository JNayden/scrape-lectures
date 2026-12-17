from __future__ import annotations

import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

from mangurov.api import Post


def _plain_text(html_content: str) -> str:
    soup = BeautifulSoup(html_content, "html.parser")
    return soup.get_text("\n", strip=True)


def build_search_index(posts: list[Post]) -> dict:
    entries = []
    for post in posts:
        if not post.content:
            continue
        text = _plain_text(post.content)
        entries.append({
            "id": post.id,
            "title": post.title,
            "local_path": post.local_path,
            "categories": post.categories,
            "date": post.date[:10] if post.date else None,
            "text": text,
        })
    return {"posts": entries}


def write_search_index(posts: list[Post], output_dir: Path) -> None:
    index = build_search_index(posts)
    payload = json.dumps(index, ensure_ascii=False)

    json_path = output_dir / "search_index.json"
    json_path.write_text(payload, encoding="utf-8")

    js_path = output_dir / "search_index.js"
    js_path.write_text(f"window.SEARCH_INDEX = {payload};\n", encoding="utf-8")
