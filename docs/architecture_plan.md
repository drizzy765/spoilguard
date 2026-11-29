# Architecture plan

SpoilGuard Credit · derived from the trimmed build plan. No live Python server and no Streamlit. The Python pipeline precomputes JSON; the browser runs the optimiser.

## System overview

```mermaid
flowchart LR
  subgraph sources["Public sources"]
    WFP["WFP Nigeria food prices CSV"]
    MKT["WFP markets CSV"]
    OM["Open-Meteo cache optional"]
  end

  subgraph py["Python pipeline src/"]
    clean["clean.py"]
    feat["features.py"]
    fc["forecast.py\nseasonal-naive + conformal"]
    optpy["optimizer.py"]
    bt["backtest.py"]
    exp["export_json.py"]
  end

  subgraph json["web/public/data/"]
    markets["markets.json"]
    panel["panel.json"]
    forecasts["forecasts.json"]
    backtest["backtest.json"]
    meta["meta.json"]
  end

  subgraph web["Next.js on Vercel"]
    page["app/page.tsx"]
    optts["lib/optimizer.ts"]
    ui["components: banner, controls,\nPriceChart, Recommendation,\nDefaultProxyTable, SensitivityChart"]
  end

  WFP --> clean
  MKT --> clean
  OM -.-> feat
  clean --> feat --> fc
  fc --> optpy --> bt --> exp
  exp --> markets
  exp --> panel
  exp --> forecasts
  exp --> backtest
  exp --> meta
  markets --> page
  panel --> page
  forecasts --> page
  backtest --> page
  meta --> page
  page --> optts
  page --> ui
  optts -.->|"parity fixtures"| optpy
```

LightGBM, if it later beats the baselines, replaces only the forecast artefact inside `forecasts.json`. It does not change the JSON shapes or the TypeScript optimiser.

## Python modules

| Module | Responsibility |
|---|---|
| `src/clean.py` | Load raw WFP, filter Borno/Yobe tomatoes and onions, monthly median, `priceflag` counts, outlier flags / winsorize, at most one month forward-filled, write `data/processed/panel.csv` and append to `outputs/cleaning_log.md` |
| `src/features.py` | Calendar month, lags, rolling IQR if needed later. Empty or pass-through is fine for seasonal-naive |
| `src/forecast.py` | Seasonal-naive (same month last year) + conformal 10/50/90, walk-forward 2022-01 to 2026-10, persistence baseline, MAE and coverage tables. LightGBM only after the full pipeline works, and only kept if it wins |
| `src/optimizer.py` | Source of truth for *Q*, *L*, *L*_flat and net loss. Same formulas as `web/lib/optimizer.ts` |
| `src/backtest.py` | For each core-market month *t*, apply both policies with information at *t*, realize *p_{t+1}*, write `outputs/backtest_metrics.csv` and figures |
| `src/export_json.py` | Write the files under `web/public/data/` listed below. Also write a small fixture file for parity tests |

## JSON the dashboard reads

These shapes are the **handoff contract**. `Agoro Oluwatimilehin Drizzy` should drop **stub** files with this schema at about hour 1 so `Abdussalam Oluwaseun Bamzz` can build against them. Example numbers below are **illustrative only**, not backtest results. Units: prices are naira per **0.5 kg** as in the WFP retail series unless `unit` says otherwise; convert consistently to ₦/kg in both Python and TS (document the choice in `meta.json` and the impact note).

### `web/public/data/meta.json`

```json
{
  "generated_at": "2026-11-29T00:00:00+01:00",
  "price_unit": "NGN_per_0.5kg",
  "forecast_model": "seasonal_naive_conformal",
  "geography_note": "Trained and backtested on Borno and Yobe. Method proven here; transferable to Lagos once a local price series is collected.",
  "headline_metric": "default_proxy_rate",
  "spoilage_caveat": "The default-proxy rate is computed from realized prices. Estimated spoilage (kg or naira) uses an assumed loss rate s and follows from that assumption by construction; we therefore report it only as a sensitivity range, not as a measured impact.",
  "assumptions": {
    "m_default": 0.25,
    "m_grid": [0.15, 0.25, 0.35],
    "s_grid": [0.134, 0.20, 0.383, 0.47],
    "alpha_default": 0.2,
    "k": null,
    "cycle": "month"
  },
  "k_note": "Set k to the fixed flat-policy multiple you actually code. The plan does not fix a number."
}
```

### `web/public/data/markets.json`

```json
{
  "markets": [
    {
      "id": "gujba_buni_yadi",
      "name": "Gujba (Buni Yadi)",
      "admin1": "Yobe",
      "latitude": 11.29,
      "longitude": 12.00,
      "tomato_months_since_2020": 70,
      "last_obs": "2026-11-15",
      "core": true
    }
  ]
}
```

