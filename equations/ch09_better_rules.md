# Chapter 9: Better Rules

**Lines**: 6895–7453 | **Pages**: 257–283 | **Equations**: 14 tagged, 53 untagged plausible, 0 untagged suspect | **Decoded**: 67/67 | **Viz keys**: 0



## Section 9.2: ASimple Model of an Inflation Target

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 1 | — | `$$Q_t = \frac{1}{1 + i_t} = \beta E_t \left( \frac{P_t^*}{P_{t+1}^*} \right).$$` | I construct a model of an inflation target. The surplus responds to pay off higher debts at the price level target, s t = s 0, t + α V ∗ t , where ... | untagged_plausible |  | 259 |
| 2 | — | `$$\beta E_t \left( V_{t+1}^* \right) = V_t^* - s_t.$$` | To construct a simple dynamic model of the inflation target, I use the same π ∗ , v ∗ idea as in Section 5.4 and Section 5.5, which generalize the ... | untagged_plausible |  | 259 |
| 3 | — | `$$\beta E_t \left( V_{t+1}^* \right) = (1 - a) V_t^* - s_{0,t}.$$` | One-period debt follows the flow condition | untagged_plausible |  | 259 |
| 4 | 9.4 | `$$V_t^* = \frac{B_t}{P_t^*}$$` | and hence Using (9.4), | tagged |  | 260 |
| 5 | — | `$$V_{t+1}^* = \frac{1}{Q_t} \frac{P_t^*}{P_{t+1}^*} \left( V_t^* - s_t \right).$$` | Comparing (9.2) and (9.3), the state variable V ∗ t represents what the real value of debt would be if the price level were always equal to the tar... | untagged_plausible |  | 260 |
| 6 | — | `$$\frac{B_{t-1}}{P_t} = s_t + Q_t \frac{P_{t+1}}{P_t} \frac{B_t}{P_{t+1}}$$` | In this example, consider an exogenous process for { s 0, t } . Monetary policy sets an interest rate consistent with the price level target, | untagged_plausible |  | 260 |
| 7 | 9.2 | `$$\lim_{T \to \infty} \beta^T E_t \left( V_{t+T}^* \right) = 0.$$` | With a time-varying real rate, the central bank has a nontrivial job to do. It must try to figure out the correct real rate, and adjust the nominal... | tagged |  | 260 |
| 8 | — | `$$V_t^* = E_t \sum_{j=0}^{\infty} \beta^j s_{t+j}.$$` | In this setup Pt = P ∗ t is the unique equilibrium price level. To show that, I first establish that V ∗ t is the present value of surpluses. Subst... | untagged_plausible |  | 260 |
| 9 | 9.6 | `$$b_t = b_{r,t} + b_{p,t}.$$` | For bounded { s 0, t } , the V ∗ t variable converges, | tagged |  | 261 |
| 10 | — | `$$\frac{B_t}{P_{t+1}} = \frac{1}{Q_t} \frac{P_t}{P_{t+1}} \left( \frac{B_{t-1}}{P_t} - s_t \right).$$` | Thus, we can iterate (9.6) forward, and the limiting term drops out, leaving us | untagged_plausible |  | 261 |


## Section 9.3.1: Indexed Debt in a One-Period Model

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 11 | — | `$$s_t = s_{0,t} + a V_t^*.$$` | Afiscal rule can determine the price level even with fully indexed debt. In a one-period model, suppose indexed debt bT -1 is outstanding at time T... | untagged_plausible |  | 262 |
| 12 | — | `$$s_T(P_T) = b_{T-1} + \theta_P (P_T - P_T^*).$$` | This condition can determine the price level PT , although the debt is fully indexed. Better, suppose the government commits to repay real debts, b... | untagged_plausible |  | 262 |


