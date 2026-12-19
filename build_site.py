#!/usr/bin/env python3
"""
Static Site Builder for AU Product-Gap Radar v3 ($0-overhead GitHub Pages)

Reads products.json and generates a multi-page editorial publication inside dist/:
  - index.html                                    (Homepage + Featured Guides + interactive grid)
  - about.html, disclosure.html, privacy.html, contact.html
  - products/<slug>.html                          (Standalone review page per product)
  - guides/sunrise-alarms-australia.html          (Hatch Restore 3 vs Lumie Glow 150)
  - guides/e-paper-tablets-australia.html         (Daylight DC-1 vs Fujitsu QUADERNO A4)
  - guides/importing-overseas-tech-australia.html (Voltage, RCM, VoLTE, AUD $1,000 GST rule)
  - robots.txt & sitemap.xml                      (14 indexed URLs by default)
"""

from __future__ import annotations

import html
import json
import os
import re
from datetime import date
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent
PRODUCTS_FILE = ROOT_DIR / "products.json"
DIST_DIR = ROOT_DIR / "dist"

SITE_TITLE = os.environ.get("SITE_TITLE", "AU Product-Gap Radar").strip() or "AU Product-Gap Radar"
SITE_URL = (
    os.environ.get("SITE_URL", "https://YOUR-USERNAME.github.io/au-product-gap-radar").strip().rstrip("/")
    or "https://YOUR-USERNAME.github.io/au-product-gap-radar"
)
CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL", "robomonkey27@rocketmail.com").strip() or "robomonkey27@rocketmail.com"
AFFILIATE_TAG = os.environ.get("AFFILIATE_TAG", "YOUR_AU_TAG-22").strip() or "YOUR_AU_TAG-22"
IMPACT_REF = os.environ.get("IMPACT_REF", "YOUR_IMPACT_REF").strip() or "YOUR_IMPACT_REF"
EBAY_CAMPID = os.environ.get("EBAY_CAMPID", "YOUR_EBAY_CAMPID").strip() or "YOUR_EBAY_CAMPID"

NAV_ITEMS = [
    ("index.html", "Radar"),
    ("guides/importing-overseas-tech-australia.html", "Guides"),
    ("about.html", "About"),
    ("disclosure.html", "Disclosure"),
    ("privacy.html", "Privacy"),
    ("contact.html", "Contact"),
]

