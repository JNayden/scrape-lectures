from __future__ import annotations

import re
from collections import Counter, defaultdict
from itertools import combinations
from typing import Any

from bs4 import BeautifulSoup

from mangurov.api import Post

THEME_KEYWORDS = [
    "Рудолф Щайнер",
    "Щайнер",
    "Беинса Дуно",
    "Беинса",
    "Христос",
    "Исус",
    "Ариман",
    "Луцифер",
    "антропософ",
    "вечен Аз",
    "Майчината ложа",
    "Голгота",
    "Елохим",
    "Михаил",
    "София",
    "карм",
    "Фатима",
    "Томберг",
]

SERIES_CATEGORIES: dict[str, tuple[int, int]] = {
    "Лекции 2014-2015": (1, 10),
    "Лекции 2015-2016 г.": (11, 20),
    "Лекции 2016-2017": (21, 30),
    "28 упражнения": (1, 28),
}

LECTURE_INTRO_RE = re.compile(
    r"Лекция\s+(?:<a[^>]*>)?изнесена(?:</a>)?\s+от\s+Димитър\s+Мангуров\s+"
    r"на\s+(\d{1,2}\.\d{1,2}\.\d{4})\s+г\.\s+(?:във|в)\s+(.+?)(?:\s*&nbsp;|\s*$|<)",
    re.IGNORECASE | re.DOTALL,
)

PLAIN_INTRO_RE = re.compile(
    r"Лекция,?\s+.*?изнесена\s+от\s+Димитър\s+Мангуров\s+на\s+(\d{1,2}\.\d{1,2}\.\d{4})\s*(?:г\.)?\s+"
    r"(?:във|в)\s+(.+?)(?:\s+Днес|\s+От|\s+Скъ|\s+Der|\s*$)",
    re.IGNORECASE | re.DOTALL,
)

DELIVERY_DATE_RE = re.compile(
    r"(?:на\s+)?(\d{1,2}\.\d{1,2}\.\d{4})\s*(?:г\.)?"
)
SERIES_NUMBER_RE = re.compile(r"^(\d+)\.")
YOUTUBE_RE = re.compile(r"https?://(?:www\.)?(?:youtube\.com/watch\?v=|youtu\.be/)[^\s\"'<>]+")


def _plain_text(html_content: str, limit: int | None = 2000) -> str:
    soup = BeautifulSoup(html_content, "html.parser")
    text = soup.get_text(" ", strip=True)
    if limit is None:
        return text
    return text[:limit]


def _word_count(html_content: str) -> int:
    return len(_plain_text(html_content, limit=None).split())


def _opening_text(html_content: str) -> str:
    soup = BeautifulSoup(html_content, "html.parser")
    parts: list[str] = []
    for el in soup.find_all(["p", "div"], limit=8):
        parts.append(el.get_text(" ", strip=True))
    return " ".join(parts)[:3000]


def extract_post_structure(post: Post) -> dict[str, Any]:
    opening = _opening_text(post.content)
    plain = _plain_text(post.content)

    series_match = SERIES_NUMBER_RE.match(post.title.strip())
    series_number = int(series_match.group(1)) if series_match else None

    delivery_date = None
    venue = None
    has_lecture_intro = bool(re.search(r"изнесена", opening, re.I))

    intro_match = LECTURE_INTRO_RE.search(post.content)
    if intro_match:
        delivery_date = intro_match.group(1)
        venue = intro_match.group(2).strip()
    else:
        plain_match = PLAIN_INTRO_RE.search(opening) or PLAIN_INTRO_RE.search(plain)
        if plain_match:
            delivery_date = plain_match.group(1)
            venue = plain_match.group(2).strip()
        elif has_lecture_intro:
            date_match = DELIVERY_DATE_RE.search(opening)
            if date_match:
                delivery_date = date_match.group(1)

    youtube_match = YOUTUBE_RE.search(post.content)
    youtube_url = youtube_match.group(0) if youtube_match else None

    footnote_count = len(re.findall(r'id="_ftn\d+"', post.content))
    footnote_count += len(re.findall(r'id="_ftnref\d+"', post.content))

    soup = BeautifulSoup(post.content, "html.parser")
    paragraph_count = len(soup.find_all("p"))
    word_count = _word_count(post.content)

    return {
        "series_number": series_number,
        "delivery_date": delivery_date,
        "venue": venue,
        "youtube_url": youtube_url,
        "footnote_count": footnote_count // 2 if footnote_count else 0,
        "word_count": word_count,
        "paragraph_count": paragraph_count,
        "has_lecture_intro": has_lecture_intro,
    }


def analyze_posts(posts: list[Post]) -> dict[str, Any]:
    for post in posts:
        post.structure = extract_post_structure(post)

    return {
        "summary": _build_summary(posts),
        "series": _build_series(posts),
        "themes": _build_themes(posts),
        "related": _build_related(posts),
        "timeline": _build_timeline(posts),
    }