## Section 9.3.2: ADynamic Fiscal Rule with Indexed Debt

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 13 | — | `$$b_{T-1} = s_T(P_T).$$` | In a dynamic model with surplus rule s t = s 0, t + θ sp ( Pt -P ∗ t ) , the valuation equation is | untagged_plausible |  | 262 |
| 14 | — | `$$b_{t-1} = s_1(P_t) + \beta b_t.$$` | Next, think about this fiscal rule in a dynamic context. As usual, since the quantity of debt must come from somewhere, we need both fiscal and mon... | untagged_plausible |  | 263 |
| 15 | — | `$$b_{t-1} = \sum_{j=0}^{\infty} \beta^j s_{t+j} + \theta_P \sum_{j=0}^{\infty} \beta^j (P_{t+j} - P_{t+j}^*).$$` | Iterating forward and imposing the transversality condition, | untagged_plausible |  | 263 |
| 16 | — | `$$b_{t-1} = \sum_{j=0}^{\infty} \beta^j s_{t+j} (P_{t+j}).$$` | Thisexpressionholdsexpost. Realdebtmustberepaidordefault. Anyshockstosurpluses must be met by subsequent movement in the opposite direction. Now th... | untagged_plausible |  | 263 |
| 17 | — | `$$s_t = s_{0,t} + \theta_P (P_t - P_t^*)$$` | in this dynamic context. The valuation equation is | untagged_plausible |  | 263 |
| 18 | — | `$$b_{t-1} = s_{0,t} + \theta_P (P_t - P_t^*) + \beta b_t + \frac{M_t}{P_t}.$$` | Tokeeptheexamplesimple, assumethat { s 0, t + j } follows a process with moving average representation s 0, t = a ( L )ε s , t and a (β) = 0. Debt ... | untagged_plausible |  | 264 |
| 19 | 9.8 | `$$\beta b_t = b_{t-1} - s_{0,t}.$$` | In equilibrium, Mt = 0. Now if the price level Pt is below the target P ∗ t , the government sells additional debt bt . The following path of price... | tagged |  | 264 |
| 20 | — | `$$b_{t-1} = \sum_{j=0}^{\infty} \beta^j s_{0,t+j} + \theta_P \sum_{j=0}^{\infty} \beta^j (P_{t+j} - P_{t+j}^*).$$` | an interest rate target to set the price level path. An interest rate target i t requires | untagged_plausible |  | 265 |
| 21 | 9.9 | `$$\frac{1}{1 + i_t} = \beta E_t \left( \frac{P_t}{P_{t+1}} \right).$$` | Thus, if the interest rate target is set by | tagged |  | 265 |


