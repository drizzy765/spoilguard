# Implementation plan

SpoilGuard Credit · 10Alytics Global Hackathon 2026 · Finance track · SDG 12.

This is the build order for a team of three, derived from the trimmed plan. It is also **solo-safe**: `Agoro Oluwatimilehin Drizzy` can start immediately and must not wait for the others. If teammates are available, they take the Next.js dashboard, docs and pitch as below.

## Deadlines (WAT — Lagos local time)

| Milestone | When |
|---|---|
| Feature freeze | **1:00 PM WAT, Sunday 29 Nov 2026** — no new features after this; leave time for the PDF, video and upload |
| **Target submission** | **3:00 PM WAT, Sunday 29 Nov 2026** |
| Hard lock | **10:00 PM WAT, Sunday 29 Nov 2026** — the portal locks; no late submissions. Do not treat this as the target |

## Core build (~11–12 hours) then docs and pitch

| Block | Owner (default) | Time | Done when |
|---|---|---|---|
| 1. `clean.py` + cleaning log | `Agoro Oluwatimilehin Drizzy` | ~2 h | `data/processed/panel.csv` and `outputs/cleaning_log.md` exist, with the coverage table and every drop logged |
| 2. Simple forecast | `Agoro Oluwatimilehin Drizzy` | ~2 h | Seasonal-naive + conformal 10/50/90, walk-forward from 2022, MAE/coverage vs persistence saved. No LightGBM in this block |
| 3. Optimiser, backtest, sensitivity | `Agoro Oluwatimilehin Drizzy` | ~4 h | Newsvendor with cost = *p_t* × (1 − *m*), cap on P(net loss > *R*), flat baseline, 2022–26 backtest on the nine core markets, `outputs/backtest_metrics.csv`, headline default-proxy chart and secondary *Q* × *s* chart |
| 4. Next.js dashboard + early Vercel deploy | `Abdussalam Oluwaseun Bamzz` (or `Agoro Oluwatimilehin Drizzy` if solo) | ~3–4 h | One page on Vercel: banner, controls, sliders, forecast band, *Q*/*L* vs flat *L*, headline table, both charts |
| Then: docs, 12-slide PDF, demo video | `Samson Oloyede` (or whoever is free) | after the core, before 3:00 PM WAT | `docs/impact_assessment.md`, sources, pitch PDF with names on the title, video ≤ 10 MB, pre-slide checklist complete |

**Handoff at about hour 1:** `Agoro Oluwatimilehin Drizzy` publishes a **stub JSON** contract in `web/public/data/` (schemas in [`architecture_plan.md`](architecture_plan.md)) so `Abdussalam Oluwaseun Bamzz` can build the page in parallel. Replace stubs with real exports as soon as `export_json.py` runs.

## Detailed sequence

### 1. `clean.py` and the cleaning log — about 2 hours

- Repo layout as in the root README. Copy the verified WFP files into `data/raw/` and record the download date.
- Filter Borno and Yobe, tomatoes and onions only. Monthly median retail price. Keep `priceflag`. Count actual vs aggregate; do not silently drop aggregate flags.
- Outlier rule: start by flagging or winsorizing month-on-month moves above 3× the market’s historical IQR, and review. Forward-fill at most one missing month; longer gaps stay missing.
- Train panel: all Borno/Yobe markets with ≥24 months (27 tomato, 30 onion). Hold the **nine core markets** for the demo and the cleanest backtest charts (see [`data.md`](data.md)). Exclude Jakusko (ends Jun 2023) and Damaturu Sunday Market (ends May 2022) from the live backtest window. Flag Geidam, Yunusari, Yusufari and Nguru as truncated (end March 2026). Drop Adamawa from the model panel (median 2.5 tomato months since 2020).
- Write `outputs/cleaning_log.md` with every rule, every drop, and the coverage table from `data.md`.
- Open-Meteo and petrol can wait; they are not required for the seasonal-naive model.
- By the end of this block (or sooner, ~hour 1): write stub JSON so frontend work can start.

### 2. Simple forecast — about 2 hours

- Seasonal-naive (same month last year) plus conformal 10/50/90 intervals.
- Walk-forward validation from 2022-01 through 2026-10. Also report persistence (last month) as a second baseline.
- Save predictions and a small MAE / 10–90 coverage table, overall and on the nine core markets.
- Do **not** start LightGBM in this block. Get the path to the optimiser ready, not a fancier model.

### 3. Optimiser, backtest and sensitivity chart — about 4 hours

- Implement the formulas in `src/optimizer.py` **and** port them to `web/lib/optimizer.ts`. Cost per kg = *p_t* × (1 − *m*). Prospective sale price from the forecast distribution of *p_{t+1}*. Spoiled stock at rate *s* is a loss. *Q* from the newsvendor. *L* is the naira needed to fund *Q*, then capped so P(net loss > *R*) ≤ *α*. Flat baseline: *L*_flat = *k* × trailing 3-month notional sales; same *k* every month; no spoilage; no forecast interval.
- Document the exact *k* and the exact net-loss formula you code (see architecture plan). If net profit is positive, treat loss as 0 for the default test.
- Backtest 2022–26 on the nine core markets, using only information available at *t*, then realize *p_{t+1}*.
- **Headline table:** default-proxy rate (share of months with net loss > *R*), SpoilGuard vs flat, at *m* = 25% and across *s* ∈ {13.4%, 20%, 38%, 47%}; also show *m* = 15% and 35%.
- **Secondary chart:** estimated kg spoiled (*Q* × *s*) and any ₦ difference vs the flat policy, as a range, with the by-construction caption.
- Sanity-check signs: higher *s* or lower *m* should shrink *Q* and *L* under SpoilGuard. The flat limit should not move with *s*.
- Export `outputs/backtest_metrics.csv` and run `src/export_json.py`. Run the TS/Python parity tests.
- Get this pipeline end to end on the **simple** forecast before any model upgrade.

### 4. Next.js dashboard, with an early deploy — about 3–4 hours

One page only (App Router, TypeScript, Tailwind, shadcn/ui, Recharts):

- North-East / transferable-to-Lagos banner
- Market and commodity controls
- Sliders for *s*, *m*, volume, *R* and *α* (*m* default 25%, labelled an assumption)
- Price history and 10/50/90 band
- Recommended *Q* and *L* vs the flat limit (live from `optimizer.ts`)
- Headline backtest table (precomputed grid)
- Both charts; the kg-spoiled panel must show the by-construction note
- Deploy to **Vercel as soon as the page runs**, not after the pitch
- CSV export is nice-to-have

### Then: docs, 12-slide PDF, demo video

- `docs/impact_assessment.md`: formulas, assumptions table including *m*, headline vs secondary wording.
- Sources, README links, pitch PDF (exactly 12 slides, team name and all members on the title).
- Screen-capture demo ≤ 10 MB.
- Run the **pre-slide checklist** below before any number goes on a slide.
- Fresh-machine run from the README. Submit by **3:00 PM WAT on 29 Nov 2026**.

**Optional, only after the pipeline works:** try LightGBM quantiles (q = 0.1, 0.5, 0.9), optionally with lags, rolling IQR, calendar month, market ID, Open-Meteo temperature, and petrol with a missingness flag for Feb 2023–Nov 2025 (no fake interpolation). **Keep LightGBM only if it beats seasonal-naive + conformal** on walk-forward MAE / pinball / interval coverage, overall and on the nine core markets. If it does not, say so and ship the simple model. If time is short, skip this. Teammates should not block on it.

## Cut-list if time slips

**Protect:** cleaning, the simple interval forecast, the optimiser, the default-proxy backtest, the sensitivity chart, and one deployed Next.js page.

**Cut first:** LightGBM, petrol, temperature, map polish, CSV export, a FastAPI backend (not needed for the demo).

## 3-minute demo script

1. Open the Vercel page. Read the banner: trained on Borno and Yobe; transferable to Lagos when local prices exist.
2. Pick **Gujba (Buni Yadi)** or **Potiskum**, and **Tomatoes**. Show the cleaned price history and the next-month 10/50/90 band (seasonal-naive + conformal, unless LightGBM earned its keep).
3. Set volume, repayment capacity, and margin *m* (default 25%, labelled an assumption). Move the spoilage slider from 13.4% to 47%. Watch recommended *Q* and *L* fall as spoilage rises, while the flat sales-based limit does not.
4. **Lead with the 2022–26 default-proxy rate**, SpoilGuard vs the flat policy. Then, as a secondary panel, the kg-spoiled sensitivity range, with the on-screen by-construction note.
5. Optional closer: switch to Onions, or move *m* between 15% and 35%.

## 12-slide outline (for `Samson Oloyede`)

1. Title, team names, Finance, SDG 12.
2. Problem, and why the demo is North-East.
3. MSME credit gap + **one** correctly labelled Findex formal-borrowing number; tomato-loss range (not one %).
4. After the checklist: quote what each competitor site underwrites on. Gap wording: “we did not find a live product that prices spoilage into the credit limit.”
5. Diagram: price interval → newsvendor restock (cost = retail × (1 − *m*)) → credit cap on P(net loss > repayment).
6. Data, coverage, Lagos gap, petrol gap. Open-Meteo only if used. Findex for context only.
7. Seasonal-naive + conformal, walk-forward from 2022, vs persistence. LightGBM only if it won. Cleaning in one sentence.
8. Demo screenshots: *Q*, *L* vs flat *L*, sliders for *s* and *m*.
9. **Headline backtest:** default-proxy rate, SpoilGuard vs flat, sensitivity across *s* and *m* = 15/25/35%. No single headline ₦.
10. Formulas. Observed (prices) vs assumed (*s*, *m*, volume, *R*). **Spoilage (kg or ₦) follows from the assumed rate *s* by construction** and is only a sensitivity range. The default-proxy rate is what judges should remember.
11. Scale-up only: ColdMap / solar cold rooms once credit is spoilage-aware. Not a second product.
12. Risks, transfer to Lagos, team, ask.

## Hard pre-slide checklist

**No number or competitor claim goes on a slide until all three are done.**

1. **Findex** (Nigeria 2024, `group == "all"`, values read from the downloaded Global Findex 2025 CSV on 28 Nov 2026). Use a figure that matches a **named column**. Never put 6.1% and 9.1% on the same slide as if they were the same indicator.
   - `fin22a_22g` = 0.06115 → **6.1%**. This is the column that matches the commonly cited “formal institution” figure. The CSV has no label header. From the Findex 2025 codebook, `fin22a` is bank/similar and `fin22g` is used a credit card, so this composite is the union of those two. Confirm that wording against a codebook page you can show, then name the column on the slide.
   - `fin22a_22a1_22g_d` = 0.09113 → **9.1%**. Official definition (indicator `fin22a.22a1.22g.d`): borrowed from a bank or similar financial institution, or used a credit card, or used a mobile money account in the past year.
   - `fin22a` = 0.0458 → **4.6%** borrowed from a bank or similar financial institution only. Do **not** call this the 6.1% figure.
   - Also in the file, for context only: `account_t_d` = 0.6326 → 63.3% account ownership; `borrow_any_t_d` = 0.7894 → 78.9% borrowed any money.
2. **Competitors.** Re-open each site and **quote** what they say they underwrite on (do not rely on an earlier web-search summary):
   - Zerne Trade Micro-Credit: https://capital.zernegroup.com/trade-micro-credit
   - Trade Lenda: https://www.tradelenda.com/
   - Moniepoint foodservice case study (PDF): search “What it takes to feed Nigeria every day”
   - XchangeBox Kidashi: https://www.xchangeboxcapital.com/products/kidashi
3. **Gap wording, verbatim:** “we did not find a live product that prices spoilage into the credit limit.” Do not write “no lender in Nigeria does this.”

Any ₦ in the deck must come from *this* team’s backtest with the assumptions table visible. Do not headline a spoilage-saving ₦.

## Judging reminder

Proposal, dataset, scripts, trained model (even if that model is seasonal-naive + conformal), Next.js dashboard, GitHub with a deployment README, impact assessment, single 12-slide PDF, demo video max 10 MB. Public links only. Weighting: problem 20, innovation 20, working prototype 20, impact and scalability 20, UX 10, pitch 10. Live final (if you reach it): 6 Dec, 10 minutes plus Q&A.