SHARED_CSS = """
:root {
  --bg: #f4f6f5;
  --surface: #ffffff;
  --ink: #12211d;
  --muted: #4b5e58;
  --border: #d8e1dd;
  --accent: #0f5c4d;
  --accent-hover: #0a4237;
  --accent-soft: #e3f0ec;
  --warn-bg: #fdf5e6;
  --warn-border: #ead29f;
  --warn-ink: #6a4c12;
  --good-bg: #edf7f3;
  --good-border: #b7dfd0;
  --good-ink: #0f4c3c;
  --con-bg: #fbf1f0;
  --con-border: #ebc8c3;
  --con-ink: #722b23;
  --shadow: 0 2px 10px rgba(18, 33, 29, 0.05);
  --radius: 12px;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
  background: var(--bg);
  color: var(--ink);
  line-height: 1.58;
  -webkit-font-smoothing: antialiased;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}
.site-nav {
  background: #0d1815;
  border-bottom: 1px solid rgba(255, 255, 255, 0.09);
  padding: 0.7rem 1.25rem;
}
.nav-inner {
  max-width: 1160px;
  margin: 0 auto;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 0.75rem;
}
.brand {
  color: #f4f7f6;
  text-decoration: none;
  font-weight: 700;
  font-size: 0.96rem;
  letter-spacing: -0.01em;
}
.brand span { color: #8fd3c2; }
.nav-links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem 1rem;
  align-items: center;
}
.nav-links a {
  color: #c9d6d2;
  text-decoration: none;
  font-size: 0.88rem;
  font-weight: 500;
  padding: 0.25rem 0;
  border-bottom: 2px solid transparent;
}
.nav-links a:hover { color: #ffffff; }
.nav-links a.active {
  color: #ffffff;
  border-bottom-color: #8fd3c2;
}
header {
  background: var(--ink);
  color: #f4f7f6;
  padding: 2.35rem 1.25rem 2rem;
  border-bottom: 4px solid var(--accent);
}
.wrap { max-width: 1160px; margin: 0 auto; width: 100%; }
.wrap-narrow { max-width: 860px; margin: 0 auto; width: 100%; }
.breadcrumb {
  font-size: 0.82rem;
  color: #9bb5ad;
  margin-bottom: 0.75rem;
}
.breadcrumb a { color: #cfe2dc; text-decoration: none; }
.breadcrumb a:hover { text-decoration: underline; }
.eyebrow {
  display: inline-block;
  font-size: 0.74rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #8fd3c2;
  margin-bottom: 0.5rem;
}
h1 {
  margin: 0 0 0.55rem;
  font-size: clamp(1.7rem, 3.2vw, 2.4rem);
  line-height: 1.15;
  letter-spacing: -0.02em;
}
.subtitle {
  margin: 0;
  color: #c9d6d2;
  max-width: 70ch;
  font-size: 1rem;
}
.stats-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 1.5rem;
  margin-top: 1.35rem;
  padding-top: 1rem;
  border-top: 1px solid rgba(255, 255, 255, 0.14);
  font-size: 0.9rem;
  color: #d8e4e0;
}
.stats-bar strong { color: #ffffff; font-size: 1.05rem; }
main { flex: 1 0 auto; padding: 1.85rem 1.25rem 3.5rem; }
.section-heading {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 1rem;
  margin: 2.2rem 0 1rem;
}
.section-heading h2 { margin: 0; font-size: 1.35rem; }
.section-heading p { margin: 0; font-size: 0.9rem; color: var(--muted); }
.guides-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
}
.guide-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1.15rem 1.2rem;
  box-shadow: var(--shadow);
  text-decoration: none;
  color: inherit;
  display: flex;
  flex-direction: column;
  gap: 0.45rem;
  transition: transform 0.14s ease, box-shadow 0.14s ease;
}
.guide-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(18, 33, 29, 0.08);
  border-color: var(--accent);
}
.guide-card h3 { margin: 0; font-size: 1.05rem; line-height: 1.3; }
.guide-card p { margin: 0; font-size: 0.88rem; color: var(--muted); }
.guide-card .read-more {
  margin-top: auto;
  padding-top: 0.45rem;
  font-size: 0.84rem;
  font-weight: 700;
  color: var(--accent);
}
.controls {
  display: grid;
  grid-template-columns: minmax(220px, 1.8fr) repeat(3, minmax(150px, 1fr));
  gap: 0.75rem;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 0.9rem;
  box-shadow: var(--shadow);
  margin-bottom: 1.4rem;
}
.controls input, .controls select {
  width: 100%;
  padding: 0.65rem 0.75rem;
  border: 1px solid var(--border);
  border-radius: 8px;
  font-size: 0.92rem;
  color: var(--ink);
  background: #fbfcfc;
}
.controls input:focus, .controls select:focus {
  outline: 2px solid var(--accent);
  outline-offset: 1px;
}
.result-meta {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
  font-size: 0.9rem;
  color: var(--muted);
}
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(330px, 1fr));
  gap: 1.2rem;
}
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1.25rem;
  box-shadow: var(--shadow);
  display: flex;
  flex-direction: column;
  gap: 0.8rem;
  transition: transform 0.14s ease, box-shadow 0.14s ease;
}
.card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 22px rgba(18, 33, 29, 0.08);
}
.card-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 0.75rem;
}
.badge {
  display: inline-block;
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  background: var(--accent-soft);
  color: var(--accent);
  padding: 0.25rem 0.55rem;
  border-radius: 999px;
}
.score {
  flex-shrink: 0;
  background: var(--ink);
  color: #ffffff;
  font-weight: 700;
  font-size: 0.82rem;
  padding: 0.28rem 0.6rem;
  border-radius: 8px;
  white-space: nowrap;
}
.card h2 { margin: 0.2rem 0 0; font-size: 1.2rem; line-height: 1.25; }
.card h2 a { color: var(--ink); text-decoration: none; }
.card h2 a:hover { color: var(--accent); }
.origin-line { margin: 0; font-size: 0.85rem; color: var(--muted); }
.price-box {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.6rem;
  background: #f7f9f8;
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 0.65rem 0.75rem;
  font-size: 0.83rem;
}
.price-label {
  display: block;
  font-size: 0.72rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--muted);
  font-weight: 600;
}
.price-value { font-weight: 700; color: var(--ink); }
.detail-block p { margin: 0.25rem 0 0; font-size: 0.9rem; color: #263631; }
.detail-title {
  font-size: 0.74rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--muted);
}
.compliance {
  background: var(--warn-bg);
  border: 1px solid var(--warn-border);
  color: var(--warn-ink);
  border-radius: 8px;
  padding: 0.55rem 0.7rem;
  font-size: 0.8rem;
}
.card-actions {
  margin-top: auto;
  padding-top: 0.5rem;
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  text-decoration: none;
  font-size: 0.86rem;
  font-weight: 600;
  padding: 0.58rem 0.85rem;
  border-radius: 8px;
  border: 1px solid transparent;
  cursor: pointer;
}
.btn-primary {
  background: var(--accent);
  color: #ffffff;
  flex: 1 1 160px;
}
.btn-primary:hover { background: var(--accent-hover); }
.btn-secondary {
  background: #ffffff;
  color: var(--ink);
  border-color: var(--border);
}
.btn-secondary:hover { background: #f2f5f4; }
.doc-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 2rem;
  box-shadow: var(--shadow);
}
.doc-card h2 {
  margin: 1.55rem 0 0.5rem;
  font-size: 1.22rem;
  color: var(--ink);
}
.doc-card h2:first-child { margin-top: 0; }
.doc-card p, .doc-card li { color: #263631; font-size: 0.96rem; }
.doc-card ul { padding-left: 1.25rem; margin: 0.4rem 0 0.9rem; }
.doc-card li { margin-bottom: 0.35rem; }
.doc-card a { color: var(--accent); }
.callout {
  background: var(--accent-soft);
  border-left: 4px solid var(--accent);
  padding: 0.9rem 1.1rem;
  border-radius: 0 8px 8px 0;
  margin: 1rem 0;
  font-size: 0.94rem;
  color: var(--ink);
}
.pros-cons {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
  margin: 1.25rem 0;
}
.pc-box {
  border-radius: 10px;
  padding: 1rem 1.15rem;
  border: 1px solid var(--border);
}
.pc-box.pros { background: var(--good-bg); border-color: var(--good-border); color: var(--good-ink); }
.pc-box.cons { background: var(--con-bg); border-color: var(--con-border); color: var(--con-ink); }
.pc-box h3 { margin: 0 0 0.5rem; font-size: 0.92rem; text-transform: uppercase; letter-spacing: 0.05em; }
.pc-box ul { margin: 0; padding-left: 1.15rem; }
.pc-box li { font-size: 0.9rem; color: inherit; margin-bottom: 0.35rem; }
.table-wrap { overflow-x: auto; margin: 1.1rem 0; }
table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}
th, td {
  text-align: left;
  padding: 0.65rem 0.75rem;
  border-bottom: 1px solid var(--border);
  vertical-align: top;
}
th {
  background: #eff4f2;
  color: var(--ink);
  font-weight: 700;
  font-size: 0.8rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
.cta-panel {
  background: #f4f8f6;
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 1.15rem;
  margin: 1.35rem 0;
}
.cta-panel p { margin: 0 0 0.75rem; font-size: 0.86rem; color: var(--muted); }
.empty-state {
  grid-column: 1 / -1;
  text-align: center;
  padding: 3rem 1rem;
  background: var(--surface);
  border: 1px dashed var(--border);
  border-radius: var(--radius);
  color: var(--muted);
}
footer {
  border-top: 1px solid var(--border);
  background: #eef2f0;
  padding: 1.65rem 1.25rem 2.15rem;
  font-size: 0.84rem;
  color: var(--muted);
}
.footer-top {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 0.75rem;
  padding-bottom: 0.75rem;
  border-bottom: 1px solid var(--border);
}
.footer-links { display: flex; flex-wrap: wrap; gap: 0.5rem 1.15rem; }
.footer-links a { color: var(--ink); text-decoration: none; font-weight: 500; }
.footer-links a:hover { text-decoration: underline; color: var(--accent); }
footer p { margin: 0.35rem 0; max-width: 86ch; }
footer a { color: var(--accent); }
@media (max-width: 860px) {
  .controls { grid-template-columns: 1fr 1fr; }
  .pros-cons { grid-template-columns: 1fr; }
}
@media (max-width: 520px) {
  .controls { grid-template-columns: 1fr; }
  .price-box { grid-template-columns: 1fr; }
  .doc-card { padding: 1.35rem; }
}
""".strip()

GUIDES_META = [
    {
        "slug": "sunrise-alarms-australia.html",
        "eyebrow": "Comparison Guide",
        "title": "Sunrise Alarms in Australia: Hatch Restore 3 vs Lumie Glow 150",
        "short_desc": "US sleep-tech icon vs UK medical-device classic — landed prices, plug types, subscriptions, and which suits AU bedrooms.",
    },
    {
        "slug": "e-paper-tablets-australia.html",
        "eyebrow": "Comparison Guide",
        "title": "E-Paper Tablets in Australia: Daylight DC-1 vs Fujitsu QUADERNO A4",
        "short_desc": "Comparing 60fps amber Live Paper against full-A4 color E-Paper — Japan proxy reality vs US batch shipping.",
    },
    {
        "slug": "importing-overseas-tech-australia.html",
        "eyebrow": "Buyer Handbook",
        "title": "Importing Overseas Tech to Australia: Voltage, RCM, VoLTE & GST",
        "short_desc": "Practical checklist covering 100V/120V/230V mains safety, Type I plugs, post-3G VoLTE bands, and the AUD $1,000 threshold.",
    },
]


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "product"