Include all nine core markets (and any others you expose in the dropdown). Coordinates and month counts must match [`data.md`](data.md).

### `web/public/data/panel.json`

Cleaned monthly series used for the price-history chart and as *p_t* inputs to the optimiser.

```json
{
  "rows": [
    {
      "market_id": "gujba_buni_yadi",
      "commodity": "tomatoes",
      "date": "2026-10-15",
      "price": 200.0,
      "priceflag": "actual",
      "unit": "0.5 KG",
      "n_raw": 1,
      "filled": false,
      "outlier_flag": false
    }
  ]
}
```

`price` in the example is illustrative. `filled` is true only when that month was the single allowed forward-fill.

### `web/public/data/forecasts.json`

One record per market × commodity × month in the walk-forward window, produced with information available at *t* (no leakage).

```json
{
  "model": "seasonal_naive_conformal",
  "rows": [
    {
      "market_id": "gujba_buni_yadi",
      "commodity": "tomatoes",
      "date": "2026-10-15",
      "p_t": 200.0,
      "q10": 150.0,
      "q50": 190.0,
      "q90": 260.0,
      "realized_next": 210.0,
      "baseline_persist": 200.0,
      "baseline_seasonal": 180.0
    }
  ]
}
```

`q10` / `q50` / `q90` are the conformal predictive prices for *p_{t+1}*. `realized_next` may be null for the last month. Example numbers are illustrative.

### `web/public/data/backtest.json`

