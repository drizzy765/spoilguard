"""Seasonal-naive (same month last year) + conformal 10/50/90 intervals.

This is the forecast that ships. Heavy training (LightGBM quantiles) lives in
notebooks/train_lgbm.ipynb — run it on Colab, not on the demo laptop.

- Walk-forward 2022-01 → 2026-10, vs persistence (last month) baseline.
- Save MAE + 10–90 coverage, overall and on the nine core markets.
- No LightGBM in this block.

Owner: Agoro Oluwatimilehin Drizzy (ML engineer).
TODO: implement.
"""


def main() -> None:
    raise NotImplementedError("forecast.py not implemented yet")


if __name__ == "__main__":
    main()
