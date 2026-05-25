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


# ── GCP Category Mapping ───────────────────────────────────────────────────
# Maps broad category names to a list of explicit GCP folder names.
GCP_GROUPS = {
    "AI & Machine Learning": [
        "advanced_agent_modeling",
        "agent_assist",
        "Agents",
        "AI _ Machine Learning",
        "ai_hub",
        "ai_platform",
        "ai_platform_unified",
        "automl",
        "automl_natural_language",
        "automl_tables",
        "automl_translation",
        "automl_video_intelligence",
        "automl_vision",
        "contact_center_ai",
        "dialogflow",
        "dialogflow_cx",
        "dialogflow_insights",
        "document_ai",
        "genomics",
        "healthcare_nlp_api",
        "recommendations_ai",
        "retail_api",
        "speech-to-text",
        "tensorflow_enterprise",
        "text-to-speech",
        "Vertex AI",
        "vertexai",
        "video_intelligence_api",
        "visual_inspection",
        "cloud_inference_api",
        "cloud_natural_language_api",
        "cloud_translation_api",
        "cloud_vision_api"
    ],

    "Compute, Containers & Serverless": [
        "AI Hypercomputer",
        "Anthos",
        "anthos_config_management",
        "anthos_service_mesh",
        "app_engine",
        "bare_metal_solutions",
        "batch",
        "Cloud Run",
        "cloud_functions",
        "cloud_gpu",
        "cloud_run",
        "cloud_run_for_anthos",
        "cloud_tpu",
        "compute_engine",
        "Compute",
        "Compute Engine",
        "container_optimized_os",
        "Containers",
        "Distributed Cloud",
        "game_servers",
        "GKE",
        "gke_on-prem",
        "google_kubernetes_engine",
        "kuberun",
        "local_ssd",
        "persistent_disk",
        "Hyperdisk",
        "quantum_engine",
        "Serverless Computing",
        "vmware_engine"
    ],

    "Data, Analytics & Databases": [
        "AlloyDB",
        "analytics_hub",
        "BigQuery",
        "bigtable",
        "Business Intelligence",
        "Cloud Spanner",
        "Cloud SQL",
        "Cloud Storage",
        "cloud_composer",
        "cloud_data_fusion",
        "cloud_healthcare_api",
        "cloud_healthcare_marketplace",
        "cloud_media_edge",
        "Cloud Spanner",
        "cloud_spanner",
        "cloud_sql",
        "cloud_storage",
        "data_catalog",
        "Data Analytics",
        "data_labeling",
        "data_layers",
        "data_qna",
        "data_studio",
        "database_migration_service",
        "Databases",
        "dataflow",
        "datalab",
        "dataplex",
        "datapol",
        "dataprep",
        "dataproc",
        "dataproc_metastore",
        "datashare",
        "datastore",
        "datastream",
        "filestore",
        "firestore",
        "Integration Services",
        "Looker",
        "Maps & Geospatial",
        "media_translation_api",
        "memorystore",
        "pubsub",
        "real-world_insights",
        "Storage",
        "stream_suite",
        "transfer",
        "transfer_appliance"
    ],

    "Networking & Security": [
        "access_context_manager",
        "api",
        "api_analytics",
        "api_monetization",
        "Apigee",
        "apigee_api_platform",
        "apigee_sense",
        "assured_workloads",
        "binary_authorization",
        "beyondcorp",
        "certificate_authority_service",
        "certificate_manager",
        "cloud_api_gateway",
        "cloud_apis",
        "cloud_armor",
        "cloud_cdn",
        "cloud_dns",
        "cloud_domains",
        "cloud_ekm",
        "cloud_endpoints",
        "cloud_external_ip_addresses",
        "cloud_firewall_rules",
        "cloud_hsm",
        "cloud_ids",
        "cloud_interconnect",
        "cloud_load_balancing",
        "cloud_nat",
        "cloud_network",
        "cloud_router",
        "cloud_routes",
        "cloud_security_scanner",
        "cloud_vpn",
        "connectivity_test",
        "identity_and_access_management",
        "identity_platform",
        "identity-aware_proxy",
        "key_access_justifications",
        "key_management_service",
        "managed_service_for_microsoft_active_directory",
        "network_connectivity_center",
        "network_intelligence_center",
        "network_security",
        "network_tiers",
        "network_topology",
        "Networking",
        "partner_interconnect",
        "permissions",
        "phishing_protection",
        "policy_analyzer",
        "premium_network_tier",
        "private_connectivity",
        "private_service_connect",
        "risk_manager",
        "secret_manager",
        "Security Command Center",
        "Security Identity",
        "Security Operations",
        "security",
        "security_command_center",
        "security_health_advisor",
        "security_key_enforcement",
        "service_discovery",
        "standard_network_tier",
        "Threat Intelligence",
        "traffic_director",
        "virtual_private_cloud",
        "web_risk",
        "web_security_scanner",
        "workload_identity_pool"
    ],

    "Management, DevOps & Developer Tools": [
        "administration",
        "advanced_solutions_lab",
        "artifact_registry",
        "asset_inventory",
        "billing",
        "catalog",
        "cloud_asset_inventory",
        "cloud_audit_logs",
        "cloud_build",
        "cloud_code",
        "cloud_deploy",
        "cloud_deployment_manager",
        "cloud_jobs_api",
        "cloud_logging",
        "cloud_monitoring",
        "cloud_ops",
        "cloud_optimization_ai",
        "cloud_optimization_ai_-_fleet_routing_api",
        "cloud_scheduler",
        "cloud_shell",
        "cloud_tasks",
        "cloud_test_lab",
        "Collaboration",
        "configuration_management",
        "connectors",
        "debugger",
        "Developer Tools",
        "developer_portal",
        "DevOps",
        "early_access_center",
        "error_reporting",
        "eventarc",
        "fleet_engine",
        "free_trial",
        "gce_systems_management",
        "google_cloud_marketplace",
        "google_maps_platform",
        "home",
        "Hybrid & Multicloud",
        "iot_core",
        "iot_edge",
        "launcher",
        "Management Tools",
        "Mandiant",
        "Marketplace",
        "Media Services",
        "migrate_for_anthos",
        "migrate_for_compute_engine",
        "Migration",
        "Mixed Reality",
        "my_cloud",
        "Observability",
        "onboarding",
        "Operations",
        "os_configuration_management",
        "os_inventory_management",
        "os_patch_management",
        "partner_portal",
        "performance_dashboard",
        "producer_portal",
        "profiler",
        "project",
        "quotas",
        "release_notes",
        "runtime_config",
        "stackdriver",
        "support",
        "tools_for_powershell",
        "trace",
        "user_preferences",
        "Web & Mobile",
        "Web3",
        "workflows",
        "financial_services_marketplace",
        "google_cloud_marketplace"
    ]
}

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
    r"^(Icons|Resource[-_]Icons.*|Category[_\s]+Icons|PNG|SVG|SVGW?|Light|Dark)$",
    re.IGNORECASE,
)