def _build_summary(posts: list[Post]) -> dict[str, Any]:
    with_youtube = sum(1 for p in posts if p.structure.get("youtube_url"))
    with_intro = sum(1 for p in posts if p.structure.get("has_lecture_intro"))
    with_delivery = sum(1 for p in posts if p.structure.get("delivery_date"))

    by_category: dict[str, list[int]] = defaultdict(list)
    for post in posts:
        cat = post.categories[0] if post.categories else "Uncategorized"
        by_category[cat].append(post.structure.get("word_count", 0))

    avg_by_category = {
        cat: round(sum(counts) / len(counts)) if counts else 0
        for cat, counts in by_category.items()
    }

    return {
        "total_posts": len(posts),
        "with_youtube": with_youtube,
        "with_youtube_pct": round(100 * with_youtube / len(posts), 1) if posts else 0,
        "with_lecture_intro": with_intro,
        "with_delivery_date": with_delivery,
        "avg_word_count_by_category": avg_by_category,
    }


def _build_series(posts: list[Post]) -> dict[str, Any]:
    result: dict[str, Any] = {}

    for category, (min_num, max_num) in SERIES_CATEGORIES.items():
        cat_posts = [p for p in posts if category in p.categories]
        numbered = [p for p in cat_posts if p.structure.get("series_number") is not None]

        entries = []
        numbers_seen: dict[int, list[str]] = defaultdict(list)

        for post in sorted(numbered, key=lambda p: p.structure["series_number"]):
            num = post.structure["series_number"]
            numbers_seen[num].append(post.title)
            entries.append({
                "number": num,
                "title": post.title,
                "delivery_date": post.structure.get("delivery_date"),
                "date": post.date[:10] if post.date else None,
                "local_path": post.local_path,
                "id": post.id,
            })

        present = set(numbers_seen.keys())
        expected = set(range(min_num, max_num + 1))
        gaps = sorted(expected - present)
        duplicates = {str(k): v for k, v in numbers_seen.items() if len(v) > 1}

        result[category] = {
            "entries": entries,
            "gaps": gaps,
            "duplicates": duplicates,
            "expected_range": [min_num, max_num],
        }

    return result


def _term_pattern(term: str) -> re.Pattern[str]:
    return re.compile(
        rf"(?<![\w\u0400-\u04FF]){re.escape(term)}(?![\w\u0400-\u04FF])",
        re.IGNORECASE,
    )


def _terms_in_text(text: str) -> set[str]:
    found: set[str] = set()
    for term in THEME_KEYWORDS:
        if _term_pattern(term).search(text):
            found.add(term)
    return found


def _build_themes(posts: list[Post]) -> dict[str, Any]:
    term_posts: dict[str, list[dict]] = defaultdict(list)
    cooccurrence: Counter = Counter()

    for post in posts:
        plain = _plain_text(post.content, limit=100000)
        terms = _terms_in_text(plain)
        entry = {"id": post.id, "title": post.title, "local_path": post.local_path}

        for term in terms:
            term_posts[term].append(entry)

        for a, b in combinations(sorted(terms), 2):
            cooccurrence[(a, b)] += 1

    themes = {
        term: {"count": len(entries), "posts": entries}
        for term, entries in sorted(term_posts.items(), key=lambda x: -len(x[1]))
    }

    top_pairs = [
        {"terms": list(pair), "count": count}
        for pair, count in cooccurrence.most_common(20)
    ]

    return {"terms": themes, "cooccurrence": top_pairs}


def _build_related(posts: list[Post]) -> list[dict]:
    post_terms: dict[int, set[str]] = {}
    post_map: dict[int, Post] = {p.id: p for p in posts}

    for post in posts:
        plain = _plain_text(post.content, limit=100000)
        post_terms[post.id] = _terms_in_text(plain)

    pairs: list[dict] = []
    ids = list(post_map.keys())

    for i, id_a in enumerate(ids):
        for id_b in ids[i + 1 :]:
            shared = post_terms[id_a] & post_terms[id_b]
            if len(shared) >= 3:
                pa, pb = post_map[id_a], post_map[id_b]
                pairs.append({
                    "post_a": {"id": pa.id, "title": pa.title, "local_path": pa.local_path},
                    "post_b": {"id": pb.id, "title": pb.title, "local_path": pb.local_path},
                    "shared_terms": sorted(shared),
                    "shared_count": len(shared),
                })

    pairs.sort(key=lambda x: -x["shared_count"])
    return pairs[:50]


def _build_timeline(posts: list[Post]) -> list[dict]:
    entries = []
    for post in posts:
        delivery = post.structure.get("delivery_date")
        if delivery:
            entries.append({
                "delivery_date": delivery,
                "title": post.title,
                "venue": post.structure.get("venue"),
                "local_path": post.local_path,
                "id": post.id,
            })

    def sort_key(entry: dict) -> tuple:
        parts = entry["delivery_date"].split(".")
        if len(parts) == 3:
            d, m, y = parts
            return (int(y), int(m), int(d))
        return (0, 0, 0)

    return sorted(entries, key=sort_key, reverse=True)
