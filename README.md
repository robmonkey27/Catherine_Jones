# AU Product-Gap Radar — $0-Overhead Starter Kit

A ready-to-deploy automated niche affiliate & product-gap publishing pipeline designed for tracking trending overseas consumer products (US, Japan, UK, Europe) that are not yet widely available in Australia.

Everything runs on free tiers using Python's standard library (zero `pip install` dependencies, zero servers, zero hosting fees).

## What's Included

- `products.json` — Pre-populated with 6 verified, live-researched products underserved in Australia.
- `agent.py` — Evaluates new candidate products via the Gemini API free tier (`GEMINI_API_KEY`), deduplicates against `products.json`, handles rate limits with backoff, and writes Markdown comparison cards to `dist/latest_cards.md`.
- `build_site.py` — Compiles `products.json` into a fast, responsive static site at `dist/index.html` with search, category/region filtering, gap scores, AU compliance notes, and affiliate disclosure footer.
- `.github/workflows/auto_publish.yml` — Weekly GitHub Actions cron workflow (plus manual trigger) that runs the agent, rebuilds `dist/index.html`, commits any new products, and deploys to GitHub Pages for free.

## Quick Local Test

```bash
# 1. Build the static site from the pre-populated products.json
python3 build_site.py

# 2. (Optional) Test agent.py without calling the API
DRY_RUN=1 python3 agent.py
```

Open `dist/index.html` in any browser to verify.

## Go Live at $0 Cost (Step-by-Step)

### 1. Create a Free GitHub Repository & Enable Pages
1. Create a free account at [github.com](https://github.com) and create a new **public** repository (public repos get unlimited free GitHub Pages and generous free Actions minutes).
2. Upload all files from this folder (including `.github/workflows/auto_publish.yml`).
3. Go to **Settings → Pages → Build and deployment**, and set **Source** to **GitHub Actions**.

### 2. Add a Free Gemini API Key
1. Go to [Google AI Studio](https://aistudio.google.com/) and generate a free API key.
2. In your GitHub repo, go to **Settings → Secrets and variables → Actions → Secrets**.
3. Click **New repository secret**:
   - Name: `GEMINI_API_KEY`
   - Value: your API key from AI Studio

### 3. Configure Your Affiliate Tags (No Hardcoded Keys)
1. Sign up for your preferred free programs (for example: Amazon Associates Australia, Impact.com, or eBay Partner Network).
2. In your GitHub repo, go to **Settings → Secrets and variables → Actions → Variables**.
3. Add repository variables matching your tags:
   - `AFFILIATE_TAG` (e.g. `douglasau-22` for Amazon Associates Australia)
   - `IMPACT_REF` (your Impact / direct brand partner reference)
   - `EBAY_CAMPID` (your eBay Partner Network campaign ID)

If you leave them blank initially, the workflow uses safe placeholder values (`YOUR_AU_TAG-22`, etc.) so the site still builds cleanly.

### 4. Run Your First Automated Deploy
1. In GitHub, open the **Actions** tab.
2. Select **Auto-Publish AU Product-Gap Radar** → **Run workflow**.
3. Once green, your live site URL will appear under **Settings → Pages**. From then on, it runs automatically every week (Monday morning Adelaide time).

## Adding New Products to Evaluate

Create a `candidates.json` file in the root of your repo with any new products you spot:

```json
[
  {
    "name": "Loftie Clock",
    "origin_region": "United States",
    "hint": "Screen-free minimalist wellness alarm clock"
  }
]
```

`agent.py` automatically skips duplicates already listed in `products.json`.

## Compliance Note

Always verify Australian plug/voltage compatibility, RCM/SAA electrical safety rules (especially for mains-powered Japanese/US appliances), and 4G/VoLTE carrier bands before recommending or importing products commercially. Keep the affiliate disclosure footer visible to comply with Australian Consumer Law and affiliate program terms.
