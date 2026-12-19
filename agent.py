#!/usr/bin/env python3
"""
AU Product-Gap Radar Agent ($0-overhead Gemini API free-tier pipeline)

Evaluates candidate overseas consumer products for Australian market gaps,
deduplicates against local products.json, handles Gemini API free-tier rate
limits with exponential backoff, and saves structured product records plus
optional Markdown comparison cards.

Required environment variables for live API runs:
  GEMINI_API_KEY   - Free-tier key from Google AI Studio (https://aistudio.google.com/)

Optional environment variables:
  AFFILIATE_TAG    - Amazon Associates Australia tag (default: YOUR_AU_TAG-22)
  IMPACT_REF       - Impact / direct brand affiliate ID (default: YOUR_IMPACT_REF)
  EBAY_CAMPID      - eBay Partner Network campaign ID (default: YOUR_EBAY_CAMPID)
  GEMINI_MODEL     - Model name (default: gemini-2.5-flash)
  DRY_RUN          - Set to "1" to test pipeline without calling the API
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent
PRODUCTS_FILE = ROOT_DIR / "products.json"
CANDIDATES_FILE = ROOT_DIR / "candidates.json"
CARDS_MD_FILE = ROOT_DIR / "dist" / "latest_cards.md"

DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
AFFILIATE_TAG = os.environ.get("AFFILIATE_TAG", "YOUR_AU_TAG-22")
IMPACT_REF = os.environ.get("IMPACT_REF", "YOUR_IMPACT_REF")
EBAY_CAMPID = os.environ.get("EBAY_CAMPID", "YOUR_EBAY_CAMPID")

# Default seed candidates if candidates.json is absent.
# Replace or expand this list in candidates.json for weekly automated runs.
DEFAULT_CANDIDATES = [
    {
        "name": "Loftie Clock",
        "origin_region": "United States",
        "hint": "Screen-free minimalist wellness alarm clock trending in US interior design",
    },
    {
        "name": "Iwatani Yakimaru II (CB-SLG-2)",
        "origin_region": "Japan",
        "hint": "Smokeless indoor Japanese tabletop yakiniku grill popular on social media",
    },
]


def slugify(value: str) -> str:
    """Create a stable lowercase slug for deduplication."""
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "product"


def load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as exc:
        print(f"[WARN] Could not read {path.name}: {exc}", file=sys.stderr)
        return default


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def is_duplicate(candidate_name: str, existing_products: list[dict[str, Any]]) -> bool:
    """Check ID and normalized name overlap to prevent duplicate entries."""
    cand_slug = slugify(candidate_name)
    for item in existing_products:
        existing_id = slugify(str(item.get("id", "")))
        existing_name = slugify(str(item.get("name", "")))
        if cand_slug == existing_id or cand_slug == existing_name:
            return True
    return False


def call_gemini_api(prompt: str, api_key: str, model: str = DEFAULT_MODEL, max_retries: int = 3) -> str:
    """Call the Gemini REST API using only Python stdlib (no extra pip dependencies)."""
    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.2,
            "responseMimeType": "application/json",
        },
    }
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=body,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )

    for attempt in range(1, max_retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
                return raw["candidates"][0]["content"]["parts"][0]["text"]
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="ignore")
            if exc.code == 429 or 500 <= exc.code < 600:
                wait_seconds = min(30, 2**attempt * 2)
                print(
                    f"[INFO] Gemini API HTTP {exc.code} (attempt {attempt}/{max_retries}). "
                    f"Backing off {wait_seconds}s for free-tier rate limits...",
                    file=sys.stderr,
                )
                time.sleep(wait_seconds)
                continue
            raise RuntimeError(f"Gemini API HTTP {exc.code}: {err_body[:300]}") from exc
        except urllib.error.URLError as exc:
            if attempt < max_retries:
                time.sleep(2**attempt)
                continue
            raise RuntimeError(f"Network error calling Gemini API: {exc}") from exc

    raise RuntimeError("Exceeded maximum retries against Gemini API free tier.")


def build_evaluation_prompt(candidate: dict[str, Any]) -> str:
    return f"""You are an Australian product-gap market analyst. Evaluate this overseas consumer product for Australian market availability and affiliate publishing potential.

Candidate: {candidate.get("name")}
Origin region: {candidate.get("origin_region", "Unknown")}
Context hint: {candidate.get("hint", "")}

Return a single JSON object (no markdown fences) with these exact keys:
- "include": boolean (true only if it appears underserved in Australia with genuine demand)
- "name": string (clean canonical product name)
- "category": string (short category label)
- "origin_region": string
- "overseas_source": string (primary overseas retailer/marketplace)
- "overseas_price": string (verified retail price range with currency, or "Check retailer" if uncertain)
- "estimated_aud_base": string (approximate AUD equivalent note)
- "au_grey_market_price": string (typical AU import/reseller status or price)
- "demand_signal": string (1 concise factual sentence)
- "au_gap_rationale": string (1-2 concise sentences explaining why an AU gap exists)
- "source_url": string (official product URL or empty string if unknown; never invent URLs)
- "verification_url": string (empty string if unknown)
- "compliance_note": string (brief plug/voltage/RCM/customs/carrier note relevant to Australia)
- "gap_score": number (0.0 to 10.0)

