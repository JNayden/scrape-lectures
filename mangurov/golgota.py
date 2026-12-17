from __future__ import annotations

import re
from typing import Any

from bs4 import BeautifulSoup

from mangurov.api import Post

GOLGOTA_DEFINITIONS: dict[str, dict[str, str]] = {
    "first": {
        "title": "Първа Голгота",
        "when": "Поврат на времената (33 г.)",
        "where": "Физически план — Голгота",
        "actor": "Христос",
        "fruit": "Победа над смъртта; спасено мислене; Петдесятница",
    },
    "second": {
        "title": "Втора Голгота",
        "when": "Край на XIX / начало на XX век (1899 — край на малката Кали Юга)",
        "where": "Свръхсетивен свят около Земята (макрокосмическа)",
        "actor": "Христос",
        "fruit": "Сили за трансформация на злото; етерен Христос; антропософия",
    },
    "third": {
        "title": "Трета Голгота",
        "when": "1936 г.",
        "where": "Етерен / земно-човешки план (микрокосмическа)",
        "actor": "Беинса Дуно и Христос",
        "fruit": "Нови морални сили; прощаване на злото в кармически смисъл",
    },
}

GOLGOTA_WORD = re.compile(r"[Гг]олгот[аи]|golgoth", re.IGNORECASE)

FIRST_GOLGOTA = re.compile(
    r"(?:"
    r"първ(?:ата|и|a)?|1-?\s*ва|I\.?\s*"
    r")"
    r"[^\n]{0,80}?"
    r"[Гг]олгот[аи]"
    r"|"
    r"[Гг]олгот[аи]"
    r"[^\n]{0,80}?"
    r"(?:първ(?:ата|и)?|разпят|разпяти|кръст|кръста|възкресени|гроба\s+на\s+голгот)"
    r"|"
    r"Мистерия(?:та)?\s+на\s+[Гг]олгот[аи]"
    r"|"
    r"мистерия(?:та)?\s+на\s+голгот"
    r"|"
    r"Поврат(?:а|а)?\s+на\s+времената[^\n]{0,80}?(?:голгот|разпят|възкрес)"
    r"|"
    r"физическ(?:и|а)\s+[^\n]{0,40}?[Гg]олгот",
    re.IGNORECASE,
)

SECOND_GOLGOTA = re.compile(
    r"(?:"
    r"втор(?:ата|и|a)?|2-?\s*ра|II\.?\s*|zweite\s+golgoth"
    r")"
    r"[^\n]{0,80}?"
    r"[Гg]олгот[аи]"
    r"|"
    r"ВТОРАТА\s+ГОЛГОТА"
    r"|"
    r"второ(?:то)?\s+разпятие"
    r"|"
    r"1899[^\n]{0,200}?(?:голгот|кали\s+юга|духовн)"
    r"|"
    r"(?:кали\s+юга|последн(?:ата|и)\s+третина\s+на\s+19)[^\n]{0,200}?голгот"
    r"|"
    r"голгот[^\n]{0,120}?(?:1899|кали\s+юга|свръхсетив|духовен\s+план|макрокосм)"
    r"|"
    r"макрокосмическ(?:а|и)[^\n]{0,60}?[Гg]олгот"
    r"|"
    r"обърнат(?:а|и)\s+петдесятница",
    re.IGNORECASE,
)

THIRD_GOLGOTA = re.compile(
    r"(?:"
    r"трет(?:ата|и|a)?|3-?\s*та|III\.?\s*"
    r")"
    r"[^\n]{0,80}?"
    r"[Гg]олгот[аи]"
    r"|"
    r"Трета\s+Христова\s+Голгота"
    r"|"
    r"1936[^\n]{0,150}?[Гg]олгот"
    r"|"
    r"[Гg]олгот[^\n]{0,150}?1936"
    r"|"
    r"Мистерия(?:та)?\s+от\s+1936"
    r"|"
    r"нова\s+Голгота|друга\s+Голгота"
    r"|"
    r"етерна\s+Голгота"
    r"|"
    r"жертв(?:а|ата)\s+на\s+Беинса\s+Дуно"
    r"|"
    r"Беинса\s+Дуно[^\n]{0,120}?[Гg]olgoth"
    r"|"
    r"микрокосмическ(?:а|и)[^\n]{0,60}?[Гg]olgot",
    re.IGNORECASE,
)

THREE_GOLGOTAS = re.compile(
    r"тр(?:ите|и)\s+(?:голгот|Голгот)|"
    r"(?:първ|втор|трет)[^\n]{0,40}?голгот[^\n]{0,40}?(?:първ|втор|трет)",
    re.IGNORECASE,
)

POST_TITLE_HINTS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"ТАЙНИТЕ\s+НА\s+ГОЛГОТА|1\.\s*ТАЙНИТЕ", re.I), "first"),
    (re.compile(r"ВТОРАТА\s+ГОЛГОТА", re.I), "second"),
    (re.compile(r"КАСПАР\s+ХАУЗЕР\s+И\s+МИСТЕРИЯТА\s+НА\s+ГОЛГОТА", re.I), "first"),
]


def _title_hints(title: str) -> list[str]:
    hints: list[str] = []
    for pattern, gtype in POST_TITLE_HINTS:
        if pattern.search(title) and gtype not in hints:
            hints.append(gtype)
    return hints


def _classify_text(text: str, title_hints: list[str] | None = None) -> list[str]:
    types: list[str] = []
    if FIRST_GOLGOTA.search(text):
        types.append("first")
    if SECOND_GOLGOTA.search(text):
        types.append("second")
    if THIRD_GOLGOTA.search(text):
        types.append("third")
    if THREE_GOLGOTAS.search(text):
        for t in ("first", "second", "third"):
            if t not in types:
                types.append(t)
    if title_hints:
        for t in title_hints:
            if t not in types:
                types.append(t)
    if not types and GOLGOTA_WORD.search(text):
        types.append("general")
    if "general" in types and len(types) > 1:
        types = [t for t in types if t != "general"]
    return types


def _paragraphs_from_html(html_content: str) -> list[str]:
    soup = BeautifulSoup(html_content, "html.parser")
    paragraphs: list[str] = []
    for el in soup.find_all(["p", "li", "h2", "h3", "blockquote"]):
        text = el.get_text(" ", strip=True)
        if text and len(text) > 20:
            paragraphs.append(text)
    return paragraphs


def extract_golgota_passages(posts: list[Post]) -> dict[str, Any]:
    passages: list[dict[str, Any]] = []
    counts = {"first": 0, "second": 0, "third": 0, "general": 0}
    posts_with_hits: set[int] = set()

    for post in posts:
        if not post.content:
            continue

        title_hints = _title_hints(post.title)
        paragraphs = _paragraphs_from_html(post.content)
        for idx, text in enumerate(paragraphs):
            if not GOLGOTA_WORD.search(text):
                continue

            types = _classify_text(text, title_hints)

            for t in types:
                counts[t] = counts.get(t, 0) + 1

            posts_with_hits.add(post.id)
            passages.append({
                "post_id": post.id,
                "title": post.title,
                "local_path": post.local_path,
                "categories": post.categories,
                "date": post.date[:10] if post.date else None,
                "paragraph_index": idx,
                "golgota_types": types,
                "text": text,
            })

    passages.sort(key=lambda p: (p["post_id"], p["paragraph_index"]))

    return {
        "definitions": GOLGOTA_DEFINITIONS,
        "summary": {
            "total_passages": len(passages),
            "posts_with_golgota": len(posts_with_hits),
            "by_type": counts,
        },
        "passages": passages,
    }
