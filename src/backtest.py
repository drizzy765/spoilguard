"""Backtest 2022–26 on the nine core markets.

For each market x commodity x month t: apply both policies with info at t only,
realise p_{t+1}, record default-proxy (net_loss > R) for SpoilGuard vs flat.
Grid: s in {13.4%, 20%, 38.3%, 47%}, m in {15%, 25%, 35%}.

Writes outputs/backtest_metrics.csv + figures.
Headline = default-proxy rate. kg spoiled (Q*s) = sensitivity range only,
with the by-construction caption. Sanity signs: higher s / lower m shrinks
SpoilGuard Q,L; flat L invariant in s.

Document numeric k, V, R used in the official grid (plan fixes no k).
Owner: Agoro Oluwatimilehin Drizzy (ML engineer).
TODO: implement.
"""


def main() -> None:
    raise NotImplementedError("backtest.py not implemented yet")


if __name__ == "__main__":
    main()
