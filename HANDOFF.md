# Handoff — scrape-lectures (mangurov.wordpress.com)

## Цел

Локално огледало на всички публикации от [mangurov.wordpress.com](https://mangurov.wordpress.com/) — 95 поста — с HTML форматиране, офлайн изображения, индекс, анализ на структурата и тематично извличане (Голгота 1/2/3, търсачка).

## Как се пуска

```bash
cd /home/nayden-ubuntu/projects/py/scrape-lectures
source .venv/bin/activate
pip install -r requirements.txt

python scrape.py --output output/              # пълен scrape
python scrape.py --output output/ --skip-images
python scrape.py --analyze-only --output output/  # само анализ + golgota + search
```

**Преглед:** отвори `output/index.html` в браузър или:

```bash
cd output && python -m http.server 8080
```

## Output

```
output/
├── index.html
├── structure.html      # шаблони, серии, теми
├── golgota.html        # извлечения за 1-ва/2-ра/3-та Голгота
├── search.html         # локална търсачка
├── manifest.json
├── structure.json
├── golgota.json
├── search_index.json
├── posts/{id}.html     # 95 поста (само числов ID — без URL-encoded slug!)
├── assets/images/
└── static/site.css
```

## Архитектура

| Модул | Роля |
|---|---|
| `mangurov/api.py` | WordPress.com REST API |
| `mangurov/assets.py` | Изображения + URL rewrite |
| `mangurov/html_builder.py` | Standalone HTML страници |
| `mangurov/index_builder.py` | index + manifest |
| `mangurov/structure.py` | Metadata, серии, теми |
| `mangurov/report_builder.py` | structure.html |
| `mangurov/golgota.py` | Извличане на пасажи за трите Голготи |
| `mangurov/golgota_report.py` | golgota.html |
| `mangurov/search.py` | search_index.json |
| `mangurov/search_builder.py` | search.html |
| `scrape.py` | CLI |

## Важни fix-ове (история)

### URL-encoded filenames (решено)
WordPress slug-овете идат като `%d0%b1...`. Браузърът декодира `href`, но файлът на диска имаше буквални `%` → счупени линкове. **Решение:** `posts/{id}.html`.

## Известни ограничения

- Delivery date се извлича от ~57 поста със стандартен intro
- PDF attachments не се свалят
- Няма incremental sync
- Търсачката е client-side substring match (не full-text search engine)

## Следващи стъпки (по желание)

- Подобряване на regex за delivery date при по-стари лекции
- PDF download
- Incremental update по `modified` date
