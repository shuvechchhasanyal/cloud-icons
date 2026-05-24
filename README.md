# ☁ Cloud Icon Library

A static icon browser for **AWS**, **Azure**, and **GCP** resource icons —
built with Python + Jinja2, deployed to GitHub Pages.

Click any icon to copy it as an image (or as an `<img>` tag, file path,
Markdown, or absolute URL) straight to your clipboard.

---

## Live site

```
https://YOUR_USERNAME.github.io/cloud-icons/
```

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
git clone https://github.com/YOUR_USERNAME/cloud-icons.git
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

1. **Scans** `public/icons/[aws|azure|gcp]/` recursively for `.svg`, `.png`, `.webp` files
2. **Deduplicates** — when the same icon exists as both PNG and SVG, keeps the SVG
3. **Renders** `src/templates/index.html.j2` via Jinja2, baking all icon data into the HTML
4. **Writes** everything to `dist/` — pure static files, no server needed

---

## Adding new icons

1. Drop icon files into the appropriate folder under `public/icons/`
2. Run `python build.py`
3. Commit and push — the GitHub Actions workflow redeploys automatically

Supported formats: `.svg` `.png` `.webp` `.jpg`

---

## Copy modes

| Mode | What gets copied |
|---|---|
| **IMAGE** | The icon as a PNG image — paste directly into Figma, Notion, Slack, docs |
| **`<img>`** | `<img src="icons/aws/..." alt="EC2" width="48" height="48" />` |
| **PATH** | `icons/aws/Resource-Icons_04302026/Res_Compute/...svg` |
| **MD** | `![EC2](icons/aws/...)` |
| **URL** | `https://YOUR_USERNAME.github.io/cloud-icons/icons/aws/...` |

> **IMAGE copy** works in Chrome, Edge, and Safari 16.4+.
> Firefox 127+ also supports it. Older browsers fall back to copying the file path.

---

## Deployment

Deployment is fully automatic via GitHub Actions (`.github/workflows/deploy.yml`).

Every push to `main`:
1. Installs Python and Jinja2
2. Runs `python build.py`
3. Deploys `dist/` to GitHub Pages

To set it up the first time:
- Go to your repo → **Settings** → **Pages**
- Set source to **GitHub Actions**
- Push any commit — the workflow fires and your site goes live

---

## Tech stack

| Layer | Tool |
|---|---|
| Build script | Python 3 (`pathlib`, `json`, `shutil`, `re`) |
| Templating | Jinja2 |
| Frontend | Vanilla HTML + CSS + JS (zero dependencies) |
| Fonts | Inter + JetBrains Mono (Google Fonts) |
| Deployment | GitHub Actions + GitHub Pages |