def resolve_url(template: str) -> str:
    return (
        template.replace("{AFFILIATE_TAG}", AFFILIATE_TAG)
        .replace("{IMPACT_REF}", IMPACT_REF)
        .replace("{EBAY_CAMPID}", EBAY_CAMPID)
    )


def canonical_url(rel_path: str) -> str:
    if rel_path == "index.html":
        return f"{SITE_URL}/"
    return f"{SITE_URL}/{rel_path}"


def render_nav(active_section: str, prefix: str) -> str:
    links = []
    for href, label in NAV_ITEMS:
        is_active = (
            (label == "Radar" and active_section == "index")
            or (label == "Guides" and active_section == "guides")
            or (href == active_section)
        )
        cls = ' class="active"' if is_active else ""
        links.append(f'<a href="{prefix}{href}"{cls}>{html.escape(label)}</a>')
    return f"""
  <nav class="site-nav" aria-label="Primary navigation">
    <div class="nav-inner">
      <a class="brand" href="{prefix}index.html"><span>●</span> {html.escape(SITE_TITLE)}</a>
      <div class="nav-links">{"".join(links)}</div>
    </div>
  </nav>"""


def render_footer(updated_on: str, prefix: str) -> str:
    links = " ".join(f'<a href="{prefix}{href}">{html.escape(label)}</a>' for href, label in NAV_ITEMS)
    return f"""
  <footer>
    <div class="wrap">
      <div class="footer-top">
        <strong>{html.escape(SITE_TITLE)} · South Australia</strong>
        <div class="footer-links" aria-label="Footer navigation">{links}</div>
      </div>
      <p><strong>Affiliate Disclosure:</strong> As an Amazon Associate I earn from qualifying purchases. Some outbound links may participate in eBay Partner Network, Awin, Impact, ZenMarket, or direct brand affiliate programs at no additional cost to you. See our full <a href="{prefix}disclosure.html">Affiliate Disclosure</a>.</p>
      <p><strong>Import &amp; Compliance Note:</strong> Product availability, FX estimates, and electrical/carrier notes are informational only. Confirm AU plug type, voltage, RCM compliance, carrier bands, and applicable GST/customs thresholds before ordering. Last updated {updated_on}.</p>
    </div>
  </footer>"""


def render_shell(
    *,
    rel_path: str,
    prefix: str,
    active_section: str,
    title: str,
    description: str,
    og_type: str,
    header_html: str,
    main_html: str,
    updated_on: str,
    json_ld: dict[str, Any] | None = None,
    extra_scripts: str = "",
) -> str:
    og_url = canonical_url(rel_path)
    ld_tag = ""
    if json_ld:
        ld_str = json.dumps(json_ld, ensure_ascii=False).replace("</", "<\\/")
        ld_tag = f'\n  <script type="application/ld+json">{ld_str}</script>'
    return f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}" />
  <link rel="canonical" href="{html.escape(og_url)}" />
  <meta property="og:title" content="{html.escape(title)}" />
  <meta property="og:description" content="{html.escape(description)}" />
  <meta property="og:type" content="{html.escape(og_type)}" />
  <meta property="og:url" content="{html.escape(og_url)}" />
  <meta property="og:site_name" content="{html.escape(SITE_TITLE)}" />{ld_tag}
  <style>{SHARED_CSS}</style>
</head>
<body>
  {render_nav(active_section, prefix)}
  {header_html}
  <main>
    {main_html}
  </main>
  {render_footer(updated_on, prefix)}
  {extra_scripts}
