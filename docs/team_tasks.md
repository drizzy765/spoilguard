# Team tasks

SpoilGuard Credit · team of three.

| Name | Role |
|---|---|
| Agoro Oluwatimilehin Drizzy | Model and data lead (ML engineer) |
| Abdussalam Oluwaseun Bamzz | Frontend / Next.js + data support (data engineer) |
| Samson Oloyede | Docs, impact, pitch, video, social (currently inactive — paired, see `task_board.md`) |

If a teammate is late or missing, the sequence is still solo-safe: `Agoro Oluwatimilehin Drizzy` starts immediately and can also take the dashboard or the pitch. Do not wait to start `clean.py`.

**Deadlines (Lagos, WAT):** feature freeze **1:00 PM**, target submit **3:00 PM**, hard lock **10:00 PM**, Sunday 29 Nov 2026.

## Who owns what

```mermaid
flowchart TB
  m1["Drizzy\nclean, forecast, optimizer.py,\nbacktest, export_json"]
  m2["Bamzz\nweb/, optimizer.ts, Vercel"]
  m3["Samson\nimpact note, sources,\n12-slide PDF, video, social"]
  stub["Hour ~1: stub JSON\nin web/public/data/"]
  real["Real JSON from export_json.py"]
  m1 --> stub --> m2
  m1 --> real --> m2
  real --> m3
  m2 --> m3
```

## Handoffs and dependencies

| When | From | To | Artefact |
|---|---|---|---|
| ~hour 1 (during or just after cleaning) | `Agoro Oluwatimilehin Drizzy` | `Abdussalam Oluwaseun Bamzz` | **Stub JSON** matching the schemas in [`architecture_plan.md`](architecture_plan.md), plus the list of nine core market ids. Frontend work starts here and does not wait for the forecast |
| After block 3 (~hour 8) | `Agoro Oluwatimilehin Drizzy` | `Abdussalam Oluwaseun Bamzz` | Real `web/public/data/*.json` from `export_json.py`, plus `src/parity_fixtures.json` |
| After block 3 | `Agoro Oluwatimilehin Drizzy` | `Samson Oloyede` | `outputs/backtest_metrics.csv`, figures, MAE/coverage table, cleaning log, documented *k* / *V* / *R* |
| Early, in parallel | `Samson Oloyede` | — | Sources, assumptions table, title slide with **real names**, pre-slide checklist started (competitors can be done before backtest numbers exist) |
| After Vercel URL exists | `Abdussalam Oluwaseun Bamzz` | `Samson Oloyede` | `[LIVE_DEMO_URL]` for the pitch and video |
| After optimiser changes | `Agoro Oluwatimilehin Drizzy` + `Abdussalam Oluwaseun Bamzz` | — | Parity tests green before a production deploy |

Dependencies: `Abdussalam Oluwaseun Bamzz` depends on stub JSON, not on LightGBM. `Samson Oloyede` may draft slides 1–8 and the checklist without numbers; slides 9–10 wait for the backtest and the checklist. Nobody blocks on LightGBM.

---

## `Agoro Oluwatimilehin Drizzy` — model and data lead (~8 hours core)

**Owns:** `data/raw/`, `data/processed/`, `src/clean.py`, `src/features.py`, `src/forecast.py`, `src/optimizer.py`, `src/backtest.py`, `src/export_json.py`, `outputs/`, `models/`.

### Checklist