Precomputed headline grid for *s* ∈ {13.4%, 20%, 38.3%, 47%} and *m* ∈ {15%, 25%, 35%}, plus optional per-market detail. Volume *V*, *R*, *α* and *k* used for this table must be listed in `meta` (they are assumptions). If the dashboard lets the user change *V* or *R*, either (a) show the precomputed table as the official headline and recompute only *Q*/*L* live, which is enough for the demo, or (b) recompute the default-proxy in the browser from `forecasts.json` with the same TS functions — then still display the Python grid as the cited result. Prefer (a) plus a note: “Table is the official backtest at the documented *V*, *R*, *k*; sliders update the recommended *Q* and *L* for the selected month.”

```json
{
  "window": "2022-01 to 2026-10",
  "scope": "nine_core_markets",
  "parameters_used": {
    "volume_kg": null,
    "R": null,
    "alpha": 0.2,
    "k": null,
    "note": "Fill volume_kg, R and k with the values used in the official backtest. They are assumptions, not data."
  },
  "grid": [
    {
      "s": 0.20,
      "m": 0.25,
      "default_proxy_spoilguard": 0.0,
      "default_proxy_flat": 0.0,
      "n_months": 0,
      "kg_spoiled_spoilguard": 0.0,
      "kg_spoiled_flat": 0.0,
      "kg_spoiled_is_assumption_driven": true
    }
  ]
}
```

The `0.0` placeholders are schema stubs, not results. `kg_spoiled_*` is *Q* × *s* (or the sum over months) and **must** be labelled assumption-driven in the UI.

## Optimiser formulas (Python and TypeScript must match)

Let *p_t* be this month’s retail price, *m* the assumed gross margin, *s* the assumed spoilage rate, *V* the user volume (kg per cycle), *R* repayment capacity, *α* the risk limit, *k* the flat-policy multiple.

**Cost and realized (or scenario) net loss** — from the plan, write the formula you actually code in the impact note:

```
c = p_t * (1 - m)
net_loss(Q, p_sale) = max(0, Q * c - Q * (1 - s) * p_sale)
```

Do **not** set *c* = *p_t* and *p_sale* = *p_{t+1}* with no *m*. That was a bug in an earlier draft.

A month is a **default-proxy** month if `net_loss(Q, p_{t+1}) > R`.

**Forecast distribution for decisions at *t*.** Use the conformal 10/50/90 band as a three-point distribution unless you document a denser residual draw. A simple contract, to be used in both languages:

```
prices = [q10, q50, q90]
weights = [0.25, 0.50, 0.25]   // must be identical in Python and TS; document if you change it
P(net_loss > R) = sum(weights[i] for i where net_loss(Q, prices[i]) > R)
expected_profit(Q) = sum(weights[i] * (Q * (1 - s) * prices[i] - Q * c))
```

**SpoilGuard *Q* and *L*.** Newsvendor: choose *Q* ≥ 0 to maximise `expected_profit(Q)` subject to `P(net_loss(Q, p) > R) ≤ α`. In practice *Q* is linear in scale, so it is enough to search *Q* from 0 to a cap (for example 2 × *V*) on a shared grid (for example 1 kg steps, or a fixed number of steps). Then:

```
L = Q * c
```

*L* already respects the cap if *Q* was chosen under the constraint. If no *Q* > 0 satisfies the constraint, set *Q* = 0 and *L* = 0.

**Flat sales-based baseline.**

```
p_trail = mean(p_{t-2}, p_{t-1}, p_t)   // months that exist; document the fallback if fewer than 3
L_flat = k * p_trail * V
Q_flat = V
if Q_flat * c > L_flat:
    Q_flat = L_flat / c     // ration restock to the flat credit limit
```

The plan defines *L*_flat from trailing notional sales and does not itself define *Q*_flat. The rationing rule above is the shared contract so both policies can be backtested. Do not let the flat limit depend on *s*.

**Secondary kg spoiled** (sensitivity only): `kg_spoiled = Q * s`. This follows from *s* by construction.

**Sanity checks:** higher *s* or lower *m* should shrink SpoilGuard *Q* and *L*. *L*_flat should not move with *s*.

### TypeScript sketch (`web/lib/optimizer.ts`)

Port the Python functions 1:1. Suggested exports:

```ts
export type ForecastBand = { q10: number; q50: number; q90: number };
export type Decision = { Q: number; L: number };

export function cost(p_t: number, m: number): number;
export function netLoss(Q: number, p_t: number, p_sale: number, m: number, s: number): number;
export function spoilguardDecision(
  p_t: number, band: ForecastBand, m: number, s: number,
  V: number, R: number, alpha: number
): Decision;
export function flatDecision(
  p_t: number, pTrail: number, m: number, V: number, k: number
): Decision;
export function isDefaultProxy(netLossValue: number, R: number): boolean;
```

Weights, grid, trail-mean rule and rationing rule must be copied from Python comments or a tiny shared `optimizer_contract.md` so they cannot drift.

## Parity test

Add `src/parity_fixtures.json` (written by Python) and `web/lib/optimizer.test.ts` (or a small Node script). For at least these cases, TS and Python must agree to a tight tolerance (for example 1e-6 relative, or 0.01 ₦ / 0.01 kg):

1. A mid-grid case: *m* = 0.25, *s* = 0.20, *α* = 0.2, plus the official *V*, *R*, *k*.
2. High spoilage: *s* = 0.47, same *m*.
3. Low margin: *m* = 0.15, *s* = 0.20.
4. A case where the risk cap binds (P(loss > *R*) would exceed *α* at *Q* = *V*).
5. A case where realized *p_{t+1}* is high enough that net loss is 0.
6. Flat policy: *L*_flat unchanged when *s* changes; *Q*_flat rations if *V* × *c* > *L*_flat.

Run the test in CI or as `npm test` in `web/` plus a `python src/check_parity.py`. A failed parity test is a release blocker for the Vercel deploy.

## Dashboard component layout

One page, `web/app/page.tsx`. No second route, no portfolio view.

```
┌─────────────────────────────────────────────────────────────┐
│ Banner: trained on Borno & Yobe; transferable to Lagos      │
├──────────────┬──────────────────────────────────────────────┤
│ Controls     │ PriceChart (Recharts): history + 10/50/90    │
│ market       │                                              │
│ commodity    ├──────────────────────────────────────────────┤
│ s slider     │ Recommendation: Q, L, L_flat                 │
│ m slider     │ (live from optimizer.ts; m labelled          │
│   (default   │  “assumption, 25%”)                          │
│   25%,       ├──────────────────────────────────────────────┤
│   assumption)│ DefaultProxyTable: SpoilGuard vs flat        │
│ volume       │ across s and m — HEADLINE                    │
│ R            ├──────────────────────────────────────────────┤
│ α            │ SensitivityChart: kg spoiled range           │
│              │ caption = by-construction caveat             │
└──────────────┴──────────────────────────────────────────────┘
│ Assumptions expander (table from data.md)                   │
└─────────────────────────────────────────────────────────────┘
```

Suggested components: `GeoBanner`, `Controls`, `PriceChart`, `Recommendation`, `DefaultProxyTable`, `SensitivityChart`, `Assumptions`. Use shadcn/ui for controls and Tailwind for layout. Start the demo on Gujba (Buni Yadi) or Potiskum, tomatoes.

## Deployment

- Host: Vercel, root directory `web`, Node 20, `npm run build`.
- Data is static JSON in `web/public/data/`; no Python runtime on Vercel.
- Commit generated JSON so production matches the backtest you cite.
- Do not add FastAPI unless you later need live re-backtesting; it is not required for the demo.
- README must include the Vercel URL and how to rerun the pipeline and regenerate JSON.
- All hackathon deliverables must be publicly accessible.