## Section 9.3.3: ABetter Fiscal Rule

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 22 | — | `$$\frac{1}{1 + i_t} = \beta E_t \left( \frac{P_t^*}{P_{t+1}^*} \right).$$` | This brilliant idea (or, more accurately, this brilliant reinterpretation of the Roosevelt administration's actions) forms the basis not just of a ... | untagged_plausible |  | 266 |
| 23 | — | `$$b_{r,t} = R \left( b_{r,t-1} - s_{r,t} \right)$$` | and the corresponding portion of the debt br , t . Let the price stabilization surplus be | untagged_plausible |  | 266 |
| 24 | — | `$$s_{p,t} = \theta_P (P_t - P_t^*),$$` | with corresponding portion of the debt bp , t . The total surplus and debt are | untagged_plausible |  | 266 |
| 25 | — | `$$b_{p,t-1} = \sum_{j=0}^{\infty} \beta^j s_{p,t+j} = \theta_P \sum_{j=0}^{\infty} \beta^j (P_{t+j} - P_{t+j}^*).$$` | Each debt accumulates separately, | untagged_plausible |  | 266 |
| 26 | — | `$$s_{r,t} = s_{0,t} + a_r b_{r,t}$$` | One might implement this idea with distinct debt issues, as public debt is distinct from debt sold to the Social Security trust fund. With α r &gt;... | untagged_plausible |  | 266 |
| 27 | 9.13 | `$$s_t = s_{r,t} + s_{p,t}$$` | and ignoring the price level completely. The regular part of the deficit and its repayment drop completely out of price level determination. The pr... | tagged |  | 266 |


## Section 9.3.4: AFiscal Rule with Inflation and Interest Rates

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 28 | — | `$$E_t \pi_{t+1} = \theta_{i\pi} \pi_t + u_t.$$` | I introduce a model with an interest rate rule i t = θ i π π t + ut and a surplus that reacts to inflation, s t = s 0, t + θ s π π t . We have | untagged_plausible |  | 267 |
| 29 | — | `$$b_{t-1} = \frac{\theta_s}{1 - \beta \theta_{i\pi}} \pi_t + \frac{\beta \theta_{s\pi}}{(1 - \beta \theta_{i\pi})(1 - \beta \eta)} u_t + E_t \sum_{j=0}^{\infty} \beta^j s_{0,t+j}.$$` | I pursue a little model that merges fiscal and monetary policy to determine inflation, rather than the price level, with indexed debt. Monetary pol... | untagged_plausible |  | 267 |
| 30 | — | `$$b_{t-1} = \frac{\theta_s}{1 - \beta \theta_\pi} \pi_t + \frac{\beta \theta_{i,s}}{(1 - \beta \theta_\pi)(1 - \beta \eta)} u_t + E_t \sum_{j=0}^{\infty} \beta^j s_{0,t+j},$$` | with θ i π &lt; 1. The economy has flexible prices and a constant real rate so | untagged_plausible |  | 268 |
| 31 | — | `$$i_t = \theta_{i\pi} \pi_t + u_t$$` | with θ i π &lt; 1. The economy has flexible prices and a constant real rate so | untagged_plausible |  | 268 |
| 32 | — | `$$u_t = \eta u_{t-1} + \varepsilon_t$$` | Fiscal policy follows a rule that responds to inflation, | untagged_plausible |  | 268 |
| 33 | 9.15 | `$$b_t = \theta_{s\pi} \pi_t + \frac{\beta \theta_{s,t}}{1 - \beta \eta} \sigma_t + E_t \sum_{j=0}^{\infty} \beta^j s_{0,t+j}.$$` | Only indexed debt is outstanding. The government debt valuation equation reads | tagged |  | 268 |
| 34 | — | `$$b_{T-1} + \frac{B_{T-1}}{P_T} = s(P_T).$$` | Using (9.15) to eliminate expected future inflation, we have | untagged_plausible |  | 268 |
| 35 | — | `$$b_{p,t} = R \left( b_{p,t-1} - s_{p,t} \right).$$` | θ i π = 0 we have i t = ut and | untagged_plausible |  | 269 |


## Section 9.3.5: Fiscal Rules with Nominal Debt

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 36 | — | `$$b_{r,t-1} = \sum_{j=0}^{\infty} \beta^j b_{r,t+j},$$` | Surplus rules that respond to the price level can be useful parts of a fiscal regime that also includes nominal debt. They add to the force of pric... | untagged_plausible |  | 269 |


## Section 9.4.1: Fiscal Theory with a Spread Target

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 37 | — | `$$i_t = E_t \pi_{t+1}.$$` | Let us put a spread target in the standard sticky price fiscal theory of monetary policy model, in place of a nominal interest rate target. I start... | untagged_plausible |  | 272 |
| 38 | — | `$$s_t = s_{0,t} + \theta_{s\pi} \pi_t.$$` | Let us put a spread target in the standard sticky price fiscal theory of monetary policy model, in place of a nominal interest rate target. I start... | untagged_plausible |  | 272 |
| 39 | — | `$$x_t = -\sigma (i_t - E_t \pi_{t+1})$$` | HereIdelete the Etxt + 1 term in the first equation, so it becomes a static IS curve, in which output is lower for a higher real interest rate. Thi... | untagged_plausible |  | 272 |
| 40 | 9.17 | `$$\pi_t = E_t \pi_{t+1} + \kappa x_t.$$` | Wecanview the spread target as a nominal interest rate rule that reacts to the real interest rate, | tagged |  | 272 |
| 41 | 9.20 | `$$r_t = \hat{\imath}_t - E_t \pi_{t+1}.$$` | Eliminating all variables but inflation from (9.17)-(9.20), we obtain rather than react to inflation. (I add e for expected and ∗ for target to π .... | tagged |  | 272 |
| 42 | — | `$$i_t = \theta r_t + \pi^{*},$$` | Whenthecoefficient on the right-hand side is less than 1, inflation is stable but indeterminate, as /Delta1 Et + 1 π t + 1 can be anything. We comp... | untagged_plausible |  | 273 |
| 43 | 9.22 | `$$E_t \left( \pi_{t+1} - \pi^{*} \right) = \frac{1 - \theta}{1 - \theta + \sigma \kappa} \left( \pi_t - \pi^{*} \right).$$` | which determines unexpected inflation. We can substitute (9.19) and (9.20) into (9.21), iterate forward, and solve (9.22) to find unexpected inflat... | tagged |  | 273 |
| 44 | — | `$$\Delta E_{t+1} \pi_{t+1} = -\Delta E_{t+1} \sum_{j=0}^{\infty} \rho^j \hat{s}_{t+1+j} + \Delta E_{t+1} \sum_{j=1}^{\infty} \rho^j (i_{t+j} - \pi_{t+1+j}).$$` | 1. Algebra: Uniting (9.19) and (9.20), | untagged_plausible |  | 273 |
| 45 | — | `$$E_t \left( \pi_{t+1} - \pi^{*} \right) = \frac{1 - \theta}{1 + \sigma \kappa} \left( \pi_t - \pi^{*} \right)$$` | Equations (9.21) and (9.23) now completely describe the solution-expected and unexpected inflation. Starting at the familiar θ = 0, an interest rat... | untagged_plausible |  | 273 |
| 46 | — | `$$\Delta E_{t+1} \pi_{t+1} = -\frac{1}{1 + \sigma \kappa} \varepsilon_{s,t+1}.$$` | Starting at the familiar θ = 0, an interest rate peg, we have | untagged_plausible |  | 273 |
| 47 | 9.21 | `$$E_t \pi_{t+1} = \pi^*.$$` | As we raise the real interest rate response 0 &lt;θ &lt; 1, the solution (9.21) and (9.23) remains qualitatively the same. As θ rises, the dynamics... | tagged |  | 274 |
| 48 | — | `$$\Delta E_{t+1} \pi_{t+1} = -\frac{\sigma \kappa}{\sigma \kappa + \rho} \varepsilon_{s,t+1}.$$` | At θ = 1, the spread target i t -rt = π e ∗ nails down expected inflation. Equivalently, expected inflation settles down to the target infinitely f... | untagged_plausible |  | 274 |
| 49 | — | `$$\pi_{t+1} = \pi^* - \frac{\sigma \kappa}{\sigma \kappa + \rho} \varepsilon_{s,t+1}.$$` | Inflation is not equal to the target period by period. But inflation is uncorrelated over time, which is as close as we can get with an expected in... | untagged_plausible |  | 274 |
| 50 | — | `$$x_t = E_t x_{t+1} - \sigma (i_t - E_t \pi_{t+1}) + u_{x,t}$$` | From (9.21) Wecan then write (9.22) | untagged_plausible |  | 274 |
| 51 | — | `$$\pi_t = \beta E_t \pi_{t+1} + \kappa x_t + u_{\pi,t}.$$` | Equation (9.23) becomes In sum, the model obeys | untagged_plausible |  | 274 |
| 52 | — | `$$r_t = \frac{1}{\sigma \kappa} \left( \Delta E_t \pi_t + \kappa u_{x,t} + u_{\pi,t} - E_t (u_{\pi,t+1}) \right).$$` | In sum, the model obeys | untagged_plausible |  | 274 |
| 53 | — | `$$x_t = \frac{1}{\kappa} \left( \pi_t - \pi^{*} \right)$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 275 |
| 54 | — | `$$r_t = -\frac{1}{\sigma \kappa} \left( \pi_t - \pi^{*} \right)$$` | and nominal rates then follow | untagged_plausible |  | 275 |
| 55 | — | `$$\pi_t^{*} = \pi^{*}.$$` | Onemaybeabit surprised that expected inflation is exactly equal to the spread target, even though prices are sticky. But the definition rt = i t -E... | untagged_plausible |  | 275 |
| 56 | — | `$$i_t = r_t^* + \phi(\pi_t - \pi_t^*), \text{ write } \pi_t^{*n} = i_t - r_t = \pi_t^* + \phi(\pi_t - \pi_t^*),$$` | The same behavior occurs in the full new-Keynesian model. I simultaneously allow shocks to the equations and a time-varying spread target. The mode... | untagged_plausible |  | 275 |
| 57 | 9.24 | `$$b_{t-1} = E_t \sum_{j=0}^{\infty} \beta^j \left( s_{0,t+j} + \theta_{s\pi} \pi_{t+j} \right).$$` | Write the spread target as i t -rt = π e ∗ t . With the definition rt = i t -Et π t + 1, we simply have Et π t + 1 = π e ∗ t . As in the simple mod... | tagged |  | 276 |


## Section 9.4.2: Debt Sales with a Spread Target

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 58 | — | `$$\beta b_t + \beta B_t E_t \left( \frac{1}{P_{t+1}} \right) = \beta b_t + Q_t \frac{B_t}{P_t} = E_t \sum_{j=1}^{\infty} \beta^j s_{t+j}.$$` | The argument is analogous to the case of an interest rate peg. We saw that by selling nominal bonds without changing the surplus, the government ra... | untagged_plausible |  | 277 |
| 59 | — | `$$b_{t-1} + \frac{B_{t-1}}{P_t} = E_t \sum_{j=0}^{\infty} \beta^j s_{t+j}$$` | An indexed bond pays $ Pt + 1 at time t + 1 and is worth β Pt dollars at time t . The real interest rate is constant, which hides the usefulness of... | untagged_plausible |  | 277 |
| 60 | 9.27 | `$$dB_t \left[ E_t \left( \frac{1}{P_{t+1}} \right) - \frac{1}{P^*} \right] + B_{0,t} \, d \left[ E_t \left( \frac{1}{P_{t+1}} \right) \right] = 0$$` | If the government offers to exchange each real bond for Et ( 1 / Pt + 1 ) nominal bonds, or if it exchanges real for nominal bonds at market prices... | tagged |  | 277 |
| 61 | — | `$$d \left[ E_t \left( \frac{1}{P_{t+1}} \right) \right] = -\left[ E_t \left( \frac{1}{P_{t+1}} \right) - \frac{1}{P^*} \right] \frac{dB_t}{B_t}.$$` | Plug into (9.27), | untagged_plausible |  | 277 |
| 62 | — | `$$\Delta E_{t+1} \pi_{t+1} = -\frac{(1 - \rho)(1 - \theta) + \sigma \kappa}{(1 - \rho)(1 - \theta) + \sigma \kappa + \rho} \varepsilon_{s,t+1}.$$` | Plug into (9.27), | untagged_plausible |  | 277 |
| 63 | — | `$$r_t = \frac{1}{1 - \theta} (\pi^{*} - E_t \pi_{t+1}).$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 277 |
| 64 | — | `$$E_{t+1} \pi_{t+1+j} = \left( \frac{1 - \theta}{1 - \theta + \sigma \kappa} \right) \Delta E_{t+1} \pi_{t+1}.$$` | It's easiest to see the effect of exchanging real for nominal debt by taking derivatives, | untagged_plausible |  | 278 |


## Section 9.5: APrice Level Target via Indexed Debt

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 65 | — | `$$b_{t-1} = s_t + q_t b_t = s_t + \beta \frac{P_t^*}{P_t} b_t.$$` | As one way to see the mechanism, note that with the peg in place buying bonds gives a real return 1 /( 1 + rt ) = β P ∗ t / Pt . If Pt &lt; P ∗ t ,... | untagged_plausible |  | 279 |
| 66 | 9.29 | `$$\frac{\beta P^*}{P_t} u'(c_t) = \beta E_t u'(c_{t+1})$$` | In our frictionless model with a constant endowment, with the opportunity to buy and sell indexed debt at the fixed nominal price, people's demands... | tagged |  | 279 |
| 67 | — | `$$\Delta E_{t+1} \pi_{t+1} = -\varepsilon_{s,t+1} - \sum_{j=1}^{\infty} \rho^j \left[ \Delta E_{t+1} \left[ \frac{1 - \theta}{1 - \theta} (\pi^{*} - \pi_{t+1+j}) \right] \right]$$` | rates in the gold standard era. Whether all this activity is desirable is another issue, but it is certainly possible. As we add realism to the mod... | untagged_plausible |  | 280 |
