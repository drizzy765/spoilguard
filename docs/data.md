# Data

What we use, what we do not have, and how to talk about the gap. All counts and URLs below were checked against the downloaded files on 28 Nov 2026, as recorded in the trimmed plan. Do not invent additional datasets or statistics.

## Pitch framing for missing stock and spoilage volumes

WFP gives **prices**, not demand, inventory, or spoilage. There is no public dataset, in this file or that we found, of how many tomatoes a trader stocks or how many go bad.

That is why lenders ignore spoilage, and it is a strength in the pitch if you are honest: *spoilage is not measured in public data, which is exactly why it is missing from underwriting. SpoilGuard works with published loss rates today and can get sharper once traders log actual losses.*

**Do not** present assumed *s* or assumed volume as observations. The **headline metric** — the default-proxy rate — is computed from realized prices. Estimated kg spoiled (*Q* × *s*) **follows from the assumed rate *s* by construction** and is shown only as a sensitivity range, not as a measured impact.

## Datasets we use

Download into `data/raw/` and record the download date in the root README.

### 1. WFP Nigeria Food Prices (required)

- Dataset: https://data.humdata.org/dataset/wfp-food-prices-for-nigeria
- Prices CSV (verified, 11,128,392 bytes, 91,215 rows after skipping the unit row): https://data.humdata.org/dataset/42db041f-7aaf-4ab4-961f-2a12096861e7/resource/12b51155-0cd3-4806-9924-61ede4077591/download/wfp_food_prices_nga.csv
- Markets / coordinates CSV (verified, 5,349 bytes): https://data.humdata.org/dataset/42db041f-7aaf-4ab4-961f-2a12096861e7/resource/5329e772-0b74-4f65-8cc0-37a0915cc7e4/download/wfp_markets_nga.csv
- HDX package API (metadata): https://data.humdata.org/api/3/action/package_show?id=wfp-food-prices-for-nigeria
- Licence: Creative Commons Attribution for Intergovernmental Organisations (**CC BY-IGO**), from the HDX package metadata.
- Coverage: 2002-01-15 to 2026-11-15. Supports the price series, the market panel, and (with gaps) petrol.

**File facts (opened 28 Nov 2026):** 91,215 rows. Tomatoes: 2,063 rows historically. In the North-East, tomatoes and onions are consistently **0.5 KG, retail only**. There is **no wholesale** tomato or onion series.

**Pepper / chilli is not in this file.** The only nearby vegetable besides tomatoes and onions is spinach. Do not claim pepper coverage.

### 2. Open-Meteo Historical Weather (optional)

- Docs: https://open-meteo.com/en/docs
- Example verified 28 Nov 2026: https://archive-api.open-meteo.com/v1/archive?latitude=11.83&longitude=13.15&start_date=2020-01-01&end_date=2026-11-15&daily=temperature_2m_max,temperature_2m_mean,temperature_2m_min&timezone=Africa%2FLagos
- Licence: confirm the public-archive terms before the README (usually **non-commercial** on the free tier). Cache JSON/CSV in `data/raw/` so judges do not depend on a live API.
- Role: heat as a spoilage-risk or price-volatility feature **if** you later try LightGBM. **Not needed** for the seasonal-naive forecast that ships first.

### 3. Global Findex 2025 (context only, not a model feature)

- CSV (verified, 17,643,094 bytes, 8,577 × 438): https://thedocs.worldbank.org/en/doc/be6615202d1f08a25855c8ac2d615122-0050012025/related/GlobalFindexDatabase2025.csv
- Licence: not independently verified in the file header — check and cite the World Bank Findex terms.
- Nigeria 2024, `group == "all"`, read from this CSV on 28 Nov 2026:

| Column | Value | How to say it |
|---|---|---|
| `account_t_d` | 0.6326 | 63.3% account ownership |
| `borrow_any_t_d` | 0.7894 | 78.9% borrowed any money |
| `fin22a` | 0.0458 | **4.6%** borrowed from a bank or similar financial institution only. Do **not** call this 6.1% |
| `fin22a_22g` | 0.06115 | **6.1%** — column that matches the commonly cited “formal institution” figure. CSV has no label header. Codebook: union of `fin22a` (bank/similar) and `fin22g` (used a credit card). Confirm wording on a codebook page, then name the column on the slide |
| `fin22a_22a1_22g_d` | 0.09113 | **9.1%** — official definition: borrowed from a bank or similar financial institution, or used a credit card, or used a mobile money account in the past year |

