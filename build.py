"""
build.py — Cloud Icon Library static site generator
Usage:  python build.py
Output: dist/   (deploy this folder to GitHub Pages)
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from collections import defaultdict
from pathlib import Path

# ── Try importing Jinja2, guide user if missing ────────────────────────────
try:
    from jinja2 import Environment, FileSystemLoader, select_autoescape
except ImportError:
    sys.exit(
        "Jinja2 not found.\n"
        "Install it with:  pip install jinja2\n"
        "Then re-run:      python build.py"
    )

# ── Paths ──────────────────────────────────────────────────────────────────
ROOT       = Path(__file__).parent
ICONS_DIR  = ROOT / "public" / "icons"
TEMPLATES  = ROOT / "src" / "templates"
STATIC_SRC = ROOT / "src" / "static"
DIST       = ROOT / "dist"

PLATFORMS  = ["aws", "azure", "gcp"]
EXTENSIONS = {".svg", ".png", ".webp", ".jpg", ".jpeg"}

# SVG is preferred over raster when the same stem exists for both
PREFER_SVG = True


# ── Label cleaning ─────────────────────────────────────────────────────────
# Trailing/leading size suffixes like _48, -512, -color
_SIZE  = re.compile(r"[-_](color|\d+)$", re.IGNORECASE)

# Boilerplate tokens to strip from filenames
_NOISE = re.compile(
    r"\b(Res|icon|service|light|dark|bg|logo)\b",
    flags=re.IGNORECASE,
)


def clean_label(stem: str) -> str:
    """
    Normalise a raw filename stem into a human-readable icon label.

    AWS:   Res_Amazon-EC2_Instance_48        → Amazon EC2 Instance
    Azure: 00028-icon-service-Batch-AI       → Batch AI
    GCP:   Agents-512-color                  → Agents
    """
    s = stem
    # Strip leading numeric prefix  e.g. "00028-"
    s = re.sub(r"^\d+-", "", s)
    # Strip trailing size/color suffixes repeatedly  e.g. _48, -512, -color
    while True:
        new = _SIZE.sub("", s)
        if new == s:
            break
        s = new
    s = re.sub(r"[-_]", " ", s)       # dashes/underscores → spaces
    s = _NOISE.sub(" ", s)            # remove boilerplate words
    s = re.sub(r"\s+", " ", s).strip()
    # Title-case only if the result is all-lower or all-upper
    if s == s.upper() or s == s.lower():
        s = s.title()
    return s


# ── Category extraction ────────────────────────────────────────────────────

# Folder names that are just packaging/bundle wrappers, not real categories
_SKIP_FOLDERS = re.compile(
    r"^(Icons|Resource.Icons[_\s]\S+|Category\s+Icons|PNG|SVG|SVGW?|Light|Dark)$",
    re.IGNORECASE,
)


def extract_category(file: Path, platform_root: Path) -> str:
    """
    Walk the path parts between the platform root and the file,
    skipping known wrapper/bundle folder names, and return the first
    meaningful directory as the category.

    AWS:   aws/Resource-Icons_04302026/Res_Analytics/foo.svg  → Analytics
    Azure: azure/Icons/ai + machine learning/foo.svg          → AI + Machine Learning
    GCP:   gcp/Category Icons/Agents/PNG/foo.png              → Agents
    """
    parts = file.relative_to(platform_root).parts  # dirs + filename after <platform>/

    for part in parts[:-1]:  # exclude the filename itself
        if _SKIP_FOLDERS.match(part):
            continue
        # Strip leading "Res_" prefix (AWS category names)
        raw = re.sub(r"^Res_", "", part)
        raw = re.sub(r"[-_]", " ", raw).strip()
        # Title-case if all-lower
        return raw.title() if raw == raw.lower() else raw

    return "General"


# ── Icon discovery ─────────────────────────────────────────────────────────
def scan_icons() -> dict[str, list[dict]]:
    """
    Recursively scan each platform folder.
    Returns a dict keyed by platform; each value is a list of icon dicts
    sorted by category then label, with SVG preferred over PNG when both exist.
    """
    manifest: dict[str, list[dict]] = {}
    total = 0

    for platform in PLATFORMS:
        platform_root = ICONS_DIR / platform
        if not platform_root.exists():
            print(f"  ⚠  {platform}/  not found — skipping")
            manifest[platform] = []
            continue

        # Collect all image files recursively
        all_files = [
            f for f in platform_root.rglob("*")
            if f.is_file() and f.suffix.lower() in EXTENSIONS
        ]

        # Deduplicate: group by (category, stem) and keep preferred extension
        # Key: (category, lowercased stem stripped of size suffix)
        groups: dict[tuple[str, str], Path] = {}
        for f in all_files:
            category = extract_category(f, platform_root)
            dedup_key = (category, _SIZE.sub("", f.stem).lower())
            existing = groups.get(dedup_key)
            if existing is None:
                groups[dedup_key] = f
            elif PREFER_SVG:
                # Prefer .svg over anything else
                if f.suffix.lower() == ".svg" and existing.suffix.lower() != ".svg":
                    groups[dedup_key] = f

        # Build icon dicts
        icons = []
        for (category, _), f in groups.items():
            rel_path = f.relative_to(ICONS_DIR / platform)
            icons.append({
                "file":     f.name,
                "path":     f"icons/{platform}/{rel_path.as_posix()}",
                "label":    clean_label(f.stem),
                "category": category,
                "ext":      f.suffix.lstrip(".").lower(),
                "platform": platform,
            })

        icons.sort(key=lambda x: (x["category"].lower(), x["label"].lower()))
        manifest[platform] = icons
        total += len(icons)
        print(f"  ✓  {platform:6s}  {len(icons):4d} icons")

    print(f"\n  Total: {total} icons\n")
    return manifest


def group_by_category(icons: list[dict]) -> dict[str, list[dict]]:
    """Group a flat icon list into an OrderedDict by category."""
    grouped: dict[str, list[dict]] = defaultdict(list)
    for icon in icons:
        grouped[icon["category"]].append(icon)
    return dict(sorted(grouped.items()))


# ── Build ──────────────────────────────────────────────────────────────────
def build() -> None:
    print("╔══════════════════════════════════════╗")
    print("║   Cloud Icon Library — Site Builder  ║")
    print("╚══════════════════════════════════════╝\n")

    # 1. Scan icons
    print("📂  Scanning icons…")
    manifest = scan_icons()
    total    = sum(len(v) for v in manifest.values())

    # Build grouped manifest for the template (platform → category → icons)
    grouped = {p: group_by_category(manifest[p]) for p in PLATFORMS}

    # 2. Prepare dist/
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    print("🗂   Created dist/\n")

    # 3. Copy icons into dist/ (preserve full subfolder structure)
    icons_dist = DIST / "icons"
    if ICONS_DIR.exists():
        shutil.copytree(ICONS_DIR, icons_dist)
        print(f"🖼   Copied icons → dist/icons/")
    else:
        icons_dist.mkdir(parents=True)
        print("⚠   public/icons/ not found — dist/icons/ will be empty")

    # 4. Copy static assets (CSS / JS if any)
    if STATIC_SRC.exists():
        for f in STATIC_SRC.iterdir():
            shutil.copy2(f, DIST / f.name)
        print(f"📦  Copied static assets → dist/")

    # 5. Write flat manifest JSON (useful for tooling / other consumers)
    manifest_path = DIST / "icons-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    print(f"📋  Wrote icons-manifest.json")

    # 6. Render HTML via Jinja2
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES)),
        autoescape=select_autoescape(["html"]),
    )
    template = env.get_template("index.html.j2")

    html = template.render(
        manifest=manifest,   # flat list per platform (for JS)
        grouped=grouped,     # category-grouped (for HTML rendering)
        total=total,
        platforms=PLATFORMS,
    )

    (DIST / "index.html").write_text(html, encoding="utf-8")
    print(f"✅  Rendered index.html")

    print(f"\n🚀  Build complete → dist/  ({total} icons)\n")
    print("    Deploy:  push dist/ contents to your gh-pages branch")
    print("    Preview: python -m http.server 8080 --directory dist\n")


if __name__ == "__main__":
    build()