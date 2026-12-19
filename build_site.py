#!/usr/bin/env python3
"""
Static Site Builder for AU Product-Gap Radar ($0-overhead GitHub Pages)

Reads products.json and generates a fast, self-contained, responsive static
site at dist/index.html with live search, category/region filtering, sorting,
gap-score badges, compliance notes, and configurable affiliate links.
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
OUTPUT_HTML = DIST_DIR / "index.html"

SITE_TITLE = os.environ.get("SITE_TITLE", "AU Product-Gap Radar")
AFFILIATE_TAG = os.environ.get("AFFILIATE_TAG", "YOUR_AU_TAG-22")
IMPACT_REF = os.environ.get("IMPACT_REF", "YOUR_IMPACT_REF")
EBAY_CAMPID = os.environ.get("EBAY_CAMPID", "YOUR_EBAY_CAMPID")


def resolve_url(template: str) -> str:
    return (
        template.replace("{AFFILIATE_TAG}", AFFILIATE_TAG)
        .replace("{IMPACT_REF}", IMPACT_REF)
        .replace("{EBAY_CAMPID}", EBAY_CAMPID)
    )


def render_page(products: list[dict[str, Any]]) -> str:
    categories = sorted({str(p.get("category", "General")) for p in products})
    regions = sorted({str(p.get("origin_region", "Overseas")) for p in products})
    avg_score = round(sum(float(p.get("gap_score", 0)) for p in products) / len(products), 1) if products else 0.0
    updated_on = date.today().isoformat()

    enriched = []
    for p in products:
        copy = dict(p)
        copy["resolved_affiliate_url"] = resolve_url(str(p.get("affiliate_url_template", "#")))
        copy["resolved_alt_url"] = resolve_url(str(p.get("alt_affiliate_url_template", "")))
        enriched.append(copy)

    # Escape </script> safely when embedding JSON inline
    data_json = json.dumps(enriched, ensure_ascii=False).replace("</", "<\\/")
    category_options = "\n".join(
        f'<option value="{html.escape(cat)}">{html.escape(cat)}</option>' for cat in categories
    )
    region_options = "\n".join(
        f'<option value="{html.escape(reg)}">{html.escape(reg)}</option>' for reg in regions
    )

    return f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(SITE_TITLE)} — Overseas Trends Not Yet Mainstream in Australia</title>
  <meta name="description" content="Independent radar tracking high-momentum consumer products in the US, Japan, UK, and Europe that remain underserved in Australia." />
  <style>
    :root {{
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
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: var(--bg);
      color: var(--ink);
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }}
    header {{
      background: var(--ink);
      color: #f4f7f6;
      padding: 2.75rem 1.25rem 2.25rem;
      border-bottom: 4px solid var(--accent);
    }}
    .wrap {{
      max-width: 1160px;
      margin: 0 auto;
    }}
    .eyebrow {{
      display: inline-block;
      font-size: 0.75rem;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: #8fd3c2;
      margin-bottom: 0.6rem;
    }}
    h1 {{
      margin: 0 0 0.6rem;
      font-size: clamp(1.75rem, 3.2vw, 2.5rem);
      line-height: 1.15;
      letter-spacing: -0.02em;
    }}
    .subtitle {{
      margin: 0;
      color: #c9d6d2;
      max-width: 68ch;
      font-size: 1rem;
    }}
    .stats-bar {{
      display: flex;
      flex-wrap: wrap;
      gap: 1.5rem;
      margin-top: 1.4rem;
      padding-top: 1.1rem;
      border-top: 1px solid rgba(255, 255, 255, 0.14);
      font-size: 0.9rem;
      color: #d8e4e0;
    }}
    .stats-bar strong {{
      color: #ffffff;
      font-size: 1.05rem;
    }}
    main {{
      padding: 1.75rem 1.25rem 3.5rem;
    }}
    .controls {{
      display: grid;
      grid-template-columns: minmax(220px, 1.8fr) repeat(3, minmax(150px, 1fr));
      gap: 0.75rem;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 0.9rem;
      box-shadow: var(--shadow);
      margin-bottom: 1.5rem;
    }}
    .controls input,
    .controls select {{
      width: 100%;
      padding: 0.65rem 0.75rem;
      border: 1px solid var(--border);
      border-radius: 8px;
      font-size: 0.92rem;
      color: var(--ink);
      background: #fbfcfc;
    }}
    .controls input:focus,
    .controls select:focus {{
      outline: 2px solid var(--accent);
      outline-offset: 1px;
    }}
    .result-meta {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 1rem;
      font-size: 0.9rem;
      color: var(--muted);
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(330px, 1fr));
      gap: 1.2rem;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 1.25rem;
      box-shadow: var(--shadow);
      display: flex;
      flex-direction: column;
      gap: 0.8rem;
      transition: transform 0.14s ease, box-shadow 0.14s ease;
    }}
    .card:hover {{
      transform: translateY(-2px);
      box-shadow: 0 8px 22px rgba(18, 33, 29, 0.08);
    }}
    .card-top {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 0.75rem;
    }}
    .badge {{
      display: inline-block;
      font-size: 0.72rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      background: var(--accent-soft);
      color: var(--accent);
      padding: 0.25rem 0.55rem;
      border-radius: 999px;
    }}
    .score {{
      flex-shrink: 0;
      background: var(--ink);
      color: #ffffff;
      font-weight: 700;
      font-size: 0.82rem;
      padding: 0.28rem 0.6rem;
      border-radius: 8px;
      white-space: nowrap;
    }}
    .card h2 {{
      margin: 0.2rem 0 0;
      font-size: 1.2rem;
      line-height: 1.25;
    }}
    .origin-line {{
      margin: 0;
      font-size: 0.85rem;
      color: var(--muted);
    }}
    .price-box {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 0.6rem;
      background: #f7f9f8;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 0.65rem 0.75rem;
      font-size: 0.83rem;
    }}
    .price-label {{
      display: block;
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
      font-weight: 600;
    }}
    .price-value {{
      font-weight: 700;
      color: var(--ink);
    }}
    .detail-block p {{
      margin: 0.25rem 0 0;
      font-size: 0.9rem;
      color: #263631;
    }}
    .detail-title {{
      font-size: 0.74rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
    }}
    .compliance {{
      background: var(--warn-bg);
      border: 1px solid var(--warn-border);
      color: var(--warn-ink);
      border-radius: 8px;
      padding: 0.55rem 0.7rem;
      font-size: 0.8rem;
    }}
    .card-actions {{
      margin-top: auto;
      padding-top: 0.5rem;
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
    }}
    .btn {{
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
    }}
    .btn-primary {{
      background: var(--accent);
      color: #ffffff;
      flex: 1 1 160px;
    }}
    .btn-primary:hover {{
      background: var(--accent-hover);
    }}
    .btn-secondary {{
      background: #ffffff;
      color: var(--ink);
      border-color: var(--border);
    }}
    .btn-secondary:hover {{
      background: #f2f5f4;
    }}
    .empty-state {{
      grid-column: 1 / -1;
      text-align: center;
      padding: 3rem 1rem;
      background: var(--surface);
      border: 1px dashed var(--border);
      border-radius: var(--radius);
      color: var(--muted);
    }}
    footer {{
      border-top: 1px solid var(--border);
      background: #eef2f0;
      padding: 1.75rem 1.25rem 2.25rem;
      font-size: 0.84rem;
      color: var(--muted);
    }}
    footer p {{
      margin: 0.35rem 0;
      max-width: 82ch;
    }}
    @media (max-width: 860px) {{
      .controls {{
        grid-template-columns: 1fr 1fr;
      }}
    }}
    @media (max-width: 520px) {{
      .controls {{
        grid-template-columns: 1fr;
      }}
      .price-box {{
        grid-template-columns: 1fr;
      }}
    }}
  </style>
</head>
<body>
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
  </header>

  <main class="wrap">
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
      <span>Prices are indicative at research date</span>
    </div>

    <section id="productGrid" class="grid" aria-live="polite"></section>
  </main>

  <footer>
    <div class="wrap">
      <p><strong>Affiliate Disclosure:</strong> Some outbound links on this site are affiliate links (including Amazon Associates Australia, Impact, and eBay Partner Network placeholders). If you purchase through these links, we may earn a small commission at no additional cost to you.</p>
      <p><strong>Import &amp; Compliance Note:</strong> Product availability, foreign-exchange equivalents, and Australian electrical/carrier compliance notes are for informational research only. Confirm AU plug type, voltage, RCM compliance, carrier bands, and applicable GST/customs thresholds before ordering or importing commercially.</p>
    </div>
  </footer>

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
          p.name,
          p.category,
          p.origin_region,
          p.overseas_source,
          p.demand_signal,
          p.au_gap_rationale,
          p.compliance_note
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
  </script>
</body>
</html>
"""


def main() -> int:
    if not PRODUCTS_FILE.exists():
        raise FileNotFoundError(f"Missing {PRODUCTS_FILE}")
    with PRODUCTS_FILE.open("r", encoding="utf-8") as f:
        products = json.load(f)

    DIST_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_HTML.write_text(render_page(products), encoding="utf-8")
    print(f"[OK] Built {OUTPUT_HTML} with {len(products)} products.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
