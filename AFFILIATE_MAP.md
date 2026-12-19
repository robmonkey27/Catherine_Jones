# Affiliate Program Map — AU Product-Gap Radar (v3)

Live-researched affiliate and referral pathways for all 6 tracked products, grouped honestly by **accessibility for a brand-new Australian content site** ($0 upfront barrier).

> **Key takeaway:** Start with **eBay Partner Network (EPN)** for immediate Australian grey-market coverage across almost every product, then apply to **Awin** (covers Mudita & Lumie) and **ZenMarket** (covers Japanese imports like Quaderno & BALMUDA). Save **Amazon Associates Australia** for once your site has steady traffic and 10+ original pages.

| Product | Primary Accessible Route ($0 Barrier) | Direct Brand / Network Program | Typical Terms (Researched) | Approval Difficulty |
| :--- | :--- | :--- | :--- | :--- |
| **Hatch Restore 3** | **eBay Partner Network** (`ebay.com.au` active imports) | **Hatch Affiliate Program** (`hatch.co` / partner network) | ~7–8% commission, 30-day cookie (direct program) | **Easy (EPN)** / **Moderate (Hatch direct)** — US-focused, wants sleep/lifestyle content |
| **Daylight Computer DC-1** | **Direct Brand Application** (`daylightcomputer.com`) | **Daylight Computer Affiliate/Referral** (`buy.daylightcomputer.com/...`) | Commission not publicly posted; invite/application via FAQ | **Strict / Selective** — favors creators/reviewers; apply after publishing your comparison guide |
| **Mudita Kompakt** | **Awin Network** + eBay AU fallback | **Mudita (US)** on **Awin** (Merchant ID `121232`) | Varies by Awin tier; standard network payout | **Moderate (Awin)** — requires live site with original content & disclosure page |
| **BALMUDA MoonKettle (KPT02)** | **eBay Partner Network** (`ebay.com.au` active grey-market) | No official AU program; **BALMUDA USA Ambassador** (US-based creators). Alt: **ZenMarket** Japan proxy affiliate | EPN variable category rate; ZenMarket pays per shipped referral | **Easy (EPN)** / **Not AU-eligible (BALMUDA USA)** |
| **Fujitsu QUADERNO A4 (Gen.3C)** | **eBay Partner Network** (`ebay.com.au` JP imports) | No direct Fujitsu AU program (FMV Store is JP-only). Alt: **ZenMarket** Japan proxy affiliate | ZenMarket referral/affiliate credit & commission on JP proxy orders | **Easy (EPN)** / **Moderate (ZenMarket)** — favors Japan-buying guides/Reddit |
| **Lumie Bodyclock Glow 150** | **Awin Network** (`lumie.com`) + eBay AU fallback | **Lumie** on **Awin** (Merchant ID `120621`, FR/US/EU listings). Direct refer-a-friend is UK/FR/DE/US store credit only | ~3% commission, 30-day cookie (Awin) | **Moderate (Awin)** — clean editorial site required |

## Recommended Application Order (Lowest Friction First)

1. **eBay Partner Network (EPN)** — Apply right after deploying your live GitHub Pages URL. Immediately monetises grey-market listings for Hatch Restore 3, BALMUDA MoonKettle, Fujitsu QUADERNO, and Lumie. Paste your campaign ID into the `EBAY_CAMPID` GitHub repository variable.
2. **Awin** — Covers **Mudita** (`121232`) and **Lumie** (`120621`) inside one publisher account. Note: Awin may ask for a tiny refundable verification deposit depending on region; check current onboarding terms before registering.
3. **ZenMarket Affiliate Program** — Practical add-on for Japan-only products (**Fujitsu QUADERNO A4 Gen.3C** and Japanese **BALMUDA** hardware) alongside your buying guides.
4. **Impact / Direct Brand Programs** — Apply to **Hatch** and **Daylight Computer** once your comparison guides (`dist/guides/*.html`) are live and indexed.
5. **Amazon Associates Australia** — Best added later once your site has more pages/traffic, because Amazon enforces a strict **3 qualifying sales within 180 days** review window and requires exact disclosure wording (*"As an Amazon Associate I earn from qualifying purchases."* — already placed in the footer and `disclosure.html`).

## Placeholder Variables Used in `products.json`

- `{EBAY_CAMPID}` → eBay Partner Network Campaign ID
- `{AFFILIATE_TAG}` → Amazon Associates Australia Tracking Tag (e.g. `yournameau-22`)
- `{IMPACT_REF}` → Impact / Awin / Direct Brand Affiliate Reference ID