- [ ] Create repo layout; copy verified WFP CSVs into `data/raw/`; record download date in the README.
- [ ] **Hour ~1:** write stub `markets.json`, `panel.json`, `forecasts.json`, `backtest.json`, `meta.json` under `web/public/data/` and message `Abdussalam Oluwaseun Bamzz`.
- [ ] `clean.py` (~2 h): Borno/Yobe, tomatoes and onions, monthly median, `priceflag` counts, outlier rule, at most one forward-fill. Coverage table in `outputs/cleaning_log.md`. Nine core markets held out for the demo/backtest charts. Drop Adamawa. Exclude Jakusko and Damaturu Sunday Market from the live backtest window.
- [ ] Simple forecast (~2 h): seasonal-naive + conformal 10/50/90, walk-forward 2022-01 to 2026-10, vs persistence. MAE and coverage saved. **No LightGBM in this block.**
- [ ] Optimiser + backtest (~4 h): cost = *p_t* × (1 − *m*); cap P(net loss > *R*) ≤ *α*; flat *L*_flat = *k* × trailing sales. Document numeric *k*, *V* and *R* used in the official grid. Headline default-proxy table across *s* ∈ {13.4%, 20%, 38.3%, 47%} and *m* ∈ {15%, 25%, 35%}. Secondary *Q* × *s* chart with the by-construction caption. Sanity-check signs (higher *s* or lower *m* shrinks SpoilGuard *Q* and *L*; flat *L* does not move with *s*).
- [ ] `export_json.py` replaces stubs with real files.
- [ ] Parity fixtures for `web/lib/optimizer.ts`; tests pass.
- [ ] Optional, only if the pipeline already works and time remains: LightGBM quantiles. Keep only if they beat the simple baselines. Tell the others if you keep or drop them.
- [ ] Do not interpolate the Feb 2023–Nov 2025 petrol gap. Do not add Lagos perishable forecasts.

### Definition of done

`data/processed/panel.csv`, `outputs/cleaning_log.md`, `outputs/backtest_metrics.csv`, figures, real JSON in `web/public/data/`, parity tests green, and a short note of *k* / *V* / *R* / model name for the impact write-up.

---

## `Abdussalam Oluwaseun Bamzz` — frontend / Next.js (~3–4 hours after stub JSON)

**Owns:** `web/` (App Router, TypeScript, Tailwind, shadcn/ui, Recharts), `web/lib/optimizer.ts`, Vercel deploy.

### Checklist

- [ ] Scaffold Next.js in `web/` as soon as stub JSON exists (hour ~1). Do not wait for real forecasts.
- [ ] One page only. Banner: trained on Borno and Yobe; transferable to Lagos when local prices exist.
- [ ] Controls: nine core markets, tomatoes/onions, sliders for *s*, *m* (default 25%, labelled an assumption), volume, *R*, *α*. Default market: Gujba (Buni Yadi) or Potiskum, tomatoes.
- [ ] Port optimiser formulas from `src/optimizer.py` into `web/lib/optimizer.ts` (see [`architecture_plan.md`](architecture_plan.md)). Live *Q* and *L* vs *L*_flat when sliders move.
- [ ] Price history + 10/50/90 Recharts band.
- [ ] Headline default-proxy table from precomputed `backtest.json`.
- [ ] Secondary kg-spoiled sensitivity chart with the on-screen caveat: spoilage follows from assumed *s* by construction.
- [ ] Assumptions expander (table from [`data.md`](data.md)).
- [ ] Parity tests against Python fixtures — **blocker** for production.
- [ ] **Early Vercel deploy** as soon as the page runs, not after the pitch. Root directory `web`, Node 20. Paste `[LIVE_DEMO_URL]` into the README and send it to `Samson Oloyede`.
- [ ] No Streamlit, no second page, no portfolio view, no FastAPI unless later agreed (not needed for the demo).
- [ ] CSV export is nice-to-have; cut it if time slips.

### Definition of done

