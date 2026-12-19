#!/usr/bin/env python3
"""
Static Site Builder for AU Product-Gap Radar ($0-overhead GitHub Pages)

Reads products.json and generates a fast, self-contained, affiliate-review-ready
static site inside dist/:
  - index.html        (Interactive product-gap directory with search/filter/sort)
  - about.html        (Site mission and methodology)
  - disclosure.html   (Affiliate disclosure covering Amazon AU, eBay, Impact, direct)
  - privacy.html      (Plain-language static-site privacy policy)
  - contact.html      (Configurable contact page via CONTACT_EMAIL)
  - robots.txt        (Crawler guidance pointing to sitemap.xml)
  - sitemap.xml       (Homepage + all 4 compliance pages)
"""

from __future__ import annotations

import html
import json
import os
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
CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL", "hello@example.com").strip() or "hello@example.com"
AFFILIATE_TAG = os.environ.get("AFFILIATE_TAG", "YOUR_AU_TAG-22").strip() or "YOUR_AU_TAG-22"
IMPACT_REF = os.environ.get("IMPACT_REF", "YOUR_IMPACT_REF").strip() or "YOUR_IMPACT_REF"
EBAY_CAMPID = os.environ.get("EBAY_CAMPID", "YOUR_EBAY_CAMPID").strip() or "YOUR_EBAY_CAMPID"

