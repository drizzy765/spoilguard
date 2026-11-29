"""Optimiser — SOURCE OF TRUTH. Port 1:1 into web/lib/optimizer.ts.

Formulas (see docs/architecture_plan.md):
    c = p_t * (1 - m)
    net_loss(Q, p_sale) = max(0, Q*c - Q*(1-s)*p_sale)
Default-proxy month: net_loss(Q, p_{t+1}) > R.

Forecast distribution at decision time t (three-point, conformal band):
    prices = [q10, q50, q90], weights = [0.25, 0.50, 0.25]
    P(net_loss > R) = sum(w_i where net_loss(Q, prices_i) > R)
    expected_profit(Q) = sum(w_i * (Q*(1-s)*prices_i - Q*c))

SpoilGuard Q: maximise expected_profit(Q) s.t. P(net_loss > R) <= alpha,
searched on a shared grid 0..2*V in 1 kg steps. L = Q*c.
If no Q > 0 satisfies the constraint: Q = 0, L = 0.

Flat baseline:
    p_trail = mean of available p_{t-2..t}; L_flat = k * p_trail * V; Q_flat = V,
    rationed: if Q_flat*c > L_flat: Q_flat = L_flat / c.
    L_flat never depends on s.

Owner: Agoro Oluwatimilehin Drizzy.
"""

WEIGHTS = (0.25, 0.50, 0.25)
GRID_CAP_MULTIPLE = 2.0
GRID_STEP_KG = 1.0


def cost(p_t: float, m: float) -> float:
    return p_t * (1.0 - m)


def net_loss(Q: float, p_t: float, p_sale: float, m: float, s: float) -> float:
    c = cost(p_t, m)
    return max(0.0, Q * c - Q * (1.0 - s) * p_sale)


def is_default_proxy(net_loss_value: float, R: float) -> bool:
    return net_loss_value > R


def _prob_loss_gt_R(Q, p_t, band, m, s, R) -> float:
    prices = (band[0], band[1], band[2])
    return sum(
        w for w, p in zip(WEIGHTS, prices) if net_loss(Q, p_t, p, m, s) > R
    )


def _expected_profit(Q, p_t, band, m, s) -> float:
    c = cost(p_t, m)
    prices = (band[0], band[1], band[2])
    return sum(
        w * (Q * (1.0 - s) * p - Q * c) for w, p in zip(WEIGHTS, prices)
    )


def spoilguard_decision(p_t, band, m, s, V, R, alpha):
    """Return (Q, L). band = (q10, q50, q90)."""
    cap = GRID_CAP_MULTIPLE * V
    best_Q, best_profit = 0.0, 0.0  # Q=0 always feasible with profit 0
    q = GRID_STEP_KG
    while q <= cap + 1e-9:
        if _prob_loss_gt_R(q, p_t, band, m, s, R) <= alpha:
            profit = _expected_profit(q, p_t, band, m, s)
            if profit > best_profit:
                best_profit, best_Q = profit, q
        q += GRID_STEP_KG
    return best_Q, best_Q * cost(p_t, m)


def flat_decision(p_t, p_trail, m, V, k):
    L_flat = k * p_trail * V
    c = cost(p_t, m)
    Q_flat = V
    if Q_flat * c > L_flat and c > 0:
        Q_flat = L_flat / c
    return Q_flat, L_flat