Be conservative: do not invent fake review counts, exact prices, or fabricated URLs."""


def normalize_product(parsed: dict[str, Any]) -> dict[str, Any]:
    name = str(parsed.get("name", "")).strip()
    slug = slugify(name)
    query_encoded = name.replace(" ", "+")
    return {
        "id": slug,
        "name": name,
        "category": str(parsed.get("category", "General")).strip(),
        "origin_region": str(parsed.get("origin_region", "Overseas")).strip(),
        "overseas_source": str(parsed.get("overseas_source", "Overseas retailer")).strip(),
        "overseas_price": str(parsed.get("overseas_price", "Check retailer")).strip(),
        "estimated_aud_base": str(parsed.get("estimated_aud_base", "Varies with FX")).strip(),
        "au_grey_market_price": str(parsed.get("au_grey_market_price", "Limited local stock")).strip(),
        "demand_signal": str(parsed.get("demand_signal", "")).strip(),
        "au_gap_rationale": str(parsed.get("au_gap_rationale", "")).strip(),
        "source_url": str(parsed.get("source_url", "")).strip(),
        "verification_url": str(parsed.get("verification_url", "")).strip(),
        "affiliate_url_template": f"https://www.amazon.com.au/s?k={query_encoded}&tag={{AFFILIATE_TAG}}",
        "alt_affiliate_url_template": f"https://www.ebay.com.au/sch/i.html?_nkw={query_encoded}&mkcid=1&mkrid=705-53470-19255-0&campid={{EBAY_CAMPID}}",
        "compliance_note": str(parsed.get("compliance_note", "Verify AU plug, voltage, and GST/import duties.")).strip(),
        "gap_score": round(float(parsed.get("gap_score", 7.5)), 1),
        "date_added": date.today().isoformat(),
    }


def resolve_affiliate_url(template: str) -> str:
    return (
        template.replace("{AFFILIATE_TAG}", AFFILIATE_TAG)
        .replace("{IMPACT_REF}", IMPACT_REF)
        .replace("{EBAY_CAMPID}", EBAY_CAMPID)
    )


def write_markdown_cards(products: list[dict[str, Any]], output_path: Path) -> None:
    """Export clean Markdown comparison cards ready for newsletters or posts."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# AU Product-Gap Radar — Comparison Cards",
        "",
        f"_Updated: {date.today().isoformat()} · Affiliate disclosure: Links may earn a commission at no extra cost to you._",
        "",
    ]
    for p in products:
        aff_url = resolve_affiliate_url(p.get("affiliate_url_template", ""))
        lines.extend(
            [
                f"## {p['name']} ({p['gap_score']}/10)",
                f"- **Category:** {p['category']} | **Origin:** {p['origin_region']}",
                f"- **Overseas Price:** {p['overseas_price']} ({p['overseas_source']})",
                f"- **AU Status / Landed:** {p['au_grey_market_price']} ({p['estimated_aud_base']})",
                f"- **Demand Signal:** {p['demand_signal']}",
                f"- **AU Market Gap:** {p['au_gap_rationale']}",
                f"- **AU Import / Compliance Note:** {p['compliance_note']}",
                f"- **Check AU Availability:** {aff_url}",
                "",
            ]
        )
    output_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    products: list[dict[str, Any]] = load_json(PRODUCTS_FILE, [])
    candidates: list[dict[str, Any]] = load_json(CANDIDATES_FILE, DEFAULT_CANDIDATES)
    dry_run = os.environ.get("DRY_RUN", "0") == "1"
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()

    added_count = 0

    if dry_run or not api_key:
        mode_reason = "DRY_RUN=1" if dry_run else "GEMINI_API_KEY not set"
        print(f"[INFO] Running in offline mode ({mode_reason}). Keeping existing {len(products)} products.")
    else:
        for idx, candidate in enumerate(candidates):
            cand_name = str(candidate.get("name", "")).strip()
            if not cand_name:
                continue
            if is_duplicate(cand_name, products):
                print(f"[SKIP] Duplicate candidate: {cand_name}")
                continue

            print(f"[EVAL] Evaluating {cand_name} ({idx + 1}/{len(candidates)})...")
            try:
                raw_text = call_gemini_api(build_evaluation_prompt(candidate), api_key)
                cleaned = raw_text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                parsed = json.loads(cleaned)
                if parsed.get("include") is True:
                    new_product = normalize_product(parsed)
                    if not is_duplicate(new_product["name"], products):
                        products.append(new_product)
                        added_count += 1
                        print(f"[ADD] {new_product['name']} (gap score {new_product['gap_score']}/10)")
                else:
                    print(f"[DROP] {cand_name} did not meet AU market-gap criteria.")
            except Exception as exc:
                print(f"[ERROR] Failed evaluating {cand_name}: {exc}", file=sys.stderr)

            # Respect Gemini API free-tier requests-per-minute quota
            if idx < len(candidates) - 1:
                time.sleep(4)

    if added_count > 0:
        save_json(PRODUCTS_FILE, products)
        print(f"[SAVE] Added {added_count} new product(s) to {PRODUCTS_FILE.name}.")

    write_markdown_cards(products, CARDS_MD_FILE)
    print(f"[OK] Wrote {len(products)} comparison card(s) to {CARDS_MD_FILE.relative_to(ROOT_DIR)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
