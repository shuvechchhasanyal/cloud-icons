# ☁ Cloud Icon Library

A static icon browser for **AWS**, **Azure**, and **GCP** resource icons —
built with Python + Jinja2, deployed to GitHub Pages.

Click any icon to instantly copy it as a PNG image to your clipboard.

## Live site

**[https://shuvechchhasanyal.github.io/cloud-icons/](https://shuvechchhasanyal.github.io/cloud-icons/)**

---

## Project structure

```
cloud-icons/
├── build.py                        # Python build script — run this to generate the site
├── requirements.txt                # Python dependency: Jinja2
├── .github/
│   └── workflows/
│       └── deploy.yml              # Auto-builds and deploys on every push to main
├── public/
│   └── icons/
│       ├── aws/                    # AWS icons
│       │   └── Resource-Icons_04302026/
│       │       ├── Res_Analytics/
│       │       ├── Res_Compute/
│       │       └── ...
│       ├── azure/                  # Azure icons
│       │   └── Icons/
│       │       ├── ai + machine learning/
│       │       ├── databases/
│       │       └── ...
│       └── gcp/                    # GCP icons
│           └── Category Icons/
│               ├── Agents/
│               ├── Compute/
│               └── ...
├── src/
│   └── templates/
│       └── index.html.j2           # Jinja2 template — edit this to change the UI
└── dist/                           # ← Generated output (git-ignored, deployed by CI)
```

---

## Local development

**Requirements:** Python 3.8+

```bash
# 1. Clone the repo
git clone https://github.com/shuvechchhasanyal/cloud-icons.git
cd cloud-icons

# 2. Create and activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Build the site
python build.py

# 5. Preview locally
python -m http.server 8080 --directory dist
# Open http://localhost:8080
```

---

## How the build works

`build.py` does four things:

1. **Scans** `public/icons/[aws|azure|gcp]/` recursively for `.svg`, `.png`, `.webp`, `.jpg` files
2. **Deduplicates** — when the same icon exists as both PNG and SVG, the SVG is kept
3. **Renders** `src/templates/index.html.j2` via Jinja2, baking all icon data directly into the HTML
4. **Writes** everything to `dist/` — pure static files, no server needed

---

## Using the site

### Copying an icon
Click any icon card to copy it as a **PNG image** directly to your clipboard. You can then paste it into Figma, Notion, Slack, Google Docs, emails, or anywhere else that accepts images.

> Works in Chrome, Edge, and Safari 16.4+. Firefox 127+ also supports it.
> On older browsers, the file path is copied as a fallback.

### Filtering
- **Platform tabs** — filter by AWS, Azure, or GCP
- **Category dropdown** — drill into a specific service category (e.g. Analytics, Compute, Databases)
- **Search** — type to filter by icon name across all visible icons; hit `✕` to clear

### Icon backgrounds
Each icon is displayed on a neutral `#f0f2f5` background tile, so light-coloured and white icons remain visible regardless of the card background.

---

## Adding new icons

1. Drop icon files into the appropriate folder under `public/icons/`
2. Run `python build.py`
3. Commit and push — GitHub Actions rebuilds and redeploys automatically

Supported formats: `.svg` `.png` `.webp` `.jpg`

---

## Deployment

Deployment is fully automatic via GitHub Actions (`.github/workflows/deploy.yml`).

Every push to `main`:
1. Installs Python and Jinja2
2. Runs `python build.py`
3. Deploys `dist/` to GitHub Pages

---

## Tech stack

| Layer | Tool |
|---|---|
| Build script | Python 3 (`pathlib`, `json`, `shutil`, `re`) |
| Templating | Jinja2 |
| Frontend | Vanilla HTML + CSS + JS (zero dependencies) |
| Fonts | Inter + JetBrains Mono (Google Fonts) |
| Deployment | GitHub Actions + GitHub Pages |