NAV_ITEMS = [
    ("index.html", "Radar"),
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
  --shadow: 0 2px 10px rgba(18, 33, 29, 0.05);
  --radius: 12px;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
  background: var(--bg);
  color: var(--ink);
  line-height: 1.55;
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
.nav-links a:hover {
  color: #ffffff;
}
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
.wrap {
  max-width: 1160px;
  margin: 0 auto;
  width: 100%;
}
.wrap-narrow {
  max-width: 820px;
  margin: 0 auto;
  width: 100%;
}
.eyebrow {
  display: inline-block;
  font-size: 0.75rem;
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
  max-width: 68ch;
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
.stats-bar strong {
  color: #ffffff;
  font-size: 1.05rem;
}
main {
  flex: 1 0 auto;
  padding: 1.85rem 1.25rem 3.5rem;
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
.controls input,
.controls select {
  width: 100%;
  padding: 0.65rem 0.75rem;
  border: 1px solid var(--border);
  border-radius: 8px;
  font-size: 0.92rem;
  color: var(--ink);
  background: #fbfcfc;
}
.controls input:focus,
.controls select:focus {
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
.card h2 {
  margin: 0.2rem 0 0;
  font-size: 1.2rem;
  line-height: 1.25;
}
.origin-line {
  margin: 0;
  font-size: 0.85rem;
  color: var(--muted);
}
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
.price-value {
  font-weight: 700;
  color: var(--ink);
}
.detail-block p {
  margin: 0.25rem 0 0;
  font-size: 0.9rem;
  color: #263631;
}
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
.btn-primary:hover {
  background: var(--accent-hover);
}
.btn-secondary {
  background: #ffffff;
  color: var(--ink);
  border-color: var(--border);
}
.btn-secondary:hover {
  background: #f2f5f4;
}
.doc-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 2rem;
  box-shadow: var(--shadow);
}
.doc-card h2 {
  margin: 1.5rem 0 0.5rem;
  font-size: 1.2rem;
  color: var(--ink);
}
.doc-card h2:first-child { margin-top: 0; }
.doc-card p, .doc-card li {
  color: #263631;
  font-size: 0.96rem;
}
.doc-card ul {
  padding-left: 1.25rem;
  margin: 0.4rem 0 0.9rem;
}
.doc-card li { margin-bottom: 0.35rem; }
.doc-card a { color: var(--accent); }
.callout {
  background: var(--accent-soft);
  border-left: 4px solid var(--accent);
  padding: 0.9rem 1.1rem;
  border-radius: 0 8px 8px 0;
  margin: 1rem 0;
  font-size: 0.95rem;
  color: var(--ink);
}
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
.footer-links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem 1.15rem;
}
.footer-links a {
  color: var(--ink);
  text-decoration: none;
  font-weight: 500;
}
.footer-links a:hover {
  text-decoration: underline;
  color: var(--accent);
}
footer p {
  margin: 0.35rem 0;
  max-width: 86ch;
}
footer a {
  color: var(--accent);
}
@media (max-width: 860px) {
  .controls { grid-template-columns: 1fr 1fr; }
}
@media (max-width: 520px) {
  .controls { grid-template-columns: 1fr; }
  .price-box { grid-template-columns: 1fr; }
  .doc-card { padding: 1.35rem; }
}
""".strip()


def resolve_url(template: str) -> str:
    return (
        template.replace("{AFFILIATE_TAG}", AFFILIATE_TAG)
        .replace("{IMPACT_REF}", IMPACT_REF)
        .replace("{EBAY_CAMPID}", EBAY_CAMPID)
    )


def render_nav(active_file: str) -> str:
    links = []
    for href, label in NAV_ITEMS:
        cls = ' class="active"' if href == active_file else ""
        links.append(f'<a href="{href}"{cls}>{html.escape(label)}</a>')
    return f"""
  <nav class="site-nav" aria-label="Primary navigation">
    <div class="nav-inner">
      <a class="brand" href="index.html"><span>●</span> {html.escape(SITE_TITLE)}</a>
      <div class="nav-links">
        {"".join(links)}
      </div>
    </div>
  </nav>"""


def render_footer(updated_on: str) -> str:
    links = " ".join(
        f'<a href="{href}">{html.escape(label)}</a>' for href, label in NAV_ITEMS
    )
    return f"""
  <footer>
    <div class="wrap">
      <div class="footer-top">
        <strong>{html.escape(SITE_TITLE)} · South Australia</strong>
        <div class="footer-links" aria-label="Footer navigation">
          {links}
        </div>
      </div>
      <p><strong>Affiliate Disclosure:</strong> As an Amazon Associate I earn from qualifying purchases. Some outbound links may also participate in eBay Partner Network, Impact, or direct brand affiliate programs at no additional cost to you. See our full <a href="disclosure.html">Affiliate Disclosure</a>.</p>
      <p><strong>Import &amp; Compliance Note:</strong> Product availability, FX estimates, and electrical/carrier notes are informational only. Confirm AU plug type, voltage, RCM compliance, carrier bands, and applicable GST/customs thresholds before ordering. Last updated {updated_on}.</p>
    </div>
  </footer>"""


def canonical_url(filename: str) -> str:
    if filename == "index.html":
        return f"{SITE_URL}/"
    return f"{SITE_URL}/{filename}"


def render_shell(
    *,
    filename: str,
    title: str,
    description: str,
    header_html: str,
    main_html: str,
    updated_on: str,
    extra_scripts: str = "",
) -> str:
    og_url = canonical_url(filename)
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
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{html.escape(og_url)}" />
  <meta property="og:site_name" content="{html.escape(SITE_TITLE)}" />
  <style>{SHARED_CSS}</style>
</head>
<body>
  {render_nav(filename)}
  {header_html}
  <main>
    {main_html}
  </main>
  {render_footer(updated_on)}
  {extra_scripts}
</body>
</html>
"""


def render_index(products: list[dict[str, Any]], updated_on: str) -> str:
    categories = sorted({str(p.get("category", "General")) for p in products})
    regions = sorted({str(p.get("origin_region", "Overseas")) for p in products})
    avg_score = round(sum(float(p.get("gap_score", 0)) for p in products) / len(products), 1) if products else 0.0

    enriched = []
    for p in products:
        copy = dict(p)
        copy["resolved_affiliate_url"] = resolve_url(str(p.get("affiliate_url_template", "#")))
        copy["resolved_alt_url"] = resolve_url(str(p.get("alt_affiliate_url_template", "")))
        enriched.append(copy)

    data_json = json.dumps(enriched, ensure_ascii=False).replace("</", "<\\/")
    category_options = "\n".join(
        f'<option value="{html.escape(cat)}">{html.escape(cat)}</option>' for cat in categories
    )
    region_options = "\n".join(
        f'<option value="{html.escape(reg)}">{html.escape(reg)}</option>' for reg in regions
    )

    header_html = f"""
  <header>
    <div class="wrap">
      <span class="eyebrow">South Australia · Independent Import &amp; Product-Gap Research</span>
      <h1>{html.escape(SITE_TITLE)}</h1>
      <p class="subtitle">Tracking high-momentum consumer products in the US, Japan, UK, and Europe that remain underserved or grey-market only in Australia.</p>
      <div class="stats-bar">
        <div><strong>{len(products)}</strong> Tracked Gaps</div>
        <div><strong>{len(categories)}</strong> Categories</div>
        <div><strong>{avg_score}</strong>/10 Avg. Gap Score</div>
        <div>Updated <strong>{updated_on}</strong></div>
      </div>
    </div>
  </header>"""

    main_html = f"""
    <div class="wrap">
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
        <span>Prices are indicative at research date · <a href="disclosure.html">How we earn commissions</a></span>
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

      grid.innerHTML = filtered.map((p) => {{
        const altLink = p.resolved_alt_url
          ? `<a class="btn btn-secondary" href="${{escapeHtml(p.resolved_alt_url)}}" target="_blank" rel="nofollow sponsored noopener">Overseas / Alt</a>`
          : "";
        const sourceLink = p.source_url
          ? `<a class="btn btn-secondary" href="${{escapeHtml(p.source_url)}}" target="_blank" rel="noopener">Source</a>`
          : "";

        return `
          <article class="card">
            <div>
              <div class="card-top">
                <span class="badge">${{escapeHtml(p.category)}}</span>
                <span class="score">${{Number(p.gap_score).toFixed(1)}}/10</span>
              </div>
              <h2>${{escapeHtml(p.name)}}</h2>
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
              <div class="detail-title">Demand Signal</div>
              <p>${{escapeHtml(p.demand_signal)}}</p>
            </div>

            <div class="detail-block">
              <div class="detail-title">Why There's an AU Gap</div>
              <p>${{escapeHtml(p.au_gap_rationale)}}</p>
            </div>

            <div class="compliance">
              <strong>AU Note:</strong> ${{escapeHtml(p.compliance_note)}}
            </div>

            <div class="card-actions">
              <a class="btn btn-primary" href="${{escapeHtml(p.resolved_affiliate_url)}}" target="_blank" rel="nofollow sponsored noopener">Check AU Availability</a>
              ${{altLink}}
              ${{sourceLink}}
            </div>
          </article>
        `;
      }}).join("");
    }}

    searchInput.addEventListener("input", render);
    categoryFilter.addEventListener("change", render);
    regionFilter.addEventListener("change", render);
    sortOrder.addEventListener("change", render);
    render();
  </script>"""

    return render_shell(
        filename="index.html",
        title=f"{SITE_TITLE} — Overseas Trends Not Yet Mainstream in Australia",
        description="Independent radar tracking high-momentum consumer products in the US, Japan, UK, and Europe that remain underserved in Australia.",
        header_html=header_html,
        main_html=main_html,
        updated_on=updated_on,
        extra_scripts=extra_scripts,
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
        <p>Many standout consumer products gain strong momentum in the United States, Japan, the United Kingdom, and Europe months or years before reaching Australian shelves. AU Product-Gap Radar documents those gaps with practical pricing comparisons, demand signals, and Australian import notes.</p>

        <h2>How We Evaluate Product Gaps</h2>
        <ul>
          <li><strong>Overseas Demand Signal:</strong> Sustained reviews, retail sell-outs, media coverage, or active enthusiast communities in the product's home market.</li>
          <li><strong>Australian Availability Check:</strong> Whether the product is stocked by mainstream Australian retailers or limited to grey-market imports, purchasing proxies, or direct overseas shipping.</li>
          <li><strong>Landed-Price Reality:</strong> Comparing overseas retail prices against typical Australian reseller markups, shipping, and the AUD $1,000 low-value GST/customs threshold.</li>
          <li><strong>Local Practicality:</strong> Flagging plug types, voltage differences (such as 100V Japanese vs. 230V Australian appliances), RCM/SAA electrical compliance considerations, and 4G/VoLTE carrier band checks.</li>
        </ul>

        <h2>Editorial Independence</h2>
        <p>Listings are researched independently and scored on Australian market-gap merit. Some outbound links may earn an affiliate commission at no extra cost to readers; see our <a href="disclosure.html">Affiliate Disclosure</a> for details.</p>

        <p>Have a product tip or correction? Visit our <a href="contact.html">Contact</a> page.</p>
      </article>
    </div>"""
    return render_shell(
        filename="about.html",
        title=f"About — {SITE_TITLE}",
        description="Learn how AU Product-Gap Radar researches trending overseas consumer products and evaluates Australian market availability.",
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
        <p>{html.escape(SITE_TITLE)} is reader-supported. When you click certain outbound links to retailers or manufacturers and make a qualifying purchase, we may earn a small commission at <strong>no additional cost to you</strong>. Prices, stock availability, and shipping terms are set solely by the merchant.</p>

        <h2>Affiliate Programs &amp; Networks</h2>
        <ul>
          <li><strong>Amazon Associates Australia:</strong> Outbound links to <code>amazon.com.au</code> may include our Associate tracking tag. (Note to site owner: keep the exact Amazon Associate statement above visible and unchanged once approved.)</li>
          <li><strong>eBay Partner Network (EPN):</strong> Links to <code>ebay.com.au</code> listings or searches may include an eBay Partner Network campaign identifier.</li>
          <li><strong>Impact &amp; Partner Networks:</strong> Select links to overseas brands or specialty retailers may be tracked through Impact or similar affiliate networks.</li>
          <li><strong>Direct Brand Programs:</strong> Where a brand operates its own referral or affiliate program, outbound links may carry a referral parameter.</li>
        </ul>

        <h2>Australian Consumer Law &amp; Editorial Policy</h2>
        <p>We aim to disclose commercial relationships clearly and prominently in line with Australian Consumer Law and participating affiliate program rules. Product inclusion and gap scores reflect overseas demand and local availability research—not sponsorship fees. Always verify product specifications, warranty terms, voltage/plug compatibility, and landed import costs directly on the seller's checkout page before purchasing.</p>

        <p>Questions about this disclosure? Reach us via our <a href="contact.html">Contact</a> page.</p>
      </article>
    </div>"""
    return render_shell(
        filename="disclosure.html",
        title=f"Affiliate Disclosure — {SITE_TITLE}",
        description="Affiliate disclosure covering Amazon Associates Australia, eBay Partner Network, Impact, and direct brand referral programs.",
        header_html=header_html,
        main_html=main_html,
        updated_on=updated_on,
    )


def render_privacy(updated_on: str) -> str:
    header_html = f"""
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
        <p>{html.escape(SITE_TITLE)} is a static informational website hosted on GitHub Pages. We do not offer user accounts, logins, shopping carts, or payment processing, and we do not directly collect or store personal payment details or form submissions on this site.</p>

        <h2>Search &amp; Filter Controls</h2>
        <p>The search bar, category filters, and sorting controls run entirely inside your browser against publicly loaded product data. Your filter selections are not sent to any database or stored by us.</p>

        <h2>External Affiliate Links &amp; Third-Party Cookies</h2>
        <p>When you click an outbound link to a third-party retailer or affiliate network (such as Amazon Australia, eBay Australia, Impact, or a brand's own storefront), you leave this site. Those external websites may set cookies, use referral parameters, or collect analytics under their own privacy policies to attribute qualifying purchases and fulfil orders.</p>

        <h2>Hosting &amp; Analytics</h2>
        <ul>
          <li><strong>Hosting Logs:</strong> GitHub Pages may collect standard technical connection logs (such as IP address and browser user agent) for security and reliability under GitHub's privacy statement.</li>
          <li><strong>Analytics Placeholder:</strong> This site does not run third-party advertising trackers by default. If privacy-friendly traffic analytics are added in the future, this policy will be updated to identify the provider.</li>
        </ul>

        <h2>Contact &amp; Privacy Requests</h2>
        <p>If you have questions about this policy, email <a href="mailto:{html.escape(CONTACT_EMAIL)}">{html.escape(CONTACT_EMAIL)}</a> or visit our <a href="contact.html">Contact</a> page.</p>
        <p><em>Effective date: {updated_on}</em></p>
      </article>
    </div>"""
    return render_shell(
        filename="privacy.html",
        title=f"Privacy Policy — {SITE_TITLE}",
        description="Plain-language privacy policy for AU Product-Gap Radar, a static site with no accounts, payments, or advertising trackers.",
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
        <p>For product submissions, retailer updates, or partnership inquiries, email us directly:</p>
        <div class="callout">
          <strong>Email:</strong> <a href="mailto:{html.escape(CONTACT_EMAIL)}">{html.escape(CONTACT_EMAIL)}</a>
        </div>

        <h2>Helpful Details to Include</h2>
        <ul>
          <li><strong>Product Tip:</strong> Product name, overseas store link, and approximate local price.</li>
          <li><strong>Correction:</strong> If a listed product has recently launched with an official Australian distributor or retailer, send the store link so we can update the radar.</li>
          <li><strong>Brand / Affiliate Inquiries:</strong> Storefront domain, Australian shipping policy, and affiliate program platform.</li>
        </ul>

        <p>For more background on how we evaluate products, see <a href="about.html">About</a>. For commercial relationship details, see our <a href="disclosure.html">Affiliate Disclosure</a>.</p>
      </article>
    </div>"""
    return render_shell(
        filename="contact.html",
        title=f"Contact — {SITE_TITLE}",
        description="Contact AU Product-Gap Radar for overseas product tips, Australian availability corrections, or affiliate inquiries.",
        header_html=header_html,
        main_html=main_html,
        updated_on=updated_on,
    )


def render_robots_txt() -> str:
    return f"""User-agent: *
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
"""


def render_sitemap_xml(updated_on: str) -> str:
    pages = [
        ("index.html", "1.0", "weekly"),
        ("about.html", "0.7", "monthly"),
        ("disclosure.html", "0.6", "monthly"),
        ("privacy.html", "0.5", "monthly"),
        ("contact.html", "0.6", "monthly"),
    ]
    url_blocks = []
    for filename, priority, freq in pages:
        loc = html.escape(canonical_url(filename))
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
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    outputs = {
        "index.html": render_index(products, updated_on),
        "about.html": render_about(updated_on),
        "disclosure.html": render_disclosure(updated_on),
        "privacy.html": render_privacy(updated_on),
        "contact.html": render_contact(updated_on),
        "robots.txt": render_robots_txt(),
        "sitemap.xml": render_sitemap_xml(updated_on),
    }

    for name, content in outputs.items():
        path = DIST_DIR / name
        path.write_text(content, encoding="utf-8")
        print(f"[OK] Wrote {path.relative_to(ROOT_DIR)} ({len(content.encode('utf-8'))} bytes)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
