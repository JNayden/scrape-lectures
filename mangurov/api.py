from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import requests

API_BASE = "https://public-api.wordpress.com/rest/v1.1/sites/mangurov.wordpress.com"
USER_AGENT = "scrape-lectures/1.0 (+https://github.com/local/mangurov-scraper)"
PAGE_SIZE = 100


@dataclass
class Post:
    id: int
    title: str
    url: str
    slug: str
    date: str
    modified: str
    content: str
    categories: list[str]
    category_slugs: list[str]
    featured_image: str | None = None
    structure: dict[str, Any] = field(default_factory=dict)

    @property
    def filename(self) -> str:
        # Use numeric ID only — WordPress slugs are URL-encoded (%d0%...) which
        # breaks local file:// links when browsers decode href paths.
        return f"{self.id}.html"

    @property
    def local_path(self) -> str:
        return f"posts/{self.filename}"


def _session() -> requests.Session:
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    return session


def _parse_post(raw: dict[str, Any]) -> Post:
    categories = raw.get("categories") or {}
    if isinstance(categories, dict):
        category_names = [c["name"] for c in categories.values()]
        category_slugs = list(categories.keys())
    else:
        category_names = []
        category_slugs = []

    return Post(
        id=raw["ID"],
        title=raw["title"],
        url=raw["URL"],
        slug=raw.get("slug", ""),
        date=raw.get("date", ""),
        modified=raw.get("modified", ""),
        content=raw.get("content", ""),
        categories=category_names,
        category_slugs=category_slugs,
        featured_image=raw.get("featured_image"),
    )


def fetch_all_posts() -> list[Post]:
    """Fetch all posts from the WordPress.com REST API with pagination."""
    session = _session()
    posts: list[Post] = []
    page = 1

    while True:
        response = session.get(
            f"{API_BASE}/posts",
            params={"number": PAGE_SIZE, "page": page},
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()

        batch = data.get("posts") or []
        if not batch:
            break

        posts.extend(_parse_post(p) for p in batch)

        found = data.get("found", len(posts))
        if len(posts) >= found:
            break
        page += 1

    return posts