A public Vercel URL that loads the banner, sliders, forecast chart, live *Q*/*L*, headline table and sensitivity chart from committed JSON; parity tests passing; README deploy steps still accurate.

---

## `Samson Oloyede` — docs, impact, pitch, video, social

**Owns:** `docs/impact_assessment.md`, `docs/sources.md`, `pitch/SpoilGuard_pitch.pdf` (exactly 12 slides), demo video ≤ 10 MB, social posts (sharing counts toward assessment), README link placeholders.

### Checklist

- [ ] Fill team names on the title slide and in the README as soon as Cursor has the real names. Do not leave placeholders in the submitted PDF.
- [ ] Draft slides 1–8 and 11–12 from [`implementation_plan.md`](implementation_plan.md) while the model runs. Leave 9–10 blank until numbers exist.
- [ ] **Hard pre-slide checklist — before any number or competitor claim goes on a slide:**
  - [ ] Findex: pick **one** of `fin22a_22g` = **6.1%** or `fin22a_22a1_22g_d` = **9.1%**; name the column; never treat them as the same indicator; never label `fin22a` (**4.6%**) as 6.1%. Confirm `fin22a_22g` wording against a codebook page you can show.
  - [ ] Re-open and **quote** Zerne, Trade Lenda, Moniepoint and Kidashi (URLs in the implementation plan).
  - [ ] Gap wording, verbatim: “we did not find a live product that prices spoilage into the credit limit.”
- [ ] `docs/impact_assessment.md`: formulas actually coded, assumptions table including *m* = 25% (assumption, no cited source), *s* range, volume, *R*, *α*, *k*. State that kg spoiled follows from *s* by construction. Lead with the default-proxy rate.
- [ ] `docs/sources.md` and licence lines (WFP CC BY-IGO; Open-Meteo only if used, after confirming terms; Findex terms).
- [ ] Slides 9–10 use only backtest numbers from `outputs/backtest_metrics.csv`, with the assumptions table visible. No single headline ₦. No spoilage-saving ₦ as the lead result.
- [ ] Record a 3-minute screen-capture of the Vercel demo (script in the implementation plan), **max 10 MB**.
- [ ] Replace `[LIVE_DEMO_URL]`, `[DEMO_VIDEO_URL]`, `[PITCH_PDF_URL]`, `[GITHUB_REPO_URL]` in the README.
- [ ] Social posts if the team wants the sharing mark.
- [ ] Do not invent stats. Do not collapse the tomato-loss literature to one percentage.

### Definition of done

Public 12-slide PDF with real names on the title, impact note, sources, video ≤ 10 MB, README links filled, pre-slide checklist complete.

---

## Shared definition of done (the repo)

- Public GitHub repo with this README (how to run the Python pipeline and the Next.js app on Windows PowerShell and bash; how to regenerate JSON; Vercel URL).
- Dataset in `data/` (or a clearly documented download), cleaning log, scripts, and a trained model artefact (seasonal-naive + conformal is enough).
- Next.js dashboard deployed.
- Impact assessment, 12-slide pitch PDF, demo video max 10 MB.
- All links publicly accessible.

## Submission checklist (all three, before 3:00 PM WAT on 29 Nov 2026)

Feature freeze at **1:00 PM WAT**. Hard lock at **10:00 PM WAT** — do not aim for it.

- [ ] Fresh-machine run from the README (Python export + `npm run build` or a clean load of the Vercel URL).
- [ ] Public repo, deployment README, dataset, scripts, model files, dashboard, impact note, pitch PDF with **team name and all members on the title**, video ≤ 10 MB.
- [ ] Banner and early slides state: North-East method, transferable to Lagos; no public Lagos perishable series after January 2023.
- [ ] Headline on the app and on slides 9–10 is the **default-proxy rate**, SpoilGuard vs flat.
- [ ] Spoilage kg/₦ shown only as a sensitivity range, with the by-construction sentence visible.
- [ ] Pre-slide checklist done (Findex columns, competitor quotes, gap wording).
- [ ] Parity tests passing; official *k*, *V*, *R* documented.
- [ ] No Streamlit, no invented Lagos series, no interpolated petrol gap presented as data, no pepper claim.
- [ ] README placeholders for names and URLs replaced.
- [ ] Uploaded to the hackathon portal **by 3:00 PM WAT**.