**Pick one of 6.1% or 9.1%, name the column, and do not mix them.** See the pre-slide checklist in [`implementation_plan.md`](implementation_plan.md).

### Optional, not required for the prototype

- World Bank Real Time Prices, Nigeria (CC BY; partly ML-estimated; **no tomatoes**; petrol has the same 2023–25 gap): https://data.humdata.org/dataset/nigeria-real-time-prices

## Coverage counts (WFP, since January 2020)

North-East states present in the file: Adamawa, Borno, Gombe, Yobe. Tomato and onion observations since 2020 are almost entirely **Borno and Yobe**. Adamawa tomato markets since 2020: 6 markets, median 2.5 months — **drop Adamawa** from the model panel.

| Series (since Jan 2020) | Markets | ≥24 months | ≥36 months | ≥48 months | Market-months |
|---|---:|---:|---:|---:|---:|
| Tomatoes, Borno + Yobe + Adamawa | 49 | 27 | 17 | 12 | 1,478 |
| Onions, same | 50 | 30 | 18 | 13 | 1,548 |
| Both commodities, ≥24 months | 27 | — | — | — | — |

January 2020–November 2026 is 83 months. Only **1** tomato market reaches 80% completeness (Gujba / Buni Yadi, 70 months). Earlier raw check: **29% of tomato market-months moved more than 30% month-on-month** (median absolute move 13.7%, 90th percentile 53.8%). Some of that is real volatility; some may be noise or unit/aggregation artefacts. `priceflag` for tomatoes since 2020 in the NE: 882 aggregate, 572 actual, 24 actual+aggregate.

**Train** on all Borno/Yobe markets with ≥24 months (27 tomato, 30 onion). **Hold** the nine core markets for the live demo and the cleanest backtest charts.

**Exclude from the live backtest window:** Jakusko (ends Jun 2023), Damaturu Sunday Market (ends May 2022). Geidam, Yunusari, Yusufari, Nguru end March 2026 — usable in training, flag as truncated.

## The nine core markets

Tomato markets with ≥48 months since 2020 **and** a last observation after June 2026. These nine also have onions at similar depth.

| State | Market | Tomato months | Last obs | Lat, lon |
|---|---|---:|---|---|
| Yobe | Gujba (Buni Yadi) | 70 | 2026-11-15 | 11.29, 12.00 |
| Yobe | Potiskum | 65 | 2026-10-15 | 11.71, 11.08 |
| Yobe | Bade (Gashua) | 64 | 2026-11-15 | 12.87, 11.04 |
| Borno | Monday | 64 | 2026-11-15 | 11.83, 13.15 |
| Borno | Abba Gamaram | 63 | 2026-11-15 | 11.86, 13.15 |
| Borno | Custom | 63 | 2026-11-15 | 11.85, 13.17 |
| Borno | Budum | 62 | 2026-11-15 | 11.85, 13.16 |
| Borno | Tashan Bama | 59 | 2026-11-15 | 11.81, 13.18 |
| Borno | Baga Road | 58 | 2026-11-15 | 11.87, 13.12 |

Start the demo on **Gujba (Buni Yadi)** or **Potiskum**.

## Cleaning rules

Record every rule and every drop in `outputs/cleaning_log.md`.

1. Keep tomatoes and onions only, Borno and Yobe, retail, unit 0.5 kg.
2. Aggregate to a monthly median per market × commodity. Keep `priceflag`. Report actual vs aggregate counts; do not silently drop “aggregate” rows.
3. Winsorize or flag month-on-month moves above a threshold (start at 3× the market’s historical IQR, and review).
4. Forward-fill **at most one** missing month; longer gaps stay missing.
5. Do not interpolate the petrol gap (below) and call it observed data.

## Petrol gap

