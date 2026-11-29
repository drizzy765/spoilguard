"""Clean the WFP Nigeria price panel.

Contract (see docs/data.md, docs/implementation_plan.md §1):
- Keep tomatoes + onions, Borno + Yobe, retail, unit 0.5 KG only.
- Monthly median per market x commodity. Keep `priceflag`; count actual vs aggregate.
- Flag/winsorize month-on-month moves > 3x the market's historical IQR; review.
- Forward-fill at most ONE missing month; longer gaps stay missing.
- Drop Adamawa. Exclude Jakusko + Damaturu Sunday Market from live backtest.
- Write data/processed/panel.csv and append rules + coverage table to
  outputs/cleaning_log.md.
- Hour ~1: also write stub web/public/data/*.json (schemas in
  docs/architecture_plan.md) so frontend work can start.

Owner: Agoro Oluwatimilehin Drizzy (ML engineer).
TODO: implement.
"""

from pathlib import Path

RAW = Path("data/raw")
PROCESSED = Path("data/processed")
OUT = Path("outputs")


def main() -> None:
    raise NotImplementedError("clean.py not implemented yet — see docstring contract")


if __name__ == "__main__":
    main()
