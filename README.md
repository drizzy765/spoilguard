# SpoilGuard Credit

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/[GITHUB_USER]/spoilguard/blob/main/notebooks/train_lgbm.ipynb)
<!-- Replace [GITHUB_USER]/spoilguard with the real repo path after pushing. -->

> **Names in this repo are placeholders.** When you create the GitHub repo, replace `Agoro Oluwatimilehin Drizzy`, `Abdussalam Oluwaseun Bamzz` and `Samson Oloyede` (and the live-link placeholders) in this README and in `docs/team_tasks.md`. `Agoro Oluwatimilehin Drizzy` is the model and data lead (Timi fills this name). `Abdussalam Oluwaseun Bamzz` owns the Next.js dashboard. `Samson Oloyede` owns docs, impact, pitch, video and social.

**10Alytics Global Hackathon 2026 · Finance track · SDG 12**

Credit limits and restock sizes for tomato and onion traders that price in spoilage and price swings, not just sales history.

**Target submission:** Sunday 29 Nov 2026, 3:00 PM WAT. **Feature freeze:** 1:00 PM WAT. **Hard deadline:** 10:00 PM WAT (portal locks).

## Who it is for

A microfinance or informal-trade loan officer underwriting a perishable-produce trader (and, in the demo, the trader seeing a recommended restock and limit).

## Geography (say this openly)

The method is trained and backtested on North-East Nigeria (Borno and Yobe), because that is where a public, current perishable price series exists. **There is no public Lagos tomato or onion series after January 2023.** Frame it as: *method proven here; transferable to Lagos or any market once a local price series is collected.*

## Headline metric

The result to lead with, in this README, the dashboard, the impact note and slides 9–10:

**Default-proxy rate:** the share of 2022–26 core-market months in which **net loss exceeds repayment capacity**, under SpoilGuard vs a flat sales-based credit policy. That is the number the realized price path can actually test.

Estimated kg spoiled (`Q × s`), and any naira “spoilage saving” derived from it, is **secondary and assumption-driven**. Use this wording in the README, the impact note, the dashboard and slides 9–10:

> The default-proxy rate is computed from realized prices. Estimated spoilage (kg or ₦) uses an assumed loss rate *s* and follows from that assumption by construction; we therefore report it only as a sensitivity range, not as a measured impact.

WFP gives **prices**, not demand, inventory or spoilage. The optimiser is a stylized trader simulation. Spoilage rates and the trader margin are parameters, not measurements in the file. There is no public dataset of how many tomatoes a trader stocks or how many go bad. That gap is part of the problem: lenders ignore spoilage because it is not observed. The tool works with published loss rates today and can get sharper if traders later log actual losses.

## Assumptions (defaults)

| Parameter | Default | Notes |
|---|---|---|
| Gross margin *m* | **25%** | **Assumption, no cited source.** Cost = this month’s retail price × (1 − *m*). Sale price = next month’s retail (forecast at decision time, realized in the backtest). Also run 15% and 35%. Slider in the app. |
| Spoilage rate *s* | Mid of literature range, e.g. 20% | Literature range 13.4%, 20%, 38.3%, 47% (and a 45–60% sector estimate). Slider. Kg spoiled uses this *s* by construction. |
| Cycle length | 1 month | The file is monthly; say so. |
| Volume | User-set, kg per cycle | Not in the data. |
| Repayment capacity *R* | User-set, ₦ | Compared with net loss to get the default proxy. |
| Risk limit *α* | 0.2 | SpoilGuard caps the limit so P(net loss > *R*) ≤ *α* under the forecast interval. |
| Flat-policy multiple *k* | Fixed, same every month | *L*_flat = *k* × trailing 3-month notional sales (price × volume). No spoilage, no forecast interval. Document the *k* you actually code; the plan does not fix a number. |

Do **not** set cost = this month’s retail and sale = next month’s retail. That mixes price changes into the margin.

## Data sources

Full coverage, licences, cleaning rules and what is *not* in the data: [`docs/data.md`](docs/data.md).

