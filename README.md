# scrape-lectures

Scrape and mirror all posts from [mangurov.wordpress.com](https://mangurov.wordpress.com/) for local offline browsing, with structure analysis of lecture patterns.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Full scrape (HTML, images, index, structure analysis):

```bash
python scrape.py --output output/
```

HTML only, skip image downloads:

```bash
python scrape.py --output output/ --skip-images
```

Re-run structure analysis on existing output:

```bash
python scrape.py --analyze-only --output output/
```

## Output

```
output/
├── index.html          # browsable index by category
├── structure.html      # pattern/structure report
├── manifest.json       # post metadata + extracted structure fields
├── structure.json      # corpus-level analysis
├── posts/              # one HTML file per post
└── assets/images/      # downloaded images
```

Open `output/index.html` in a browser to browse locally.

Special pages:

- `output/golgota.html` — passages about the 1st, 2nd, and 3rd Golgota
- `output/search.html` — full-text search across all lectures

See [HANDOFF.md](HANDOFF.md) for project handoff notes.
