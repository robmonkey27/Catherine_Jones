# AU Product-Gap Radar — $0-Overhead Starter Kit (v2, Affiliate-Review Ready)

A ready-to-deploy automated niche affiliate & product-gap publishing pipeline designed for tracking trending overseas consumer products (US, Japan, UK, Europe) that are not yet widely available in Australia.

Everything runs on free tiers using Python's standard library (zero `pip install` dependencies, zero servers, zero hosting fees).

## What's Included

- `products.json` — Pre-populated with 6 verified, live-researched products underserved in Australia.
- `agent.py` — Evaluates new candidate products via the Gemini API free tier (`GEMINI_API_KEY`), deduplicates against `products.json`, handles rate limits with backoff, and writes Markdown comparison cards to `dist/latest_cards.md`.
- `build_site.py` — Generates a complete, affiliate-review-ready static site in `dist/`:
  - `dist/index.html` (interactive directory with search, category/region filtering, sorting, gap scores, compliance notes)
  - `dist/about.html` (mission, evaluation criteria, editorial independence)
  - `dist/disclosure.html` (Amazon Associates Australia, eBay Partner Network, Impact, and direct brand disclosures)
  - `dist/privacy.html` (plain-language static-site privacy policy)
  - `dist/contact.html` (uses `CONTACT_EMAIL` env var)
  - `dist/robots.txt` and `dist/sitemap.xml` (using `SITE_URL` env var)
  - Open Graph (`og:title`, `og:description`, `og:type`, `og:url`) and meta description tags on every page
- `.github/workflows/auto_publish.yml` — Weekly GitHub Actions cron workflow (plus manual trigger) that runs `agent.py`, rebuilds `dist/`, commits any new products, and deploys to GitHub Pages for free.

## Quick Local Test

```bash
# Test agent.py without calling the API
DRY_RUN=1 python3 agent.py

# Build all 5 HTML pages, robots.txt, and sitemap.xml
python3 build_site.py
```

Open `dist/index.html` in a browser and click through **About**, **Disclosure**, **Privacy**, and **Contact**.

## Complete Walkthrough: GitHub Repo & Going Live ($0 Cost)

### (a) Create or Update Your GitHub Repository

**Option 1 — First-time setup (Web UI):**
1. Sign in to [github.com](https://github.com) and click **New repository**.
2. Name it `au-product-gap-radar`, choose **Public** (free unlimited GitHub Pages & generous Actions minutes), and leave it empty.
3. Click **uploading an existing file** and drag in `agent.py`, `build_site.py`, `products.json`, and `README.md`, then click **Commit changes**.
4. Click **Add file → Create new file**, type `.github/workflows/auto_publish.yml` as the path, paste the contents of `.github/workflows/auto_publish.yml`, and commit. *(GitHub's drag-and-drop uploader can skip hidden `.github` folders, so creating that path manually ensures it lands in the exact right place.)*

**Option 2 — Updating an existing repo (Web UI):**
1. Open your existing repo on GitHub.
2. Upload the updated `build_site.py` and `README.md` via **Add file → Upload files** (overwrite existing files) and commit.
3. Open `.github/workflows/auto_publish.yml`, click the pencil (**Edit**) icon, replace its contents with the updated v2 file, and commit.

**Option 3 — Using Git on your computer:**
```bash
git clone https://github.com/YOUR-USERNAME/au-product-gap-radar.git
cd au-product-gap-radar
# Copy all unzipped v2 files into this folder (including .github/workflows/auto_publish.yml)
git add .
git commit -m "feat: add compliance pages, SEO tags, sitemap, and v2 workflow"
git push origin main
```

### (b) Enable GitHub Pages (Source: GitHub Actions)
1. In your repository, go to **Settings → Pages**.
2. Under **Build and deployment → Source**, choose **GitHub Actions**.
3. Save (no branch selection is needed—the workflow uploads `dist/` automatically).

### (c) Configure Secrets & Variables (No Hardcoded Keys)
Go to **Settings → Secrets and variables → Actions**:

**1. Secrets tab → New repository secret:**
- `GEMINI_API_KEY`: Your free-tier API key from [Google AI Studio](https://aistudio.google.com/).

**2. Variables tab → New repository variable:**
- `SITE_URL`: Your live GitHub Pages URL **without a trailing slash** (e.g., `https://YOUR-USERNAME.github.io/au-product-gap-radar`). Used for canonical tags, `og:url`, `robots.txt`, and `sitemap.xml`.
- `CONTACT_EMAIL`: The real email address to display on `contact.html` and `privacy.html` (if left unset, safely defaults to `hello@example.com`).
- `AFFILIATE_TAG`: Amazon Associates Australia tag (e.g., `yournameau-22`).
- `IMPACT_REF`: Your Impact / direct brand partner reference.
- `EBAY_CAMPID`: Your eBay Partner Network campaign ID.

*(Safe placeholders remain in place until you fill in your approved tags, so the site builds cleanly right away.)*

### (d) Run the Workflow Manually & Verify Live URL
1. Click the **Actions** tab in your GitHub repo.
2. Select **Auto-Publish AU Product-Gap Radar** on the left.
3. Click **Run workflow → Run workflow**.
4. Wait ~1 minute for the job to turn green.
5. Open your live site URL shown under **Settings → Pages** (and verify `/about.html`, `/disclosure.html`, `/privacy.html`, `/contact.html`, `/robots.txt`, and `/sitemap.xml` all load cleanly).
6. Future updates run automatically every week (Monday morning Adelaide time).

### (e) Submitting Your Live URL to Affiliate Programs
Before applying, double-check that `CONTACT_EMAIL` is set to a real inbox and `SITE_URL` matches your live Pages URL.

1. **Start with easier first approvals (recommended):**
   - **eBay Partner Network (EPN):** Usually fast to approve once you have a clean live niche site with clear navigation, original research notes, and a visible disclosure page. Works well for AU grey-market comparisons (`BALMUDA`, `Fujitsu QUADERNO`, `Hatch`).
   - **Impact.com:** Apply to the network first, then apply individually to relevant direct-to-consumer tech, sleep, and design brands.
2. **Apply to stricter programs once live and growing:**
   - **Amazon Associates Australia:** Requires a live, publicly accessible site with original content (typically 10+ well-structured entries helps), zero broken links, and a clear privacy policy & disclosure page. After initial sign-up, Amazon grants a temporary window requiring **3 qualifying sales within 180 days** for full review—keep the exact statement *"As an Amazon Associate I earn from qualifying purchases."* visible (already included on `disclosure.html` and the footer).
3. **Update your tags:** Once approved, paste each ID into **Settings → Secrets and variables → Actions → Variables** and re-run the workflow manually to update every button site-wide.

## Adding New Products to Evaluate

Create a `candidates.json` file in the root of your repo:

```json
[
  {
    "name": "Loftie Clock",
    "origin_region": "United States",
    "hint": "Screen-free minimalist wellness alarm clock"
  }
]
```

`agent.py` skips duplicates already present in `products.json`.

## Compliance Reminder

Always verify Australian plug/voltage compatibility, RCM/SAA electrical safety rules (especially for mains-powered Japanese/US appliances), and 4G/VoLTE carrier bands before recommending or importing products commercially. Keep the affiliate disclosure footer and `disclosure.html` intact to comply with Australian Consumer Law and affiliate program terms.