1. **WFP Nigeria Food Prices** (CC BY-IGO). 91,215 rows, 11,128,392 bytes, 2002-01-15 to 2026-11-15. [Dataset](https://data.humdata.org/dataset/wfp-food-prices-for-nigeria) · [prices CSV](https://data.humdata.org/dataset/42db041f-7aaf-4ab4-961f-2a12096861e7/resource/12b51155-0cd3-4806-9924-61ede4077591/download/wfp_food_prices_nga.csv) · [markets CSV](https://data.humdata.org/dataset/42db041f-7aaf-4ab4-961f-2a12096861e7/resource/5329e772-0b74-4f65-8cc0-37a0915cc7e4/download/wfp_markets_nga.csv). Record the download date in this README when you fetch it.
2. **Open-Meteo Historical Weather API** (optional; not needed for the seasonal-naive forecast that ships first). Confirm the public-archive licence (usually non-commercial) before citing it, and cache responses in `data/raw/` so judges do not depend on a live API. [Docs](https://open-meteo.com/en/docs).
3. **Global Findex 2025** (context for the credit gap, not a model feature). [CSV](https://thedocs.worldbank.org/en/doc/be6615202d1f08a25855c8ac2d615122-0050012025/related/GlobalFindexDatabase2025.csv). Licence: not verified in the file header — check and cite World Bank Findex terms. Pick **one** formal-borrowing figure and name the column (see the pre-slide checklist in [`docs/implementation_plan.md`](docs/implementation_plan.md)).

Pepper / chilli is **not** in the WFP file. Petrol has a 34-month gap from Feb 2023 through Nov 2025 — do not interpolate it and call it data.

## How it works (short)

Python in `src/` cleans the WFP panel, fits a seasonal-naive forecast with conformal 10/50/90 intervals (walk-forward from 2022), runs the backtest, and writes JSON to `web/public/data/`. The dashboard is a single Next.js page (TypeScript, Tailwind, shadcn/ui, Recharts) hosted on Vercel. The restock quantity *Q* and credit cap *L* are ported to `web/lib/optimizer.ts` and recompute in the browser when sliders move. There is no live Python server and no Streamlit app. LightGBM is optional and kept only if it beats the simple baselines.

Architecture and JSON contracts: [`docs/architecture_plan.md`](docs/architecture_plan.md). Build order and deadlines: [`docs/implementation_plan.md`](docs/implementation_plan.md). Roles: [`docs/team_tasks.md`](docs/team_tasks.md).

## Repository structure

```
spoilguard/
  README.md
  requirements.txt
  web/                      # Next.js dashboard
    app/page.tsx
    components/
    lib/optimizer.ts        # TS port of the newsvendor + credit cap
    public/data/*.json      # precomputed panel, forecasts, backtest grid
  src/
    clean.py
    features.py
    forecast.py             # seasonal-naive + conformal first; LightGBM only if it wins
    optimizer.py
    backtest.py
    export_json.py          # writes JSON into web/public/data/
  data/raw/                 # WFP CSVs, optional Open-Meteo cache, Findex extract
  data/processed/           # clean monthly panel
  notebooks/train_lgbm.ipynb  # heavy training on Colab (LightGBM, optional)
  models/                   # conformal residuals; LightGBM pickles only if kept
  outputs/
    backtest_metrics.csv
    cleaning_log.md
    figures/
  docs/
    implementation_plan.md
    architecture_plan.md
    data.md
    team_tasks.md
    impact_assessment.md    # formulas and assumptions; write during the build
    sources.md
  pitch/
    SpoilGuard_pitch.pdf    # exactly 12 slides, team name + members on the title
```

## Local setup

You need **Python 3.11+** and **Node 20+**. The dashboard laptop target is Windows with 8 GB RAM; keep models light.

### 1. Python pipeline

**bash (macOS / Linux):**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Place the WFP CSVs in data/raw/ (see docs/data.md) and record the download date here.
python src/clean.py
python src/forecast.py
python src/optimizer.py      # if run as a module; otherwise called from backtest
python src/backtest.py
python src/export_json.py    # writes web/public/data/*.json
```

**Windows PowerShell:**

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Place the WFP CSVs in data/raw/ (see docs/data.md) and record the download date here.
python src/clean.py
python src/forecast.py
python src/optimizer.py
python src/backtest.py
python src/export_json.py
```

If PowerShell blocks the activator, run `Set-ExecutionPolicy -Scope Process Bypass` for that session only, then activate again.

### 2. Next.js dashboard

**bash:**

```bash
cd web
npm install
npm run dev
```

**Windows PowerShell:**

```powershell
cd web
npm install
npm run dev
```

Open http://localhost:3000. The page reads precomputed JSON from `web/public/data/`. If those files are missing, run `export_json.py` first, or use the stub JSON agreed at the hour-1 handoff (see `docs/team_tasks.md`).

### 3. Regenerate the dashboard JSON

After any change to cleaning, the forecast, or the backtest:

```bash
# bash
source .venv/bin/activate
python src/clean.py && python src/forecast.py && python src/backtest.py && python src/export_json.py
```

```powershell
# PowerShell
.\.venv\Scripts\Activate.ps1
python src/clean.py; python src/forecast.py; python src/backtest.py; python src/export_json.py
```

Then refresh the Next.js app. Commit the updated files under `web/public/data/` so Vercel serves them. Also run the TypeScript/Python parity tests described in `docs/architecture_plan.md` after any optimiser change.

## Deploy to Vercel

The dashboard can be a static or default Next.js deploy because data is precomputed JSON. No Python server is required.

1. Push this repo to GitHub (public, as required for the hackathon).
2. In [Vercel](https://vercel.com), import the repo.
3. Set the **Root Directory** to `web`.
4. Framework preset: Next.js. Build command: `npm run build`. Output: default (`.next`). Node 20.
5. Deploy. Confirm `public/data/*.json` is present in the `web` tree that gets uploaded.
6. Paste the production URL into the links section below and into the GitHub README “how to run” section.

Alternatively, from `web/`: `npx vercel --prod` (after `npx vercel login`).

Keep the demo video under **10 MB** (hackathon rule).

## Team

| Role | Name | Owns |
|---|---|---|
| Model and data lead | `Agoro Oluwatimilehin Drizzy` | `src/clean.py`, forecast, optimiser, backtest, `export_json.py`, cleaning log |
| Frontend | `Abdussalam Oluwaseun Bamzz` | `web/` Next.js page, `web/lib/optimizer.ts`, Vercel deploy |
| Docs, impact, pitch | `Samson Oloyede` | impact note, sources, 12-slide PDF, demo video ≤ 10 MB, social posts |

See [`docs/team_tasks.md`](docs/team_tasks.md) for checklists, hours and handoffs.

## Links (replace before submission)

- Live demo (Vercel): `[LIVE_DEMO_URL]`
- Demo video (max 10 MB): `[DEMO_VIDEO_URL]`
- Pitch PDF (12 slides): `[PITCH_PDF_URL]`
- GitHub repo: `[GITHUB_REPO_URL]`

## What we are not building

No Pidgin voice intake, no portfolio or cluster engine, no Streamlit app, no live Python API unless a later re-backtest is truly needed (it is not for the demo). ColdMap (siting solar cold rooms) is a single scale-up slide, not a second product. Do not present a Lagos perishable forecast as if the public data existed.
