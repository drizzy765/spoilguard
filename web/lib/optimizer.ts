// Optimiser — TypeScript port of src/optimizer.py. Formulas must match 1:1.
// Contract: weights [0.25, 0.50, 0.25] on [q10, q50, q90]; grid 0..2V, 1 kg
// steps; flat rationing rule; L_flat invariant in s. See docs/architecture_plan.md.
// Owner: Abdussalam Oluwaseun Bamzz (pair: Agoro Oluwatimilehin Drizzy).

export type ForecastBand = { q10: number; q50: number; q90: number };
export type Decision = { Q: number; L: number };

const WEIGHTS = [0.25, 0.5, 0.25];
const GRID_CAP_MULTIPLE = 2.0;
const GRID_STEP_KG = 1.0;

export function cost(p_t: number, m: number): number {
  return p_t * (1 - m);
}

export function netLoss(Q: number, p_t: number, p_sale: number, m: number, s: number): number {
  const c = cost(p_t, m);
  return Math.max(0, Q * c - Q * (1 - s) * p_sale);
}

export function isDefaultProxy(netLossValue: number, R: number): boolean {
  return netLossValue > R;
}

function probLossGtR(Q: number, p_t: number, band: ForecastBand, m: number, s: number, R: number): number {
  const prices = [band.q10, band.q50, band.q90];
  let p = 0;
  prices.forEach((price, i) => {
    if (netLoss(Q, p_t, price, m, s) > R) p += WEIGHTS[i];
  });
  return p;
}

function expectedProfit(Q: number, p_t: number, band: ForecastBand, m: number, s: number): number {
  const c = cost(p_t, m);
  const prices = [band.q10, band.q50, band.q90];
  return prices.reduce((acc, price, i) => acc + WEIGHTS[i] * (Q * (1 - s) * price - Q * c), 0);
}

export function spoilguardDecision(
  p_t: number, band: ForecastBand, m: number, s: number,
  V: number, R: number, alpha: number
): Decision {
  const cap = GRID_CAP_MULTIPLE * V;
  let bestQ = 0;
  let bestProfit = 0; // Q=0 always feasible with profit 0
  for (let q = GRID_STEP_KG; q <= cap + 1e-9; q += GRID_STEP_KG) {
    if (probLossGtR(q, p_t, band, m, s, R) <= alpha) {
      const profit = expectedProfit(q, p_t, band, m, s);
      if (profit > bestProfit) {
        bestProfit = profit;
        bestQ = q;
      }
    }
  }
  return { Q: bestQ, L: bestQ * cost(p_t, m) };
}

export function flatDecision(
  p_t: number, pTrail: number, m: number, V: number, k: number
): Decision {
  const L_flat = k * pTrail * V;
  const c = cost(p_t, m);
  let Q_flat = V;
  if (Q_flat * c > L_flat && c > 0) Q_flat = L_flat / c;
  return { Q: Q_flat, L: L_flat };
}
