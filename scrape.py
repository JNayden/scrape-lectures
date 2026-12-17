#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

import requests

from mangurov.api import Post, USER_AGENT, fetch_all_posts
from mangurov.assets import process_images
from mangurov.html_builder import build_post_page
from mangurov.index_builder import write_index, write_manifest
from mangurov.report_builder import write_structure_report
from mangurov.structure import analyze_posts, extract_post_structure


def _posts_from_manifest(output_dir: Path) -> list[Post]:
    manifest_path = output_dir / "manifest.json"
    if not manifest_path.exists():
        print(f"Error: {manifest_path} not found. Run a full scrape first.", file=sys.stderr)
        sys.exit(1)

    raw_posts = json.loads(manifest_path.read_text(encoding="utf-8"))
    posts: list[Post] = []
    for entry in raw_posts:
        post = Post(
            id=entry["id"],
            title=entry["title"],
            url=entry["url"],
            slug=entry.get("slug", ""),
            date=entry.get("date", ""),
            modified=entry.get("modified", ""),
            content="",
            categories=entry.get("categories", []),
            category_slugs=[],
            structure=entry.get("structure", {}),
        )
        html_path = output_dir / post.local_path
        if html_path.exists():
            html_text = html_path.read_text(encoding="utf-8")
            start = html_text.find("<article>")
            end = html_text.find("</article>")
            if start != -1 and end != -1:
                inner = html_text[start:end]
                header_end = inner.find("</header>")
                if header_end != -1:
                    post.content = inner[header_end + len("</header>") :].strip()
        posts.append(post)
    return posts


def _copy_static(output_dir: Path, project_root: Path) -> None:
    src = project_root / "static"
    dst = output_dir / "static"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def run_scrape(
    output_dir: Path,
    *,
    skip_images: bool = False,
    force: bool = False,
    analyze_only: bool = False,
) -> None:
    project_root = Path(__file__).resolve().parent

    if analyze_only:
        posts = _posts_from_manifest(output_dir)
        for post in posts:
            post.structure = extract_post_structure(post)
        structure = analyze_posts(posts)
        write_manifest(posts, output_dir)
        write_structure_report(structure, output_dir)
        print(f"Analysis complete: {len(posts)} posts")
        return

    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "posts").mkdir(exist_ok=True)

    print("Fetching posts...")
    posts = fetch_all_posts()
    print(f"Fetched {len(posts)} posts")

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    for i, post in enumerate(posts, 1):
        print(f"[{i}/{len(posts)}] {post.title[:60]}...")
        content_html = process_images(
            post,
            output_dir,
            skip=skip_images,
            force=force,
            session=session,
        )
        page_html = build_post_page(post, content_html)
        post_path = output_dir / post.local_path
        post_path.write_text(page_html, encoding="utf-8")

    print("Analyzing structure...")
    structure = analyze_posts(posts)

    print("Writing manifest and index...")
    write_manifest(posts, output_dir)
    write_index(posts, output_dir)
    write_structure_report(structure, output_dir)
    _copy_static(output_dir, project_root)

    print(f"Done. Output in {output_dir}/")
    print(f"  - {len(posts)} posts in posts/")
    print(f"  - index.html, structure.html, manifest.json, structure.json")


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape mangurov.wordpress.com")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("output"),
        help="Output directory (default: output/)",
    )
    parser.add_argument(
        "--skip-images",
        action="store_true",
        help="Skip image downloads",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-download images even if they exist",
    )
    parser.add_argument(
        "--analyze-only",
        action="store_true",
        help="Re-run structure analysis on existing output",
    )
    args = parser.parse_args()

    run_scrape(
        args.output,
        skip_images=args.skip_images,
        force=args.force,
        analyze_only=args.analyze_only,
    )


if __name__ == "__main__":
    main()
