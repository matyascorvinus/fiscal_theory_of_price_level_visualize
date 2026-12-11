/**
 * Cochrane (2023, §5.5) full sticky-price model with long-term debt and policy rules, which is the
 * model of Cochrane (2022), "A fiscal theory of monetary policy with partially-repaid long-term
 * debt", Review of Economic Dynamics, eqs (26)-(35):
 *
 *   x_t = E_t x_{t+1} − σ(i_t − E_t π_{t+1})                         IS (5.64)
 *   π_t = β E_t π_{t+1} + κ x_t                                     Phillips (5.65)
 *   i_t = θ_iπ π_t + θ_ix x_t + u_{i,t},  u_{i,t} = η_i u_{i,t−1} + ε_{i,t}       (5.66)-(5.67)
 *   ΔE_t π_t = −β_s ε_{s,t} − β_i ε_{i,t}                           unexpected inflation (5.68)
 *   s̃_t = θ_sπ π_t + θ_sx x_t + α v_{t−1} + u_{s,t},  u_{s,t} = η_s u_{s,t−1} + ε_{s,t}  (5.69)-(5.70)
 *   ρ v_t = v_{t−1} + r^n_t − π_t − s̃_t                           debt flow (5.71)
 *   E_t r^n_{t+1} = i_t,  r^n_{t+1} = ω q_{t+1} − q_t               bond pricing (5.72)-(5.73)
 *
 * Shocks hit at t = 1; t = 0 is the steady state (as in the book's figures).
 *
 * Solution. The (x, π, u_i) block does not involve q, v or s̃. After t = 1 the path is
 * deterministic, z_{t+1} = M z_t + N u_{i,t} with z = (x, π). With a passive rule M has one
 * root inside and one outside the unit circle. Solving the unstable combination w = ℓ'z
 * (ℓ the left eigenvector) forward gives w_t = −ℓ'N u_{i,t}/(λ_u − η_i) at every date, which
 * together with the stated π_1 pins x_1 and then each x_t. The bond price is solved forward,
 * q_t = −Σ_j ω^j i_{t+j}; debt and surpluses are solved backward (stable because α > 1 − ρ).
 *
 * β_s and β_i are calibrated as in the book (5.75), (5.81) and the paper (§4.3, §4.4):
 * β_s so that ω-weighted inflation is a share `target` (0.4) of the unbacked deficit Σρ^j u_s,
 * and β_i so that a monetary shock leaves ω-weighted inflation unchanged. Both conditions are
 * linear in β_s and β_i, so two solves each are enough.
 */

export interface PRParams {
  sigma: number
  kappa: number
  beta: number       // Phillips-curve discount factor; ρ = β here, as in the book (0.99)
  alpha: number      // surplus response to debt, s̃ = … + α v_{t−1}
  omega: number      // geometric maturity of the debt
  thetaIpi: number
  thetaIx: number
  thetaSpi: number
  thetaSx: number
  etaI: number
  etaS: number
  target: number     // share of the unbacked deficit that shows up as ω-weighted inflation (0.4)
}

export const PR_NO_RULES: PRParams = {
  sigma: 0.5, kappa: 0.5, beta: 0.99, alpha: 0.2, omega: 0.9,
  thetaIpi: 0, thetaIx: 0, thetaSpi: 0, thetaSx: 0, etaI: 0.7, etaS: 0.5, target: 0.4,
}
export const PR_WITH_RULES: PRParams = { ...PR_NO_RULES, thetaIpi: 0.8, thetaIx: 0.5, thetaSpi: 0.25, thetaSx: 1.0 }

export interface PRPath {
  pi: number[]; x: number[]; i: number[]; q: number[]; rn: number[]; r: number[]
  s: number[]; v: number[]; ui: number[]; us: number[]
}

export interface PRSolution {
  ok: boolean
  reason?: string
  lamS: number
  lamU: number
  betaS: number
  betaI: number
  path: PRPath          // t = 0 … T
}

export interface PRDecomposition {
  /** Σ ω^j π_{1+j} = −Σ ρ^j s̃_{1+j} + Σ_{j≥1}(ρ^j − ω^j) r_{1+j}     (Table 1, panel 1; book 3.22) */
  weightedPi: number; pvS: number; discount: number; residual: number
  /** π_1 − r^n_1 = −Σ ρ^j s̃_{1+j} + Σ_{j≥1} ρ^j r_{1+j}                (panel 2) */
  pi1: number; rn1: number; pvR: number
  /** r^n_1 = −Σ_{j≥1} ω^j π_{1+j} − Σ_{j≥1} ω^j r_{1+j}                 (panel 3) */
  wPiLater: number; wRLater: number
}

const T_LONG = 1500

function nkRoots(p: PRParams) {
  const { sigma: σ, kappa: κ, beta: β, thetaIpi: tp, thetaIx: tx } = p
  const M11 = 1 + σ * tx + σ * κ / β, M12 = σ * tp - σ / β, M21 = -κ / β, M22 = 1 / β
  const tr = M11 + M22, det = M11 * M22 - M12 * M21
  const disc = tr * tr - 4 * det
  if (disc < 0) return null
  const a = (tr + Math.sqrt(disc)) / 2, b = (tr - Math.sqrt(disc)) / 2
  return { M11, M12, M21, M22, lamU: Math.max(a, b), lamS: Math.min(a, b) }
}