def extract_category(file: Path, platform_root: Path) -> str:
    """
    Walk the path parts between the platform root and the file,
    skipping known wrapper/bundle folder names, and return the first
    meaningful directory as the category. Includes GCP grouping logic.
    """
    parts = file.relative_to(platform_root).parts  # dirs + filename after <platform>/
    platform_name = platform_root.name.lower()
    
    fallback_category = None

    for part in parts[:-1]:  # exclude the filename itself
        if _SKIP_FOLDERS.match(part):
            continue
        
        # Format the raw folder name for standard AWS/Azure use
        raw = re.sub(r"^Res_", "", part)
        raw = re.sub(r"[-_]", " ", raw).strip()
        raw = raw.title() if raw == raw.lower() else raw
        
        if fallback_category is None:
            fallback_category = raw
        
        # If the platform is GCP, apply the bucketing logic
        if platform_name == "gcp":
            # Normalize folder name to ignore underscores vs spaces
            normalized_folder = part.lower().replace("_", " ").replace("-", " ")
            
            for broad_category, explicit_names in GCP_GROUPS.items():
                for name in explicit_names:
                    normalized_name = name.lower().replace("_", " ").replace("-", " ")
                    if normalized_name in normalized_folder:
                        return broad_category
            
            # If no match was found, continue checking deeper folders
            continue

        # For AWS and Azure, return the first valid directory name
        return raw

    # If we made it through all folders and found nothing for GCP:
    if platform_name == "gcp":
        return "Other Services"

    return fallback_category if fallback_category else "General"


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