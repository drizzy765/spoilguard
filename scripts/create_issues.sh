#!/usr/bin/env bash
# Create GitHub issues after the repo is pushed and collaborators are added.
# Usage: ./scripts/create_issues.sh   (requires `gh auth login`)
# Assignees use GitHub usernames — replace DRIZZY, BAMZZ, SAMSON below.
set -euo pipefail

DRIZZY="${DRIZZY:-DRIZZY_USERNAME}"
BAMZZ="${BAMZZ:-BAMZZ_USERNAME}"
SAMSON="${SAMSON:-SAMSON_USERNAME}"

mk() { # mk <title> <assigneesCSV> <labelCSV> <body>
  gh issue create --title "$1" --assignee "$2" --label "$3" --body "$4"
}

mk "Repo setup + fetch WFP data" "$DRIZZY" "setup" \
"Push skeleton, add collaborators, copy WFP CSVs into data/raw/, record download date in README."

mk "clean.py + cleaning log (~2h)" "$DRIZZY,$BAMZZ" "data" \
"Owner Drizzy, Bamzz assists. Borno/Yobe tomatoes+onions, monthly median, priceflag counts, 3xIQR outlier rule, max one forward-fill. Drop Adamawa; exclude Jakusko + Damaturu Sunday Market from live backtest. Write data/processed/panel.csv + outputs/cleaning_log.md."

mk "Hour-1 stub JSON handoff" "$DRIZZY" "data,frontend" \
"Schemas in docs/architecture_plan.md. Write stub markets/panel/forecasts/backtest/meta.json under web/public/data/ and notify Bamzz. Frontend starts here."

mk "Seasonal-naive + conformal forecast (~2h)" "$DRIZZY" "model" \
"Same-month-last-year + 10/50/90, walk-forward 2022-01→2026-10, vs persistence. Save MAE/coverage overall + nine core markets. No LightGBM in this block."

mk "Optimiser final + document k, V, R" "$DRIZZY,$BAMZZ" "model" \
"Source of truth src/optimizer.py; Bamzz mirrors in web/lib/optimizer.ts. Document the exact numeric k, V, R of the official grid."

mk "Backtest + sensitivity (~4h with optimiser)" "$DRIZZY" "model" \
"2022–26 nine core markets, info-at-t only. Headline default-proxy grid s×m; secondary Q*s chart with by-construction caption. Sanity signs: higher s / lower m shrinks SpoilGuard Q,L; flat L invariant in s. Write outputs/backtest_metrics.csv + figures."

mk "export_json.py — real dashboard JSON" "$DRIZZY" "data" \
"Replace stubs with real exports + src/parity_fixtures.json. Commit JSON so Vercel serves it."

mk "Parity tests green (release blocker)" "$DRIZZY,$BAMZZ" "qa" \
"python src/check_parity.py + npm test in web/. Six cases in docs/architecture_plan.md. No prod deploy while red."

mk "Next.js scaffold + banner/controls/sliders" "$BAMZZ" "frontend" \
"Start from stub JSON (hour ~1), do not wait for real forecasts. One page; banner Borno&Yobe→transferable; default Gujba/Potiskum tomatoes; m default 25% labelled assumption. Drizzy is fallback."

mk "Charts + headline table + assumptions" "$BAMZZ" "frontend" \
"Price history + 10/50/90 band; live Q/L vs L_flat; headline default-proxy table; sensitivity chart with caveat; assumptions expander."

mk "Early Vercel deploy" "$BAMZZ" "frontend,deploy" \
"Root web, Node 20, npm run build. Deploy as soon as the page runs. Paste URL into README and send to Samson."

mk "Impact note + sources + pre-slide checklist [Samson paired with Drizzy]" "$SAMSON,$DRIZZY" "docs" \
"Owner Samson; Drizzy covers while Samson is inactive. Findex: pick ONE of 6.1% (fin22a_22g) or 9.1% (fin22a_22a1_22g_d), name the column. Competitor quotes + verbatim gap wording per docs/implementation_plan.md."

mk "12-slide pitch PDF [Samson paired with Bamzz]" "$SAMSON,$BAMZZ" "docs" \
"Owner Samson; Bamzz covers while Samson is inactive. Exactly 12 slides, real names on title. Slides 9–10 only from outputs/backtest_metrics.csv with assumptions visible. No headline Naira; no Lagos perishable claim."

mk "Demo video ≤10MB + README links [Samson paired with Bamzz]" "$SAMSON,$BAMZZ" "docs" \
"3-min screen-capture per docs/implementation_plan.md script. Replace LIVE_DEMO/VIDEO/PDF/REPO URLs in README."

mk "Fresh-machine run + portal upload by 3PM WAT" "$DRIZZY,$BAMZZ,$SAMSON" "release" \
"Feature freeze 1PM. README run (Python export + npm run build or clean Vercel load), submission checklist in docs/team_tasks.md, upload by 3PM WAT."

echo "Done. Review pairings: every Samson issue is co-assigned (12→Drizzy, 13–14→Bamzz, 15→all)."
