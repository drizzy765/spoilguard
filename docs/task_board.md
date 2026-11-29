# Task board — SpoilGuard Credit (hackathon day, Sun 29 Nov 2026)

Freeze 1:00 PM WAT · target submit 3:00 PM WAT · hard lock 10:00 PM WAT.
Pairing rule: **Samson Oloyede is currently inactive, so every issue assigned
to him is co-assigned to Drizzy or Bamzz**, who can carry it alone if needed.

| # | Issue | Owner | Pair / fallback | Block |
|---|---|---|---|---|
| 1 | Repo setup: push this skeleton, add collaborators, fetch WFP CSVs into `data/raw/`, record download date in README | Drizzy | — | — |
| 2 | `src/clean.py` + `outputs/cleaning_log.md` (~2 h) | Drizzy | Bamzz (data assist) | 1 |
| 3 | Hour-~1 stub JSON handoff (`web/public/data/` per `docs/architecture_plan.md`) | Drizzy | → Bamzz | 1 |
| 4 | `src/forecast.py`: seasonal-naive + conformal 10/50/90, walk-forward from 2022, MAE/coverage vs persistence | Drizzy | — | 2 |
| 5 | `src/optimizer.py` finalise + document numeric *k*, *V*, *R* | Drizzy | Bamzz (TS side) | 4 |
| 6 | `src/backtest.py` + sensitivity: default-proxy grid *s* × *m*, `outputs/backtest_metrics.csv`, figures | Drizzy | — | 4, 5 |
| 7 | `src/export_json.py`: replace stubs with real JSON, commit for Vercel | Drizzy | → Bamzz, Samson | 6 |
| 8 | Parity tests green (`python src/check_parity.py` + `npm test`) — release blocker | Drizzy | Bamzz | 5, 7 |
| 9 | Next.js scaffold + banner/controls/sliders (start from stub JSON, don't wait) | Bamzz | Drizzy fallback | 3 |
| 10 | Charts + tables: price band, *Q*/*L* vs flat, headline table, sensitivity chart + caveat, assumptions expander | Bamzz | Drizzy fallback | 7 |
| 11 | Early Vercel deploy (root `web`, Node 20), paste URL into README → Samson | Bamzz | — | 9 |
| 12 | `docs/impact_assessment.md` + `docs/sources.md` + pre-slide checklist | Samson | **Drizzy** (covers if Samson absent) | 6 |
| 13 | 12-slide pitch PDF, real names on title | Samson | **Bamzz** (covers if Samson absent) | 6, 11, 12 |
| 14 | Demo video ≤ 10 MB + README link placeholders | Samson | **Bamzz** (covers if Samson absent) | 11 |
| 15 | Fresh-machine run + portal upload by 3:00 PM WAT | Drizzy | all | 8, 10, 13, 14 |

Cut first if time slips: LightGBM, petrol/temperature, map polish, CSV export,
FastAPI. Protect: cleaning → simple forecast → optimiser → backtest → one
deployed page. Details per issue: `scripts/create_issues.sh`.