/** Path after a one-time shock at t = 1, for given β_s, β_i. */
function simulate(p: PRParams, betaS: number, betaI: number, epsS: number, epsI: number, T: number,
  roots: NonNullable<ReturnType<typeof nkRoots>>): PRPath {
  const { sigma: σ, kappa: κ, beta: β, omega: ω } = p
  const ρ = p.beta
  const n = T + 1
  const z = () => new Array<number>(n).fill(0)
  const P: PRPath = { pi: z(), x: z(), i: z(), q: z(), rn: z(), r: z(), s: z(), v: z(), ui: z(), us: z() }

  // Left eigenvector of the unstable root: ℓ'(M − λ_u I) = 0, ℓ = (−M21, M11 − λ_u); ℓ1 = κ/β ≠ 0
  const l1 = -roots.M21, l2 = roots.M11 - roots.lamU
  const lN = l1 * σ                                    // ℓ'N with N = (σ, 0)
  const wCoef = -lN / (roots.lamU - p.etaI)            // w_t = wCoef · u_{i,t}

  for (let t = 1; t < n; t++) {
    P.ui[t] = t === 1 ? epsI : p.etaI * P.ui[t - 1]
    P.us[t] = t === 1 ? epsS : p.etaS * P.us[t - 1]
    P.pi[t] = t === 1 ? -betaS * epsS - betaI * epsI : (P.pi[t - 1] - κ * P.x[t - 1]) / β
    P.x[t] = (wCoef * P.ui[t] - l2 * P.pi[t]) / l1
    P.i[t] = p.thetaIpi * P.pi[t] + p.thetaIx * P.x[t] + P.ui[t]
  }
  // Bond price, solved forward: q_t = −i_t + ω q_{t+1}
  for (let t = n - 2; t >= 1; t--) P.q[t] = -P.i[t] + ω * P.q[t + 1]
  for (let t = 1; t < n; t++) {
    P.rn[t] = ω * P.q[t] - P.q[t - 1]
    P.r[t] = P.rn[t] - P.pi[t]
    P.s[t] = p.thetaSpi * P.pi[t] + p.thetaSx * P.x[t] + p.alpha * P.v[t - 1] + P.us[t]
    P.v[t] = (P.v[t - 1] + P.rn[t] - P.pi[t] - P.s[t]) / ρ
  }
  return P
}

function weighted(xs: number[], w: number, from = 1) {
  let acc = 0, wt = 1
  for (let t = from; t < xs.length; t++) { acc += wt * xs[t]; wt *= w }
  return acc
}

export function calibrate(p: PRParams) {
  const roots = nkRoots(p)
  if (!roots) return null
  // β_s: Σω^j π / (−Σρ^j u_s) = target for ε_s = −1; π scales linearly with β_s
  const unit = simulate(p, 1, 0, -1, 0, T_LONG, roots)
  const pvUnbacked = -weighted(unit.us, p.beta)          // = 1/(1 − ρη_s)
  const wPerBetaS = weighted(unit.pi, p.omega)
  const betaS = (p.target * pvUnbacked) / wPerBetaS
  // β_i: ω-weighted inflation = 0 for ε_i = 1
  const m0 = weighted(simulate(p, 0, 0, 0, 1, T_LONG, roots).pi, p.omega)
  const m1 = weighted(simulate(p, 0, 1, 0, 1, T_LONG, roots).pi, p.omega)
  const betaI = -m0 / (m1 - m0)
  return { betaS, betaI, roots }
}

export function solvePartialRepayment(p: PRParams, shock: 'fiscal' | 'monetary', T: number): PRSolution {
  const empty = (): PRPath => {
    const z = () => new Array<number>(T + 1).fill(0)
    return { pi: z(), x: z(), i: z(), q: z(), rn: z(), r: z(), s: z(), v: z(), ui: z(), us: z() }
  }
  const roots = nkRoots(p)
  const fail = (reason: string, lamS = NaN, lamU = NaN): PRSolution =>
    ({ ok: false, reason, lamS, lamU, betaS: NaN, betaI: NaN, path: empty() })
  if (!roots) return fail('The NK block has complex roots of equal size: both stable or both unstable, so (5.68) cannot pin the path.')
  if (roots.lamU <= 1 || roots.lamS >= 1) {
    return fail(roots.lamS >= 1
      ? 'Both NK roots are outside the unit circle (active money: θ_iπ + (1 − β)θ_ix/κ > 1), so stating unexpected inflation by (5.68) leaves no bounded solution.'
      : 'Both NK roots are inside the unit circle, so output is not determined.', roots.lamS, roots.lamU)
  }
  if (Math.abs((1 - p.alpha) / p.beta) >= 1) {
    return fail('The debt root (1 − α)/ρ is outside the unit circle: α must exceed 1 − ρ for debt to stay bounded.', roots.lamS, roots.lamU)
  }
  const cal = calibrate(p)!
  const path = simulate(p, cal.betaS, cal.betaI, shock === 'fiscal' ? -1 : 0, shock === 'monetary' ? 1 : 0, T_LONG, roots)
  return { ok: true, lamS: roots.lamS, lamU: roots.lamU, betaS: cal.betaS, betaI: cal.betaI, path }
}

export function decompose(P: PRPath, rho: number, omega: number): PRDecomposition {
  const n = P.pi.length
  let weightedPi = 0, pvS = 0, discount = 0, pvR = 0, wPiLater = 0, wRLater = 0
  for (let t = 1; t < n; t++) {
    const j = t - 1
    const rj = Math.pow(rho, j), wj = Math.pow(omega, j)
    weightedPi += wj * P.pi[t]
    pvS += rj * P.s[t]
    if (j >= 1) {
      discount += (rj - wj) * P.r[t]
      pvR += rj * P.r[t]
      wPiLater += wj * P.pi[t]
      wRLater += wj * P.r[t]
    }
  }
  return {
    weightedPi, pvS, discount, residual: weightedPi + pvS - discount,
    pi1: P.pi[1], rn1: P.rn[1], pvR, wPiLater, wRLater,
  }
}