</body>
</html>
"""


def product_slug(product: dict[str, Any]) -> str:
    return slugify(str(product.get("id") or product.get("name") or "product"))


def render_index(products: list[dict[str, Any]], updated_on: str) -> str:
    categories = sorted({str(p.get("category", "General")) for p in products})
    regions = sorted({str(p.get("origin_region", "Overseas")) for p in products})
    avg_score = round(sum(float(p.get("gap_score", 0)) for p in products) / len(products), 1) if products else 0.0

    enriched = []
    for p in products:
        copy = dict(p)
        copy["slug"] = product_slug(p)
        copy["resolved_affiliate_url"] = resolve_url(str(p.get("affiliate_url_template", "#")))
        copy["primary_cta_label"] = str(p.get("primary_cta_label", "Check Availability"))
        enriched.append(copy)

    data_json = json.dumps(enriched, ensure_ascii=False).replace("</", "<\\/")
    category_options = "\n".join(
        f'<option value="{html.escape(cat)}">{html.escape(cat)}</option>' for cat in categories
    )
    region_options = "\n".join(
        f'<option value="{html.escape(reg)}">{html.escape(reg)}</option>' for reg in regions
    )
    guide_cards_html = "\n".join(
        f"""
        <a class="guide-card" href="guides/{g['slug']}">
          <span class="badge">{html.escape(g['eyebrow'])}</span>
          <h3>{html.escape(g['title'])}</h3>
          <p>{html.escape(g['short_desc'])}</p>
          <span class="read-more">Read guide →</span>
        </a>"""
        for g in GUIDES_META
    )

    header_html = f"""
  <header>
    <div class="wrap">
      <span class="eyebrow">South Australia · Independent Import &amp; Product-Gap Research</span>
      <h1>{html.escape(SITE_TITLE)}</h1>
      <p class="subtitle">Tracking high-momentum consumer products in the US, Japan, UK, and Europe that remain underserved or grey-market only in Australia.</p>
      <div class="stats-bar">
        <div><strong>{len(products)}</strong> Deep-Dive Reviews</div>
        <div><strong>{len(GUIDES_META)}</strong> Buying Guides</div>
        <div><strong>{avg_score}</strong>/10 Avg. Gap Score</div>
        <div>Updated <strong>{updated_on}</strong></div>
      </div>
    </div>
  </header>"""

    main_html = f"""
    <div class="wrap">
      <div class="section-heading" style="margin-top:0;">
        <h2>Featured Buying Guides</h2>
        <p>Original comparisons &amp; Australian import checklists</p>
      </div>
      <section class="guides-grid" aria-label="Featured buying guides">
        {guide_cards_html}
      </section>

      <div class="section-heading">
        <h2>Tracked Product Gaps</h2>
        <p>Click any product title for full review, pros/cons, and compliance notes</p>
      </div>
      <section class="controls" aria-label="Filter products">
        <input id="searchInput" type="search" placeholder="Search product, demand signal, or region…" />
        <select id="categoryFilter" aria-label="Filter by category">
          <option value="">All categories</option>
          {category_options}
        </select>
        <select id="regionFilter" aria-label="Filter by origin region">
          <option value="">All regions</option>
          {region_options}
        </select>
        <select id="sortOrder" aria-label="Sort products">
          <option value="score-desc">Sort: Highest Gap Score</option>
          <option value="name-asc">Sort: Name (A–Z)</option>
          <option value="date-desc">Sort: Recently Added</option>
        </select>
      </section>

      <div class="result-meta">
        <span id="resultCount">Showing {len(products)} of {len(products)} products</span>
        <span>Prices indicative at research date · <a href="disclosure.html">How we earn commissions</a></span>
      </div>

      <section id="productGrid" class="grid" aria-live="polite"></section>
    </div>"""

    extra_scripts = f"""
  <script>
    const PRODUCTS = {data_json};
    const grid = document.getElementById("productGrid");
    const searchInput = document.getElementById("searchInput");
    const categoryFilter = document.getElementById("categoryFilter");
    const regionFilter = document.getElementById("regionFilter");
    const sortOrder = document.getElementById("sortOrder");
    const resultCount = document.getElementById("resultCount");

    function escapeHtml(str) {{
      return String(str ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
    }}

    function render() {{
      const q = searchInput.value.trim().toLowerCase();
      const cat = categoryFilter.value;
      const reg = regionFilter.value;
      const sort = sortOrder.value;

      let filtered = PRODUCTS.filter((p) => {{
        if (cat && p.category !== cat) return false;
        if (reg && p.origin_region !== reg) return false;
        if (!q) return true;
        const haystack = [
          p.name, p.category, p.origin_region, p.overseas_source,
          p.demand_signal, p.au_gap_rationale, p.compliance_note
        ].join(" ").toLowerCase();
        return haystack.includes(q);
      }});

      filtered.sort((a, b) => {{
        if (sort === "name-asc") return a.name.localeCompare(b.name);
        if (sort === "date-desc") return String(b.date_added).localeCompare(String(a.date_added));
        return Number(b.gap_score) - Number(a.gap_score);
      }});

      resultCount.textContent = `Showing ${{filtered.length}} of ${{PRODUCTS.length}} products`;
      if (filtered.length === 0) {{
        grid.innerHTML = `<div class="empty-state">No products match your current filter. Try clearing the search or category selector.</div>`;
        return;
      }}

      grid.innerHTML = filtered.map((p) => `
        <article class="card">
          <div>
            <div class="card-top">
              <span class="badge">${{escapeHtml(p.category)}}</span>
              <span class="score">${{Number(p.gap_score).toFixed(1)}}/10</span>
            </div>
            <h2><a href="products/${{escapeHtml(p.slug)}}.html">${{escapeHtml(p.name)}}</a></h2>
            <p class="origin-line">Origin: ${{escapeHtml(p.origin_region)}} · ${{escapeHtml(p.overseas_source)}}</p>
          </div>
          <div class="price-box">
            <div>
              <span class="price-label">Overseas Price</span>
              <span class="price-value">${{escapeHtml(p.overseas_price)}}</span>
            </div>
            <div>
              <span class="price-label">AU Market Status</span>
              <span class="price-value">${{escapeHtml(p.au_grey_market_price)}}</span>
            </div>
          </div>
          <div class="detail-block">
            <div class="detail-title">Why There's an AU Gap</div>
            <p>${{escapeHtml(p.au_gap_rationale)}}</p>
          </div>
          <div class="compliance">
            <strong>AU Note:</strong> ${{escapeHtml(p.compliance_note)}}
          </div>
          <div class="card-actions">
            <a class="btn btn-primary" href="products/${{escapeHtml(p.slug)}}.html">Read Full Review</a>
            <a class="btn btn-secondary" href="${{escapeHtml(p.resolved_affiliate_url)}}" target="_blank" rel="nofollow sponsored noopener">${{escapeHtml(p.primary_cta_label)}}</a>
          </div>
        </article>
      `).join("");
    }}

    searchInput.addEventListener("input", render);
    categoryFilter.addEventListener("change", render);
    regionFilter.addEventListener("change", render);
    sortOrder.addEventListener("change", render);
    render();
  </script>"""

    ld = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": SITE_TITLE,
        "url": canonical_url("index.html"),
        "description": "Independent radar tracking trending overseas consumer products with Australian market gaps.",
    }
    return render_shell(
        rel_path="index.html",
        prefix="",
        active_section="index",
        title=f"{SITE_TITLE} — Overseas Trends Not Yet Mainstream in Australia",
        description="Independent radar tracking high-momentum consumer products in the US, Japan, UK, and Europe that remain underserved in Australia.",
        og_type="website",
        header_html=header_html,
        main_html=main_html,
        updated_on=updated_on,
        json_ld=ld,
        extra_scripts=extra_scripts,
    )


def render_product_page(product: dict[str, Any], updated_on: str) -> tuple[str, str]:
    slug = product_slug(product)
    rel_path = f"products/{slug}.html"
    name = str(product.get("name", "Product"))
    category = str(product.get("category", "General"))
    origin = str(product.get("origin_region", "Overseas"))
    source = str(product.get("overseas_source", "Overseas retailer"))
    overseas_price = str(product.get("overseas_price", "Check retailer"))
    aud_base = str(product.get("estimated_aud_base", "Varies with FX"))
    au_status = str(product.get("au_grey_market_price", "Limited local stock"))
    demand = str(product.get("demand_signal", ""))
    gap = str(product.get("au_gap_rationale", ""))
    compliance = str(product.get("compliance_note", "Verify AU plug, voltage, and GST/import duties."))
    score = float(product.get("gap_score", 8.0))
    aff_network = str(product.get("affiliate_network", "eBay Partner Network / Amazon AU / Direct"))

    pros = product.get("pros") or [
        "Strong verified demand signal in its home overseas market",
        "Underserved locally — minimal mainstream Australian retail competition",
    ]
    cons = product.get("cons") or [
        "Limited official Australian warranty and walk-in retail support",
        "Confirm total landed cost including shipping and import taxes before ordering",
    ]

    primary_url = resolve_url(str(product.get("affiliate_url_template", "#")))
    primary_label = str(product.get("primary_cta_label", "Check AU Availability"))
    alt_url = resolve_url(str(product.get("alt_affiliate_url_template", "")))
    alt_label = str(product.get("alt_cta_label", "Overseas / Direct Option"))
    secondary_au = resolve_url(str(product.get("secondary_au_url_template", "")))
    source_url = str(product.get("source_url", ""))
    guide_slug = str(product.get("guide_slug", "importing-overseas-tech-australia.html"))
    guide_title = str(product.get("guide_title", "Importing Overseas Tech to Australia"))

    pros_html = "".join(f"<li>{html.escape(str(item))}</li>" for item in pros)
    cons_html = "".join(f"<li>{html.escape(str(item))}</li>" for item in cons)

    alt_btn = (
        f'<a class="btn btn-secondary" href="{html.escape(alt_url)}" target="_blank" rel="nofollow sponsored noopener">{html.escape(alt_label)}</a>'
        if alt_url
        else ""
    )
    amazon_btn = (
        f'<a class="btn btn-secondary" href="{html.escape(secondary_au)}" target="_blank" rel="nofollow sponsored noopener">Search Amazon AU</a>'
        if secondary_au
        else ""
    )
    src_btn = (
        f'<a class="btn btn-secondary" href="{html.escape(source_url)}" target="_blank" rel="noopener">Official Source</a>'
        if source_url
        else ""
    )

    header_html = f"""
  <header>
    <div class="wrap-narrow">
      <div class="breadcrumb"><a href="../index.html">Radar</a> / <span>{html.escape(category)}</span> / {html.escape(name)}</div>
      <span class="eyebrow">{html.escape(category)} · {html.escape(origin)} · Gap Score {score:.1f}/10</span>
      <h1>{html.escape(name)}: Australian Availability &amp; Import Review</h1>
      <p class="subtitle">Pricing comparison, demand signal, pros/cons, and Australian compliance notes for buyers and small-scale importers.</p>
    </div>
  </header>"""

    main_html = f"""
    <div class="wrap-narrow">
      <article class="doc-card">
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Origin &amp; Source</th>
                <th>Overseas Price</th>
                <th>Estimated AUD Base</th>
                <th>AU Market Status</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>{html.escape(origin)}<br><small>{html.escape(source)}</small></td>
                <td><strong>{html.escape(overseas_price)}</strong></td>
                <td>{html.escape(aud_base)}</td>
                <td>{html.escape(au_status)}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="cta-panel">
          <p><strong>Check current availability</strong> (affiliate links may earn a commission at no extra cost to you — see <a href="../disclosure.html">Disclosure</a>):</p>
          <div class="card-actions" style="padding-top:0;">
            <a class="btn btn-primary" href="{html.escape(primary_url)}" target="_blank" rel="nofollow sponsored noopener">{html.escape(primary_label)}</a>
            {alt_btn}
            {amazon_btn}
            {src_btn}
          </div>
        </div>

        <h2>Overseas Demand Signal</h2>
        <p>{html.escape(demand)}</p>

        <h2>Why There Is an Australian Market Gap</h2>
        <p>{html.escape(gap)}</p>

        <h2>Australian Compliance &amp; Import Checklist</h2>
        <div class="compliance" style="font-size:0.92rem; padding:0.8rem 0.95rem;">
          <strong>Important AU Check:</strong> {html.escape(compliance)}
        </div>
        <p>Need a refresher on plug types, 100V/120V/230V mains rules, VoLTE compatibility, or the AUD $1,000 low-value GST threshold? Read our <a href="../guides/importing-overseas-tech-australia.html">Australian Import Handbook</a>.</p>

        <div class="pros-cons">
          <div class="pc-box pros">
            <h3>Pros</h3>
            <ul>{pros_html}</ul>
          </div>
          <div class="pc-box cons">
            <h3>Cons</h3>
            <ul>{cons_html}</ul>
          </div>
        </div>

        <div class="callout">
          <strong>Related Guide:</strong> <a href="../guides/{html.escape(guide_slug)}">{html.escape(guide_title)}</a>
        </div>

        <p><small>Affiliate pathway researched: {html.escape(aff_network)} · Added {html.escape(str(product.get("date_added", updated_on)))}</small></p>
        <p><a href="../index.html">← Back to all tracked product gaps</a></p>
      </article>
    </div>"""

    ld = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": name,
        "category": category,
        "description": f"{demand} {gap}",
        "url": canonical_url(rel_path),
    }
    page_html = render_shell(
        rel_path=rel_path,
        prefix="../",
        active_section="index",
        title=f"{name} Australia Availability & Review — {SITE_TITLE}",
        description=f"Is {name} available in Australia? Compare overseas pricing ({overseas_price}), AU import costs, pros/cons, and compliance notes.",
        og_type="article",
        header_html=header_html,
        main_html=main_html,
        updated_on=updated_on,
        json_ld=ld,
    )
    return rel_path, page_html


def render_guide_sunrise(updated_on: str) -> tuple[str, str]:
    rel_path = "guides/sunrise-alarms-australia.html"
    header_html = """
  <header>
    <div class="wrap-narrow">
      <div class="breadcrumb"><a href="../index.html">Radar</a> / Guides / Sunrise Alarms Australia</div>
      <span class="eyebrow">Comparison Guide · Sleep Tech</span>
      <h1>Sunrise Alarms in Australia: Hatch Restore 3 vs Lumie Bodyclock Glow 150</h1>
      <p class="subtitle">Comparing America's dominant bedside sleep gadget against the UK's medical-device sunrise classic for Australian bedrooms.</p>
    </div>
  </header>"""
    main_html = """
    <div class="wrap-narrow">
      <article class="doc-card">
        <p>Mainstream Australian retail carries very few premium sunrise alarms, leaving local buyers choosing between hefty grey-market markups or overseas orders. Two of the strongest contenders right now are the US-built <a href="../products/hatch-restore-3.html">Hatch Restore 3</a> and the UK-designed <a href="../products/lumie-bodyclock-glow-150.html">Lumie Bodyclock Glow 150</a>.</p>

        <h2>Side-by-Side Comparison</h2>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Feature</th>
                <th>Hatch Restore 3 (US)</th>
                <th>Lumie Bodyclock Glow 150 (UK)</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>Overseas Retail</strong></td>
                <td>USD $169.99 (~AUD $263 base)</td>
                <td>GBP £119.00 (~AUD $235 base)</td>
              </tr>
              <tr>
                <td><strong>Typical AU Import Price</strong></td>
                <td>AUD $300–$400 (proxy) / $335–$371 (eBay AU)</td>
                <td>AUD $350–$700 across Lumie range</td>
              </tr>
              <tr>
                <td><strong>Plug / Voltage Note</strong></td>
                <td>US Type A plug → cheap AU Type I adapter</td>
                <td>UK 230V matches AU mains; Type G plug needs adapter</td>
              </tr>
              <tr>
                <td><strong>Subscription / App</strong></td>
                <td>App setup; optional Hatch+ audio subscription</td>
                <td>Standalone hardware controls; zero subscription</td>
              </tr>
              <tr>
                <td><strong>Key Strength</strong></td>
                <td>Polished phone-free wind-down &amp; sleep sounds</td>
                <td>UK/EU MDR certified sunrise/sunset lighting</td>
              </tr>
            </tbody>
          </table>
        </div>

        <h2>Which Should Australian Buyers Pick?</h2>
        <ul>
          <li><strong>Pick Hatch Restore 3</strong> if you want a modern bedside routine machine with rich soundscapes and tactile sleep/wake buttons, and don't mind using a US-to-AU Type I plug adapter.</li>
          <li><strong>Pick Lumie Bodyclock Glow 150</strong> if you prefer a subscription-free, 230V-native sunrise lamp with medical-device lighting pedigree from a company specialising in light therapy since 1991.</li>
        </ul>

        <div class="callout">
          <strong>Import Tax Check:</strong> Both devices sit well below the AUD $1,000 low-value customs threshold when ordered individually for personal use. Read our <a href="importing-overseas-tech-australia.html">Australian Import Handbook</a> for plug and safety checks.
        </div>

        <p>Explore the full reviews: <a href="../products/hatch-restore-3.html">Hatch Restore 3 Review</a> · <a href="../products/lumie-bodyclock-glow-150.html">Lumie Bodyclock Glow 150 Review</a></p>
      </article>
    </div>"""
    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": "Sunrise Alarms in Australia: Hatch Restore 3 vs Lumie Bodyclock Glow 150",
        "dateModified": updated_on,
        "author": {"@type": "Organization", "name": SITE_TITLE},
    }
    return rel_path, render_shell(
        rel_path=rel_path,
        prefix="../",
        active_section="guides",
        title=f"Sunrise Alarms in Australia: Hatch Restore 3 vs Lumie Glow 150 — {SITE_TITLE}",
        description="Compare Hatch Restore 3 (US) vs Lumie Bodyclock Glow 150 (UK) for Australian buyers: landed prices, voltage, plug adapters, and subscriptions.",
        og_type="article",
        header_html=header_html,
        main_html=main_html,
        updated_on=updated_on,
        json_ld=ld,
    )


def render_guide_epaper(updated_on: str) -> tuple[str, str]:
    rel_path = "guides/e-paper-tablets-australia.html"
    header_html = """
  <header>
    <div class="wrap-narrow">
      <div class="breadcrumb"><a href="../index.html">Radar</a> / Guides / E-Paper Tablets Australia</div>
      <span class="eyebrow">Comparison Guide · Focus Tech</span>
      <h1>E-Paper Tablets in Australia: Daylight DC-1 vs Fujitsu QUADERNO A4 Gen.3C</h1>
      <p class="subtitle">Choosing between America's 60fps amber Live Paper slate and Japan's featherlight 13.3-inch color A4 notebook.</p>
    </div>
  </header>"""
    main_html = """
    <div class="wrap-narrow">
      <article class="doc-card">
        <p>Australian readers looking beyond mainstream e-ink tablets increasingly import two standout overseas devices: the US-built <a href="../products/daylight-computer-dc-1.html">Daylight Computer DC-1</a> and the Japan-only <a href="../products/fujitsu-quaderno-a4-gen3c.html">Fujitsu QUADERNO A4 (Gen.3C)</a>. Both use USB-C charging, avoiding mains-voltage headaches, yet they serve very different workflows.</p>

        <h2>Side-by-Side Comparison</h2>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Attribute</th>
                <th>Daylight Computer DC-1 (US)</th>
                <th>Fujitsu QUADERNO A4 Gen.3C (JP)</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>Display</strong></td>
                <td>10.5″ monochrome 60fps Live Paper + amber backlight</td>
                <td>13.3″ color E-Paper (no built-in front light)</td>
              </tr>
              <tr>
                <td><strong>Overseas Price</strong></td>
                <td>USD $729 (~AUD $1,130 base)</td>
                <td>¥79,750 JP incl. tax (~USD $599 US importer)</td>
              </tr>
              <tr>
                <td><strong>AU Availability</strong></td>
                <td>Direct US batch shipping only</td>
                <td>Japan-only official store; eBay AU / proxy ($889–$1,253)</td>
              </tr>
              <tr>
                <td><strong>Software Ecosystem</strong></td>
                <td>Custom Android SolOS (runs Obsidian, readers, etc.)</td>
                <td>Dedicated distraction-free PDF &amp; 8-color markup OS</td>
              </tr>
              <tr>
                <td><strong>Best Fit</strong></td>
                <td>Evening reading, note-taking, fluid web/app scrolling</td>
                <td>Academic PDFs, contracts, sheet music at full A4 scale</td>
              </tr>
            </tbody>
          </table>
        </div>

        <h2>Watch the AUD $1,000 Import Threshold</h2>
        <p>Unlike smaller accessories, both tablets sit near or above AUD $1,000 once converted and shipped. Expect 10% GST and potential courier disbursement fees when importing above the threshold—factor that into your budget before choosing a proxy or grey-market seller.</p>

        <p>Explore the full reviews: <a href="../products/daylight-computer-dc-1.html">Daylight Computer DC-1 Review</a> · <a href="../products/fujitsu-quaderno-a4-gen3c.html">Fujitsu QUADERNO A4 Gen.3C Review</a></p>
      </article>
    </div>"""
    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": "E-Paper Tablets in Australia: Daylight DC-1 vs Fujitsu QUADERNO A4 Gen.3C",
        "dateModified": updated_on,
        "author": {"@type": "Organization", "name": SITE_TITLE},
    }
    return rel_path, render_shell(
        rel_path=rel_path,
        prefix="../",
        active_section="guides",
        title=f"E-Paper Tablets in Australia: Daylight DC-1 vs Fujitsu QUADERNO A4 — {SITE_TITLE}",
        description="Compare Daylight Computer DC-1 (US) vs Fujitsu QUADERNO A4 Gen.3C (Japan) for Australian buyers: display tech, pricing, proxies, and GST rules.",
        og_type="article",
        header_html=header_html,
        main_html=main_html,
        updated_on=updated_on,
        json_ld=ld,
    )


def render_guide_importing(updated_on: str) -> tuple[str, str]:
    rel_path = "guides/importing-overseas-tech-australia.html"
    header_html = """
  <header>
    <div class="wrap-narrow">
      <div class="breadcrumb"><a href="../index.html">Radar</a> / Guides / Importing Overseas Tech</div>
      <span class="eyebrow">Buyer Handbook · Australia</span>
      <h1>Importing Overseas Tech to Australia: Voltage, RCM, VoLTE &amp; the AUD $1,000 Rule</h1>
      <p class="subtitle">A practical pre-purchase checklist before ordering electronics from the US, Japan, UK, or Europe.</p>
    </div>
  </header>"""
    main_html = """
    <div class="wrap-narrow">
      <article class="doc-card">
        <h2>1. Mains Voltage &amp; Plug Compatibility</h2>
        <p>Australia uses <strong>230V / 50Hz</strong> with <strong>Type I</strong> wall sockets. Check the power label before plugging in any overseas product:</p>
        <ul>
          <li><strong>USB-C Devices (Safest):</strong> Tablets like the <a href="../products/daylight-computer-dc-1.html">Daylight DC-1</a> and <a href="../products/fujitsu-quaderno-a4-gen3c.html">Fujitsu QUADERNO A4</a> simply charge from any certified Australian USB-C brick.</li>
          <li><strong>100V–240V Dual-Voltage Power Bricks:</strong> Many sleep gadgets (such as the <a href="../products/hatch-restore-3.html">Hatch Restore 3</a>) work on AU voltage using only a simple Type I travel/plug adapter.</li>
          <li><strong>230V UK / EU / 220V Korean Appliances:</strong> Voltage is closely aligned with Australia (e.g., <a href="../products/lumie-bodyclock-glow-150.html">Lumie Bodyclock Glow 150</a>), though you still need plug/compliance checks.</li>
          <li><strong>100V Japanese / 120V US Heating Appliances (Caution):</strong> Never plug a 100V Japanese kettle or toaster directly into an Australian 230V wall outlet. Commercial resale of mains-powered appliances in Australia (such as the <a href="../products/balmuda-moonkettle-kpt02.html">BALMUDA MoonKettle</a>) requires Australian <strong>RCM / SAA electrical safety certification</strong>.</li>
        </ul>

        <h2>2. Mobile Phones &amp; Post-3G VoLTE Bands</h2>
        <p>Following Australia's 3G network shutdown, imported minimalist handsets like the <a href="../products/mudita-kompakt.html">Mudita Kompakt</a> must support local Australian 4G bands and <strong>VoLTE emergency calling</strong> across Telstra, Optus, or Vodafone. Always confirm exact band compatibility with your carrier before ordering non-local phones.</p>

        <h2>3. The AUD $1,000 Low-Value GST &amp; Customs Rule</h2>
        <p>For personal imports, parcels valued at <strong>AUD $1,000 or less</strong> are generally exempt from formal customs duty (though larger overseas retailers may still collect 10% GST at checkout under Australia's low-value goods rules). Once a single shipment exceeds <strong>AUD $1,000</strong>, expect formal border import processing, 10% GST, potential duty, and courier clearance fees.</p>

        <h2>4. Warranty &amp; Returns Reality</h2>
        <p>Parallel and proxy imports rarely qualify for local Australian warranty repairs. Factor international return shipping costs into your decision—especially on fragile glass/e-paper screens and small appliances.</p>

        <div class="callout">
          <strong>Disclaimer:</strong> This guide is general educational information, not legal, electrical-compliance, or customs advice. Confirm official requirements with the Australian Border Force, Electrical Regulatory Authorities Council (ERAC), and your mobile carrier where applicable.
        </div>

        <p><a href="../index.html">← Browse all tracked Australian product gaps</a></p>
      </article>
    </div>"""
    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": "Importing Overseas Tech to Australia: Voltage, RCM, VoLTE & the AUD $1,000 Rule",
        "dateModified": updated_on,
        "author": {"@type": "Organization", "name": SITE_TITLE},
    }
    return rel_path, render_shell(
        rel_path=rel_path,
        prefix="../",
        active_section="guides",
        title=f"Importing Overseas Tech to Australia: Voltage, RCM, VoLTE & GST — {SITE_TITLE}",
        description="Practical Australian buyer checklist for overseas electronics: 100V/120V/230V voltage, RCM safety rules, VoLTE bands, and the AUD $1,000 GST rule.",
        og_type="article",
        header_html=header_html,
        main_html=main_html,
        updated_on=updated_on,
        json_ld=ld,
    )


def render_about(updated_on: str) -> str:
    header_html = f"""
  <header>
    <div class="wrap-narrow">
      <span class="eyebrow">About the Radar</span>
      <h1>About {html.escape(SITE_TITLE)}</h1>
      <p class="subtitle">Independent market-gap research tracking trending overseas consumer products that have not yet entered mainstream Australian retail.</p>
    </div>
  </header>"""
    main_html = """
    <div class="wrap-narrow">
      <article class="doc-card">
        <h2>Our Mission</h2>
        <p>Many standout consumer products gain strong momentum in the United States, Japan, the United Kingdom, and Europe months or years before reaching Australian shelves. AU Product-Gap Radar documents those gaps with standalone product reviews, side-by-side comparison guides, pricing reality checks, and Australian import notes.</p>
        <h2>How We Evaluate Product Gaps</h2>
        <ul>
          <li><strong>Overseas Demand Signal:</strong> Sustained reviews, retail sell-outs, media coverage, or active enthusiast communities in the product's home market.</li>
          <li><strong>Australian Availability Check:</strong> Whether the product is stocked by mainstream Australian retailers or limited to grey-market imports, purchasing proxies, or direct overseas shipping.</li>
          <li><strong>Landed-Price Reality:</strong> Comparing overseas retail prices against typical Australian reseller markups, shipping, and the AUD $1,000 low-value GST/customs threshold.</li>
          <li><strong>Local Practicality:</strong> Flagging plug types, voltage differences, RCM/SAA electrical compliance considerations, and 4G/VoLTE carrier band checks.</li>
        </ul>
        <p>Read our <a href="disclosure.html">Affiliate Disclosure</a> or send a product tip via <a href="contact.html">Contact</a>.</p>
      </article>
    </div>"""
    return render_shell(
        rel_path="about.html",
        prefix="",
        active_section="about.html",
        title=f"About — {SITE_TITLE}",
        description="Learn how AU Product-Gap Radar researches trending overseas consumer products and evaluates Australian market availability.",
        og_type="website",
        header_html=header_html,
        main_html=main_html,
        updated_on=updated_on,
    )


def render_disclosure(updated_on: str) -> str:
    header_html = f"""
  <header>
    <div class="wrap-narrow">
      <span class="eyebrow">Transparency</span>
      <h1>Affiliate Disclosure</h1>
      <p class="subtitle">Clear information about how outbound retail and partner links are monetised on {html.escape(SITE_TITLE)}.</p>
    </div>
  </header>"""
    main_html = f"""
    <div class="wrap-narrow">
      <article class="doc-card">
        <div class="callout">
          <strong>Amazon Associates Australia Statement:</strong> As an Amazon Associate I earn from qualifying purchases.
        </div>
        <h2>How Affiliate Links Work</h2>
        <p>{html.escape(SITE_TITLE)} is reader-supported. When you click certain outbound links to retailers, proxy services, or manufacturers and make a qualifying purchase, we may earn a small commission at <strong>no additional cost to you</strong>. Prices, stock availability, and shipping terms are set solely by the merchant.</p>
        <h2>Affiliate Programs &amp; Networks</h2>
        <ul>
          <li><strong>eBay Partner Network (EPN):</strong> Links to <code>ebay.com.au</code> listings or searches may include an eBay Partner Network campaign identifier.</li>
          <li><strong>Awin Network:</strong> Select European/UK brand links (such as Lumie and Mudita) may participate via Awin.</li>
          <li><strong>Amazon Associates Australia:</strong> Outbound links to <code>amazon.com.au</code> may include our Associate tracking tag. Keep the exact Amazon Associate statement above visible and unchanged.</li>
          <li><strong>Impact, ZenMarket &amp; Direct Brand Programs:</strong> Links to direct-to-consumer brands or Japanese proxy services may carry a referral or affiliate parameter.</li>
        </ul>
        <p>Product inclusion and gap scores reflect overseas demand and local availability research—not sponsorship fees. Questions? Visit <a href="contact.html">Contact</a>.</p>
      </article>
    </div>"""
    return render_shell(
        rel_path="disclosure.html",
        prefix="",
        active_section="disclosure.html",
        title=f"Affiliate Disclosure — {SITE_TITLE}",
        description="Affiliate disclosure covering eBay Partner Network, Awin, Amazon Associates Australia, Impact, ZenMarket, and direct brand programs.",
        og_type="website",
        header_html=header_html,
        main_html=main_html,
        updated_on=updated_on,
    )


def render_privacy(updated_on: str) -> str:
    header_html = """
  <header>
    <div class="wrap-narrow">
      <span class="eyebrow">Privacy Policy</span>
      <h1>Privacy Policy</h1>
      <p class="subtitle">Plain-language overview of how this static site handles data, cookies, and outbound links.</p>
    </div>
  </header>"""
    main_html = f"""
    <div class="wrap-narrow">
      <article class="doc-card">
        <h2>Static Site — No Accounts or Payments</h2>
        <p>{html.escape(SITE_TITLE)} is a static informational website hosted on GitHub Pages. We do not offer user accounts, logins, shopping carts, or payment processing, and we do not directly collect or store personal payment details or form submissions.</p>
        <h2>Search &amp; Filter Controls</h2>
        <p>All search, category filters, and sorting run locally inside your browser. Filter selections are never sent to a database or stored by us.</p>
        <h2>External Affiliate Links &amp; Third-Party Cookies</h2>
        <p>Clicking outbound links to retailers or affiliate networks (eBay Australia, Amazon Australia, Awin, Impact, ZenMarket, or brand stores) takes you to external sites that may set cookies or use referral tracking under their own privacy policies.</p>
        <h2>Hosting &amp; Analytics</h2>
        <ul>
          <li><strong>Hosting Logs:</strong> GitHub Pages may collect standard technical connection logs under GitHub's privacy statement.</li>
          <li><strong>Analytics Placeholder:</strong> No third-party advertising trackers run by default. If privacy-friendly analytics are added later, this policy will be updated.</li>
        </ul>
        <p>Contact: <a href="mailto:{html.escape(CONTACT_EMAIL)}">{html.escape(CONTACT_EMAIL)}</a> · Effective {updated_on}.</p>
      </article>
    </div>"""
    return render_shell(
        rel_path="privacy.html",
        prefix="",
        active_section="privacy.html",
        title=f"Privacy Policy — {SITE_TITLE}",
        description="Plain-language privacy policy for AU Product-Gap Radar, a static site with no accounts, payments, or advertising trackers.",
        og_type="website",
        header_html=header_html,
        main_html=main_html,
        updated_on=updated_on,
    )


def render_contact(updated_on: str) -> str:
    header_html = f"""
  <header>
    <div class="wrap-narrow">
      <span class="eyebrow">Get in Touch</span>
      <h1>Contact {html.escape(SITE_TITLE)}</h1>
      <p class="subtitle">Send product-gap tips, pricing or availability corrections, or affiliate/partnership inquiries.</p>
    </div>
  </header>"""
    main_html = f"""
    <div class="wrap-narrow">
      <article class="doc-card">
        <h2>Direct Email</h2>
        <div class="callout">
          <strong>Email:</strong> <a href="mailto:{html.escape(CONTACT_EMAIL)}">{html.escape(CONTACT_EMAIL)}</a>
        </div>
        <h2>Helpful Details to Include</h2>
        <ul>
          <li><strong>Product Tip:</strong> Product name, overseas store link, and approximate local price.</li>
          <li><strong>Correction:</strong> If a listed product now has an official Australian distributor or retailer, send the link so we can update our review.</li>
          <li><strong>Brand / Affiliate Inquiries:</strong> Storefront domain, Australian shipping policy, and affiliate program network.</li>
        </ul>
        <p>Learn more on our <a href="about.html">About</a> and <a href="disclosure.html">Affiliate Disclosure</a> pages.</p>
      </article>
    </div>"""
    return render_shell(
        rel_path="contact.html",
        prefix="",
        active_section="contact.html",
        title=f"Contact — {SITE_TITLE}",
        description="Contact AU Product-Gap Radar for overseas product tips, Australian availability corrections, or affiliate inquiries.",
        og_type="website",
        header_html=header_html,
        main_html=main_html,
        updated_on=updated_on,
    )


def render_robots_txt() -> str:
    return f"""User-agent: *
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
"""


def render_sitemap_xml(rel_paths: list[tuple[str, str, str]], updated_on: str) -> str:
    url_blocks = []
    for rel_path, priority, freq in rel_paths:
        loc = html.escape(canonical_url(rel_path))
        url_blocks.append(
            f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{updated_on}</lastmod>
    <changefreq>{freq}</changefreq>
    <priority>{priority}</priority>
  </url>"""
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(url_blocks)
        + "\n</urlset>\n"
    )


def main() -> int:
    if not PRODUCTS_FILE.exists():
        raise FileNotFoundError(f"Missing {PRODUCTS_FILE}")
    with PRODUCTS_FILE.open("r", encoding="utf-8") as f:
        products = json.load(f)

    updated_on = date.today().isoformat()
    (DIST_DIR / "products").mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "guides").mkdir(parents=True, exist_ok=True)

    outputs: dict[str, str] = {
        "index.html": render_index(products, updated_on),
        "about.html": render_about(updated_on),
        "disclosure.html": render_disclosure(updated_on),
        "privacy.html": render_privacy(updated_on),
        "contact.html": render_contact(updated_on),
    }

    sitemap_entries: list[tuple[str, str, str]] = [
        ("index.html", "1.0", "weekly"),
        ("about.html", "0.7", "monthly"),
        ("disclosure.html", "0.6", "monthly"),
        ("privacy.html", "0.5", "monthly"),
        ("contact.html", "0.6", "monthly"),
    ]

    for p in products:
        rel_path, page_html = render_product_page(p, updated_on)
        outputs[rel_path] = page_html
        sitemap_entries.append((rel_path, "0.8", "weekly"))

    for rel_path, page_html in [
        render_guide_sunrise(updated_on),
        render_guide_epaper(updated_on),
        render_guide_importing(updated_on),
    ]:
        outputs[rel_path] = page_html
        sitemap_entries.append((rel_path, "0.9", "monthly"))

    outputs["robots.txt"] = render_robots_txt()
    outputs["sitemap.xml"] = render_sitemap_xml(sitemap_entries, updated_on)

    for rel_path, content in outputs.items():
        target = DIST_DIR / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    html_count = sum(1 for k in outputs if k.endswith(".html"))
    print(f"[OK] Built {html_count} HTML pages + robots.txt + sitemap.xml ({len(sitemap_entries)} sitemap URLs).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