WFP petrol exists, but there is a **34-month gap from February 2023 through November 2025** (only January 2023, then December 2025 onward). The World Bank Real Time energy file has the same gap. Market-level petrol in the nine core markets is almost all December 2025–November 2026, except Potiskum (47 months).

Do **not** interpolate that gap and pretend it is observed. A NE/national petrol median is an *optional* feature only, with an explicit missingness flag, and only if it improves cross-validation. The seasonal-naive forecast that ships first does **not** need petrol or temperature.

## No Lagos perishable series

There is **no public Lagos tomato or onion series after January 2023**. Say this in the dashboard banner, the README and early in the pitch: method proven in the North-East; transferable to Lagos once a local price series is collected. Do not build a Lagos perishable forecast that pretends the public data exists.

## What is not in the data

- Trader **stock volumes** (how many kg or baskets bought).
- **Spoilage / expiry quantities** (how many kg thrown away).
- Wholesale costs or observed margins.
- Demand or sales tickets.
- Pepper / chilli prices.
- A complete petrol series for 2023–25.
- A current Lagos perishable price series.

Volume, *s*, *m* and *R* are therefore **parameters**. See the assumptions table.

## Assumptions table

Put this table in `docs/impact_assessment.md` and in the dashboard assumptions expander. Defaults below are from the plan.

| Parameter | Default | Notes |
|---|---|---|
| Gross margin *m* | **25%** | **Assumption, no cited source.** Cost = this month’s retail price × (1 − *m*). Sale price = next month’s retail (forecast at decision time, realized in the backtest). Also run **15% and 35%** on the sensitivity chart. Slider in the app. |
| Spoilage rate *s* | Mid of literature range, e.g. 20% | Literature range **13.4%**, **20%**, **38.3%**, **47%** (and a **45–60%** sector estimate). Slider. Kg spoiled uses this *s* by construction. |
| Cycle length | 1 month | The file is monthly; traders may restock daily or weekly. Say so. |
| Volume | User-set, kg per cycle | **Not in the data.** A labelled example profile in the UI is fine; do not call it a survey unless you actually collect one. |
| Repayment capacity *R* | User-set, ₦ | Compared with net loss to get the default proxy. |
| Risk limit *α* | 0.2 | SpoilGuard caps the limit so P(net loss > *R*) ≤ *α* under the forecast interval. |
| Flat-policy multiple *k* | Fixed, same every month | *L*_flat = *k* × trailing 3-month notional sales (price × volume). No spoilage, no forecast interval. **The plan does not fix a numeric *k*;** choose one, use it in both Python and TypeScript, and document it here. |

### Literature sources for *s* (not observations in the CSV)

- Sibomana, Workneh and Audain (2016), *Food Security*: estimated fresh-tomato supply-chain loss of **13.4% in Nigeria**. https://doi.org/10.1007/s12571-016-0562-1
- Bada, Suleiman, Mustapha, Sambo and Abdulaziz (2021), Kano State, 160 actors: mean post-harvest loss index **20.2% farm, 47% wholesale, 38.3% retail**. http://files.aiscience.org/journal/article/pdf/70210102.pdf
- CBI value-chain note: annual tomato loss in Nigeria **45–60%** of total production. Sector estimate, not a primary survey. https://www.cbi.eu/market-information/fresh-fruit-vegetables/vca-nigeria-ffv-2020
- Olayemi et al. (2010), often cited as **20% on-farm and 28% in-transit** tomato losses in Nigeria (via COMCEC / Affognon reviews). Pull a showable source if a judge asks.

### Other citable problem-size figures (context, not model inputs)

- **39,654,385 MSMEs** in Nigeria as of December 2020 (NBS/SMEDAN 2021). https://guardian.ng/business-services/over-39-65m-msmes-operate-in-nigeria-says-report/
- **Less than 5% of MSMEs have access to formal credit**, about 1% of banking-sector loans — World Bank PAD citing NBS/SMEDAN 2021: https://documents1.worldbank.org/curated/en/099120225145033827/pdf/BOSIB-52207a6e-c6db-4d03-876d-6527941d197e.pdf
