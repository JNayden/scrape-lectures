from __future__ import annotations

import hashlib
import re
import time
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from mangurov.api import Post, USER_AGENT

IMAGE_DELAY = 0.2


def _extension_from_url(url: str) -> str:
    path = urlparse(url).path
    suffix = Path(path).suffix.lower()
    if suffix in {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"}:
        return suffix
    return ".jpg"


def _local_image_name(post_id: int, url: str) -> str:
    digest = hashlib.md5(url.encode()).hexdigest()[:10]
    return f"{post_id}-{digest}{_extension_from_url(url)}"


def _collect_image_urls(post: Post) -> list[str]:
    urls: list[str] = []
    seen: set[str] = set()

    def add(url: str | None) -> None:
        if url and url not in seen:
            seen.add(url)
            urls.append(url)

    add(post.featured_image)

    soup = BeautifulSoup(post.content, "html.parser")
    for img in soup.find_all("img"):
        add(img.get("src"))
        add(img.get("data-src"))

    return urls


def process_images(
    post: Post,
    output_dir: Path,
    *,
    skip: bool = False,
    force: bool = False,
    session: requests.Session | None = None,
) -> str:
    """Download images and rewrite URLs in post content. Returns updated HTML."""
    if skip:
        return post.content

    images_dir = output_dir / "assets" / "images"
    images_dir.mkdir(parents=True, exist_ok=True)

    http = session or requests.Session()
    if session is None:
        http.headers.update({"User-Agent": USER_AGENT})

    url_map: dict[str, str] = {}

    for url in _collect_image_urls(post):
        filename = _local_image_name(post.id, url)
        local_path = images_dir / filename
        relative = f"../assets/images/{filename}"

        if not local_path.exists() or force:
            try:
                resp = http.get(url, timeout=30)
                resp.raise_for_status()
                local_path.write_bytes(resp.content)
                time.sleep(IMAGE_DELAY)
            except requests.RequestException:
                continue

        if local_path.exists():
            url_map[url] = relative

    if not url_map:
        return post.content

    content = post.content
    for remote, local in url_map.items():
        content = content.replace(remote, local)

    return content
