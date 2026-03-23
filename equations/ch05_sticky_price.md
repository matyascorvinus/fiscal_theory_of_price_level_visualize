# Chapter 5: Fiscal Theory in Sticky Price Models

**Lines**: 3427–5107 | **Pages**: 116–186 | **Equations**: 53 tagged, 160 untagged plausible, 0 untagged suspect | **Decoded**: 213/213 | **Viz keys**: 0



## Section 5.1: The Simple New-Keynesian Model

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 1 | — | `$$x_t = -\sigma E_t \sum_{j=0}^{\infty} \left( i_{t+j} - \pi_{t+j+1} \right)$$` | Wemeet the standard new-Keynesian sticky price model | untagged_plausible |  | 116 |
| 2 | — | `$$\pi_t = \beta E_t \pi_{t+1} + \kappa x_t$$` | The standard new-Keynesian sticky price model is | untagged_plausible |  | 116 |
| 3 | 5.1 | `$$1 = E_t \left[ \beta \left( \frac{C_{t+1}}{C_t} \right)^{-\gamma} (1 + i_t) \frac{P_t}{P_{t+1}} \right]$$` | The standard new-Keynesian sticky price model is | tagged |  | 116 |
| 4 | — | `$$E_t (c_{t+1} - c_t) = -\sigma \delta + \sigma (i_t - E_t \pi_{t+1}),$$` | These two equations generalize the simple model i t = Et π t + 1 of Section 2.5 to include sticky prices, which affect output xt . Equation (5.1) i... | untagged_plausible |  | 116 |
| 5 | — | `$$E_t(c_{t+1} - c_t) = -\sigma \delta + \sigma(i_t - E_t \pi_{t+1}),$$` | Linearize and approximate to | untagged_plausible |  | 116 |
| 6 | — | `$$x_t = E_t x_{t+1} - \sigma (i_t - E_t \pi_{t+1})$$` | I jump to these linearized equilibrium conditions, but a big point of the new-Keynesian enterprise is that this structure has detailed microfoundat... | untagged_plausible |  | 117 |
| 7 | 5.4 | `$$x_t = E_t x_{t+1} - \sigma(i_t - E_t \pi_{t+1})$$` | Output is low when current and expected future real interest rates are high. Inflation is high when current and expected future output gaps are hig... | tagged |  | 117 |


## Section 5.1.1: An Analytical Solution

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 8 | — | `$$\pi_t = \beta E_t \pi_{t+1} + \kappa x_t.$$` | Inflation is a two-sided moving average of interest rates, plus a moving average of past fiscal shocks. We see the same concepts of the flexible pr... | untagged_plausible |  | 117 |
| 9 | — | `$$\pi_t = \kappa E_t \sum_{j=0}^{\infty} \beta^j x_{t+j}$$` | (Algebra in Section A1.5 of the Online Appendix.) Here, | untagged_plausible |  | 118 |
| 10 | 5.5 | `$$\pi_{t+1} = \frac{\sigma \kappa}{\lambda_1 - \lambda_2} \left[ i_t + \sum_{j=1}^{\infty} \lambda_1^{-j} i_{t-j} + \sum_{j=1}^{\infty} \lambda_2^j E_{t+1} i_{t+j} + \sum_{j=0}^{\infty} \lambda_1^{-j} \delta_{t+1-j} \right]$$` | Taking innovations of (5.5), we now have | tagged |  | 118 |
| 11 | — | `$$\pi_{t+1} = \frac{\sigma\kappa}{\lambda_1 - \lambda_2} \left[ i_t + \sum_{j=1}^{\infty} \lambda_1^{-j} i_{t-j} + \sum_{j=1}^{\infty} \lambda_2^j E_{t+1} i_{t+j} + \sum_{j=0}^{\infty} \lambda_1^{-j} \delta_{t+1-j} \right]$$` | Wehave | untagged_plausible |  | 118 |
| 12 | — | `$$\lambda_{1,2} = \frac{(1 + \beta + \sigma \kappa) \pm \sqrt{(1 + \beta + \sigma \kappa)^2 - 4\beta}}{2}$$` | This expression shows that the sum of the coefficients in (5.5) is one. A 1% permanent interest rate rise leads eventually to a 1% rise in inflatio... | untagged_plausible |  | 118 |
| 13 | — | `$$i_t = E_t \pi_{t+1},$$` | deriving from its flexible-price 'IS' equation, | untagged_plausible |  | 119 |
| 14 | — | `$$\Delta E_{t+1} \pi_{t+1} = -\varepsilon_{\Sigma,t+1},$$` | Equation (5.5) looks like the response of inflation to a time-varying peg, but it is more general than that. It describes the relationship between ... | untagged_plausible |  | 119 |
| 15 | — | `$$\pi_{t+1} = i_t - \varepsilon_{\Sigma,t+1}.$$` | We have multiple equilibria and an expectational shock δ t because we haven't completed the model. Our next job is to complete the model by adding ... | untagged_plausible |  | 119 |
| 16 | — | `$$\Delta E_{t+1} \pi_{t+1} = \frac{\sigma \kappa}{\lambda_1 - \lambda_2} \left[ \sum_{j=1}^{\infty} \lambda_2^j \Delta E_{t+1} i_{t+j} + \delta_{t+1} \right].$$` | I plotted responses to monetary and fiscal shocks. We take the same steps here. | untagged_plausible |  | 119 |
| 17 | 5.11 | `$$\Delta E_{t+1} \pi_{t+1} = \frac{\sigma\kappa}{\lambda_1 - \lambda_2} \left[ \sum_{j=1}^{\infty} \lambda_2^j \Delta E_{t+1} i_{t+j} + \delta_{t+1} \right].$$` | To compute the simplest example, start with short-term debt ω = 0. With short-term debt, the nominal bond return equals the nominal interest rate i... | tagged |  | 119 |
| 18 | — | `$$\Delta \tilde{E}_{t+1} \pi_{t+1} = \Delta E_{t+1} \sum_{j=1}^{\infty} \rho^j \left( i_{t+j} - \pi_{t+1+j} \right) - \varepsilon_{\Sigma,t+1}.$$` | In addition to the smoothing effects of sticky prices, monetary policy now has a fiscal effect, by changing the real discount rate for government d... | untagged_plausible |  | 120 |


## Section 5.1.2: Responses to Monetary and Fiscal Shocks

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 19 | 5.2 | `$$x_t = E_t x_{t+1} - \sigma (i_t - E_t \pi_{t+1})$$` | While the present value expressions of individual equations or pairs of equations such as (5.13) or (5.5) provide a lot of intuition, they are not ... | tagged |  | 120 |
| 20 | — | `$$x_t = E_t x_{t+1} - \sigma(i_t - E_t \pi_{t+1})$$` | To specify and compute solutions to this model, then, I add the linearization (3.17) of the fiscal flow condition to the new-Keynesian model (5.1)-... | untagged_plausible |  | 120 |
| 21 | — | `$$\rho v_{t+1} = v_t + i_t - \pi_{t+1} - \tilde{s}_{t+1}.$$` | We write this set of equations in matrix form, and then solve unstable eigenvalues of the system forward and stable eigenvalues backward, rather th... | untagged_plausible |  | 120 |
| 22 | — | `$$x = \frac{1 - \beta}{\kappa} \pi.$$` | Higher interest rates do lead to lower output. With this forward-looking Phillips curve, output is low when inflation is low relative to future inf... | untagged_plausible |  | 122 |
| 23 | — | `$$x = \frac{1-\beta}{\kappa} \pi.$$` | figure 5.2. Response to a Fully Expected Rise in Interest Rates. Fiscal theory model with price stickiness. Parameters r = 0.01, κ = 0.5, σ = 1. | untagged_plausible |  | 122 |


## Section 5.2: Long-Term Debt

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 24 | — | `$$\lambda_{1,2} = \frac{(1+\beta+\sigma\kappa) \pm \sqrt{(1+\beta+\sigma\kappa)^2 - 4\beta}}{2}$$` | I introduce long-term debt into the discrete time, sticky price model. The model modifies the debt accumulation equation, and adds an expectations ... | untagged_plausible |  | 125 |
| 25 | — | `$$\frac{\sigma \kappa}{\lambda_1 - \lambda_2} \left( 1 + \frac{\lambda_2^{-1}}{1 - \lambda_1^{-1}} + \frac{\lambda_2}{1 - \lambda_2} \right)^{-1}.$$` | Next, I add long-term debt. As a reminder, in Section 3.1 with flexible prices we found that with long-term debt, an interest rate rise leads to a ... | untagged_plausible |  | 125 |
| 26 | — | `$$\frac{\sigma\kappa}{\lambda_1 - \lambda_2} \left( 1 + \frac{\lambda_1^{-1}}{1 - \lambda_1^{-1}} + \frac{\lambda_2}{1 - \lambda_2} \right)^{-1}.$$` | Themodelconsists of the usual IS and Phillips curves, (5.1)-(5.2), the linearized flow condition now with long-term debt (3.17), and two bond-prici... | untagged_plausible |  | 125 |
| 27 | — | `$$\pi_{t+1} = i_t + \delta_{t+1},$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 125 |
| 28 | — | `$$\varepsilon_{\Sigma,t+1} \equiv \Delta E_{t+1} \sum_{j=0}^{\infty} \rho^j \tilde{s}_{t+1+j},$$` | Just adding (5.19) with r n t + 1 /negationslash= i t would not be enough, as we need to determine the ex post nominal bond return r n t + 1 . To t... | untagged_plausible |  | 125 |
| 29 | 5.19 | `$$x_t = E_t x_{t+1} - \sigma (i_t - E_t \pi_{t+1})$$` | Just adding (5.19) with r n t + 1 /negationslash= i t would not be enough, as we need to determine the ex post nominal bond return r n t + 1 . To t... | tagged |  | 126 |
| 30 | 5.21 | `$$x_t = E_t x_{t+1} - \sigma(i_t - E_t \pi_{t+1})$$` | linearized pricing equation for bonds with geometric maturity structure B ( t + j ) t -1 = ω j Bt -1 in (5.21). The variable qt in equation (5.21) ... | tagged |  | 126 |
| 31 | — | `$$B^{(j+1)}_{t+1} = \omega^j B_{t-1}$$` | The line marked ' π , ω = 0.9' shows inflation with longer maturity structure, ω = 0.9 rather than ω = 0.8. Sensibly, a longer maturity structure p... | untagged_plausible |  | 127 |


## Section 5.4: ASurplus Process

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 32 | — | `$$\kappa x_{t+1} = \frac{\sigma \kappa}{\lambda_1 - \lambda_2} \left[ \left( 1 - \beta \lambda_2^{-1} \right) \sum_{j=0}^{\infty} \lambda_1^{-j} i_{t-j} + \left( 1 - \beta \lambda_2^{-1} \right) \sum_{j=1}^{\infty} \lambda_2^j E_{t+1} i_{t+j} \right.$$` | I introduce a simple parametric surplus process that allows an s-shaped response, allows some unexpected inflation, and retains active fiscal polic... | untagged_plausible |  | 132 |
| 33 | — | `$$\left. + \left( 1 - \beta \lambda_2^{-1} \right) \sum_{j=0}^{\infty} \lambda_2^{-j} \delta_{t+1-j} \right]$$` | Our next step is to write a reasonable, flexible, realistic, and tractable surplus process. Building to larger models, we want a process written in... | untagged_plausible |  | 132 |
| 34 | — | `$$\rho v_{t+1} = v_t + i_t - \pi_{t+1} - \tilde{s}_{t+1}$$` | The natural way to induce an s-shaped moving average in a VAR(1) structure is to add a latent state variable, which I denote v ∗ t . I write | untagged_plausible |  | 132 |
| 35 | 5.23 | `$$\pi_t = \beta E_t \pi_{t+1} + \kappa x_t$$` | A positive shock ε s , t + 1 raises ˜ s t + 1 and following ˜ s t + j persistently. But higher ˜ s t + j mean lower v ∗ t + j in (5.23), and lower ... | tagged |  | 132 |
| 36 | — | `$$\kappa x_{t+1} = \frac{\sigma\kappa}{\lambda_1 - \lambda_2} \left[ \left(1 - \beta\lambda_2^{-1}\right) \sum_{j=0}^{\infty} \lambda_1^{-j} i_{t-j} + \left(1 - \beta\lambda_2^{-1}\right) \sum_{j=1}^{\infty} \lambda_2^j E_{t+1} i_{t+j} + \left(1 - \beta\lambda_2^{-1}\right) \sum_{j=0}^{\infty} \lambda_2^{-j} \delta_{t+1-j} \right]$$` | A positive shock ε s , t + 1 raises ˜ s t + 1 and following ˜ s t + j persistently. But higher ˜ s t + j mean lower v ∗ t + j in (5.23), and lower ... | untagged_plausible |  | 132 |
| 37 | — | `$$\pi_t = \beta E_t \pi_{t+1} + \kappa x_t$$` | To see this behavior explicitly, we can find the moving average representation for ˜ s t implied by the system (5.22)-(5.24). Substituting (5.22) i... | untagged_plausible |  | 132 |
| 38 | 5.22 | `$$\rho v_{t+1} = v_t + r^n_{t+1} - \pi_{t+1} - \tilde{s}_{t+1}$$` | (I specify α &gt;( 1 -ρ) .) Substituting back to (5.22), | tagged |  | 132 |
| 39 | — | `$$E_t r^n_{t+1} = i_t$$` | (I specify α &gt;( 1 -ρ) .) Substituting back to (5.22), | untagged_plausible |  | 133 |
| 40 | 5.24 | `$$r^n_{t+2} = \omega q_{t+1} - q_t.$$` | This representation is convenient for some intuition below. We can go further, writing | tagged |  | 133 |
| 41 | — | `$$E_t r^n_{t+2} = i_t$$` | where, reflecting (5.24), or, with i t = Et π t + 1, | untagged_plausible |  | 133 |
| 42 | 5.25 | `$$r^n_{t+1} = \omega q_{t+1} - q_t.$$` | The point so far: The structure (5.22)-(5.24) can be seen as a way to encode the moving average (5.25) or (5.26) in standard VAR(1) form. This init... | tagged |  | 133 |
| 43 | 5.26 | `$$r^n_{t+1} = i_t + \delta_{k,t+1}$$` | In (5.25) and (5.26) we have quickly | tagged |  | 133 |
| 44 | — | `$$\rho v_{t+1} = v_t + i_t - \pi_{t+1} - \tilde{s}_{t+1} + \delta_{k,t+1}.$$` | Now you know what the β s is doing in (5.23)! With β s = 0, the latent variable setup (5.22)-(5.24) embodies a completely s-shaped surplus process.... | untagged_plausible |  | 134 |
| 45 | — | `$$\omega q_{t+1} = q_t + i_t + \delta_{k,t+1}.$$` | However, we want the model to allow some unexpected inflation. The β s /negationslash= 0 parameter introduces unexpected inflation in a convenient ... | untagged_plausible |  | 134 |
| 46 | — | `$$\Delta E_t \pi_1 - \Delta E_1 r^n_2 = \sum_{j=1}^{\infty} \rho^j \Delta E_1 \left( r^n_{t+j} - \pi_{1+j} \right).$$` | Now, what happens to debt? Debt follows the identity | untagged_plausible |  | 134 |
| 47 | — | `$$\Delta E_1 \pi_1 - \Delta E_1 r^n_2 = \sum_{j=1}^{\infty} \rho^j \Delta E_1 \left( r^n_{t+j} - \pi_{1+j} \right).$$` | Comparing this identity with the latent variable definition (5.23), | untagged_plausible |  | 135 |
| 48 | 5.28 | `$$\tilde{s}_{t+1} = \alpha s_{t}^{v} + u_{s,t+1}$$` | andtheoutcomeforunexpectedinflation(5.27)-(5.28) /Delta1 Et + 1 π t + 1 =-β s ε s , t + 1, we see that in this simple model, in equilibrium, debt v... | tagged |  | 135 |
| 49 | — | `$$\rho v_{t+1}^{s} = v_{t}^{s} + \beta_{s} \varepsilon_{s,t+1} - \tilde{s}_{t+1}$$` | small positive responses on the right-hand side of the graph exactly pay off the initial deficits, ∑ ∞ j = 1 ρ j -1 ˜ s j =-a (ρ) = 0, and there is... | untagged_plausible |  | 135 |


## Section 5.4.1: ADebt Target, and Active versus Passive Fiscal Policy

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 50 | — | `$$\tilde{s}_{t+1} = a(L) \varepsilon_{s,t+1} = \frac{(1 - \rho^{-1} L)\, a_{u}(L) + \beta_{s} \alpha \rho^{-1} L}{1 - (1-\alpha)\,\rho^{-1} L} \varepsilon_{s,t+1}$$` | The v ∗ latent variable allows a deeper intuition, which will also be useful in generalizing the model. For completeness, write the whole model as | untagged_plausible |  | 136 |
| 51 | — | `$$i_{t} = E_{t} \pi_{t+1}$$` | The v ∗ latent variable allows a deeper intuition, which will also be useful in generalizing the model. For completeness, write the whole model as | untagged_plausible |  | 136 |
| 52 | — | `$$a(\rho) = \beta_{s}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 136 |
| 53 | — | `$$a_{u}(L) = \frac{1}{1 - \eta_{s} L}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 136 |
| 54 | — | `$$\tilde{s}_{t+1} = a(L) \varepsilon_{s,t+1}$$` | Equation (5.29) repeats the flexible price model with an interest rate target. Equations (5.30), (5.31), (5.33), and (5.34) jointly describe the ev... | untagged_plausible |  | 136 |
| 55 | 5.29 | `$$\Delta E_{t+1} \pi_{t+1} = -a(\rho) \varepsilon_{s,t+1}$$` | Equation (5.29) repeats the flexible price model with an interest rate target. Equations (5.30), (5.31), (5.33), and (5.34) jointly describe the ev... | tagged |  | 136 |
| 56 | 5.32 | `$$1 - \frac{\alpha \rho^{-1} L}{1 - (1-\alpha)\,\rho^{-1} L} = 1 - \frac{\alpha}{1-\alpha} \left[ \frac{1-\alpha}{1-(1-\alpha)\rho^{-1}L} L + \frac{1-\alpha}{1-(1-\alpha)} L^{2} + \left( \frac{1-\alpha}{1-(1-\alpha)} \right)^{2} L^{3} + \cdots \right]$$` | Equation (5.29) repeats the flexible price model with an interest rate target. Equations (5.30), (5.31), (5.33), and (5.34) jointly describe the ev... | tagged |  | 136 |
| 57 | 5.31 | `$$\rho v_{t+1} = v_{t} + i_{t} - \pi_{t+1} - \tilde{s}_{t+1}$$` | As in the last section, the condition that debt vt does not explode tells us that vt = v ∗ t and /Delta1 Et + 1 π t + 1 = /Delta1 Et + 1 π ∗ t + 1 ... | tagged |  | 136 |
| 58 | — | `$$\rho v_{t+1}^{s} = v_{t}^{s} + \beta_{s} \varepsilon_{s,t+1} - \tilde{s}_{t+1}$$` | Now, you may ask, why do I go through all the trouble of specifying a latent state variable v ∗ t that turns out to be equal to debt, in equilibriu... | untagged_plausible |  | 137 |
| 59 | — | `$$\rho\left(v_{t+1} - v_{t+1}^{s}\right) = \left(v_{t} - v_{t}^{s}\right) - \left(\Delta E_{t+1} \pi_{t+1} + \beta_{s} \varepsilon_{s,t+1}\right),$$` | Now, you may ask, why do I go through all the trouble of specifying a latent state variable v ∗ t that turns out to be equal to debt, in equilibriu... | untagged_plausible |  | 137 |
| 60 | 5.37 | `$$u_{s,t+1} = \eta_{s} u_{s,t} + \varepsilon_{s,t+1}$$` | A deficit, negative ˜ s t + 1, that comes with no inflation in (5.37) raises the value of debt vt + 1. In turn, the higher debt gives rise to large... | tagged |  | 137 |
| 61 | — | `$$\tilde{s}_{t+1} = \left[ 1 - \frac{\alpha \rho^{-1} L}{1 - (1-\alpha)\,\rho^{-1} L} \right] u_{s,t+1} + \beta_{s} \frac{\alpha \rho^{-1}}{1 - (1-\alpha)\,\rho^{-1} L} \varepsilon_{s,t+1}$$` | A deficit, negative ˜ s t + 1, that comes with no inflation in (5.37) raises the value of debt vt + 1. In turn, the higher debt gives rise to large... | untagged_plausible |  | 137 |
| 62 | — | `$$i_{t} = E_{t} \pi_{t+1}$$` | vt = v ∗ t in equilibrium, we have in hand a counterexample: In equilibrium, we see ˜ s t + 1 = α vt + us , t + 1 with α &gt; 0, even though this i... | untagged_plausible |  | 138 |
| 63 | — | `$$\tilde{s}_{t+1} = \alpha v_{t}^{s} + u_{s,t+1}$$` | We can view the government in this model as having an interest rate target i t and an unexpected inflation target /Delta1 Et π ∗ t + 1 . Expected i... | untagged_plausible |  | 138 |
| 64 | 5.30 | `$$\rho v_{t+1}^{s} = v_{t}^{s} - \Delta E_{t+1} \pi_{t+1}^{s} - \tilde{s}_{t+1}$$` | The star variables disappear in equilibrium, and the fiscal and monetary parts of the model separate. With vt = v ∗ t and π t = π ∗ t in equilibriu... | tagged |  | 138 |
| 65 | 5.34 | `$$\tilde{s}_{t+1} = \gamma\, v_{t} + u_{s,t+1}$$` | We can then find the surplus and value of debt from the equilibrium versions of (5.30), (5.31) and (5.34), | tagged |  | 139 |
| 66 | 5.41 | `$$\rho v_{t+1} = v_{t} - \Delta E_{t+1} \pi_{t+1} - \tilde{s}_{t+1}$$` | Equations (5.39)-(5.41) are the system we see, estimate, and simulate. The v and v ∗ business serves one purpose: to understand why unexpected infl... | tagged |  | 139 |


## Section 5.4.2: Active and Passive Policy in a Nonlinear Model

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 67 | — | `$$u_{s,t+1} = \eta_{s} u_{s,t} + \varepsilon_{s,t+1}$$` | The active versus passive policy, α versus γ issues are important and confusing enough that they bear expression in a simple exact nonlinear contex... | untagged_plausible |  | 139 |
| 68 | — | `$$\tilde{s}_{t+1} = \alpha v_{t}^{s} + \gamma\left(v_{t} - v_{t}^{s}\right) + u_{s,t+1}.$$` | Integrating forwards, and assuming perfect foresight for simplicity, | untagged_plausible |  | 140 |
| 69 | 5.44 | `$$i_{t} = E_{t} \pi_{t+1}$$` | The present value formula results when the transversality condition | tagged |  | 140 |
| 70 | — | `$$\Delta E_{t} \pi_{t+1} = -\beta_{s} \varepsilon_{s,t+1}.$$` | holds. Equivalently, turning (5.44) around, | untagged_plausible |  | 140 |
| 71 | — | `$$\tilde{s}_{t+1} = \alpha v_{t} + u_{s,t+1}$$` | For real debt, we interpret this condition as a constraint on surplus processes: To avoid default, or to raise debt in the first place, the governm... | untagged_plausible |  | 140 |
| 72 | 5.43 | `$$\frac{db_{t}}{dt} = rb_{t} - \tilde{s}_{t}.$$` | ˜ s t -rbt , a positive total surplus, a surplus that at least pays interest on outstanding debt, keeps debt bounded. To see these results, substit... | tagged |  | 141 |
| 73 | — | `$$b_{t} = \int_{\tau=0}^{\infty} e^{-r\tau}\, \tilde{s}_{t+\tau}\, d\tau + e^{-rT} b_{t+T}.$$` | To see these results, substitute (5.45) into the flow condition (5.43), yielding | untagged_plausible |  | 141 |
| 74 | — | `$$\tilde{s}_{t} = s_{0,t} + \gamma\, b_{t},$$` | Theresponse γ bt generates endogenously an s-shaped surplus response function, that deficits today are matched by future surpluses. The condition γ... | untagged_plausible |  | 141 |
| 75 | — | `$$\lim_{T \to \infty} e^{-rT} b_{t+T} = 0$$` | With nominal debt, the flow condition is | untagged_plausible |  | 141 |
| 76 | — | `$$b_{t+T} = e^{rT} \left[ b_{t} - \int_{0}^{T} e^{-r\tau}\, \tilde{s}_{t+\tau}\, d\tau \right].$$` | The present value formula results with the transversality condition | untagged_plausible |  | 141 |
| 77 | 5.46 | `$$\frac{B_{t}}{P_{t}} = \int_{0}^{T} e^{-r\tau}\, \tilde{s}_{t+\tau}\, d\tau + e^{-rT} \frac{B_{t+T}}{P_{t+T}}.$$` | Integrating forwards, Equivalently, writing (5.46) as | tagged |  | 142 |
| 78 | — | `$$\frac{B_{t}}{P_{t}} = \int_{\tau=0}^{\infty} e^{-r\tau}\, \tilde{s}_{t+\tau}\, d\tau.$$` | we see that for a given surplus process {˜ s t } , real debt grows at the interest rate, so the transversality condition is violated unless the val... | untagged_plausible |  | 142 |
| 79 | 5.47 | `$$\tilde{s}_{t} - rb_{t},$$` | The transversality condition is a first-order condition for consumer optimization. We conclude that the price level adjusts so that the valuation e... | tagged |  | 142 |
| 80 | — | `$$\frac{db_{t}}{dt} = (r - \gamma)\, b_{t} - s_{0,t}.$$` | Passive policy results if the stream of surpluses adjusts so that (5.47) holds for any price level Pt . Surplus policies that react to debt are one... | untagged_plausible |  | 142 |
| 81 | — | `$$b_{t+T} = e^{(r-\gamma)T} \left[ b_{t} - \int_{\tau=0}^{T} e^{-(r-\gamma)\tau}\, s_{0,t+\tau}\, d\tau \right].$$` | then we have Again integrating forward, | untagged_plausible |  | 142 |
| 82 | — | `$$\tilde{s}_{t} = s_{0,t} + \alpha V_{t}^{s}$$` | This observation looks pretty damning for the fiscal theory, and several authors have interpreted it that way. Don't responsible governments raise ... | untagged_plausible |  | 143 |
| 83 | — | `$$\frac{dV_{t}^{s}}{dt} = rV_{t}^{s} - \tilde{s}_{t}$$` | But active fiscal policy can respond to debt. It need only not respond to arbitrary variation in the price level. Define a price level target P ∗ t... | untagged_plausible |  | 143 |
| 84 | — | `$$\frac{d}{dt}\left(\frac{B_{t}}{P_{t}}\right) = r\left(\frac{B_{t}}{P_{t}}\right) - \tilde{s}_{t}.$$` | while the flow equation remains | untagged_plausible |  | 143 |
| 85 | — | `$$\tilde{s}_{t} = s_{0,t} + \gamma \frac{B_{t}}{P_{t}}, \quad \gamma > 0,$$` | while the flow equation remains | untagged_plausible |  | 143 |
| 86 | — | `$$\frac{d}{dt}\left(\frac{B_{t}}{P_{t}}\right) = s_{0,t} + (r - \gamma) \frac{B_{t}}{P_{t}}.$$` | If α &gt; 0 the latent variable V ∗ t grows more slowly than the interest rate, and if α &gt; r , V ∗ t is bounded. To see this, write | untagged_plausible |  | 143 |
| 87 | — | `$$\frac{B_{t+T}}{P_{t+T}} = e^{(r-\gamma)T} \left[ \frac{B_{t}}{P_{t}} - \int_{\tau=0}^{T} e^{-(r-\gamma)\tau}\, s_{0,t+\tau}\, d\tau \right].$$` | If α &gt; 0 the latent variable V ∗ t grows more slowly than the interest rate, and if α &gt; r , V ∗ t is bounded. To see this, write | untagged_plausible |  | 143 |
| 88 | — | `$$V_{0}^{s} = \frac{B_{0}}{P_{0}^{s}}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 143 |
| 89 | 5.49 | `$$V_{t}^{s} = \int_{0}^{\infty} e^{-r\tau}\, \tilde{s}_{t+\tau}\, d\tau + \lim_{T \to \infty} e^{-rT} V_{t+T} = \int_{0}^{\infty} e^{-r\tau}\, \tilde{s}_{t+\tau}\, d\tau.$$` | Integrating (5.49) forward, then V ∗ t is the present value of surpluses, | tagged |  | 144 |
| 90 | 5.50 | `$$\frac{d}{dt}\left(\frac{B_{t}}{P_{t}} - V_{t}^{s}\right) = r\left(\frac{B_{t}}{P_{t}} - V_{t}^{s}\right)$$` | Differencing (5.49) and (5.50), | tagged |  | 144 |
| 91 | 5.48 | `$$\frac{B_{t}}{P_{t}} = V_{t}^{s}.$$` | then the real value of debt Bt / Pt grows at the interest rate, violating the consumer's transversality condition, unless | tagged |  | 144 |


## Section 5.5: Responses and Rules

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 92 | — | `$$\rho v_{t+1}^{s} = (1 - \alpha) v_{t}^{s} + \beta_{s} \varepsilon_{s,t+1} - u_{s,t+1}$$` | I add monetary and fiscal policy rules to the model, | untagged_plausible |  | 146 |
| 93 | — | `$$i_{t} = \theta_{i\pi}\, \pi_{t} + \theta_{ix}\, x_{t} + u_{it}$$` | To ask what happens if the Fed raises interest rates, it is really not interesting to hold the path of surpluses constant. Surpluses naturally rise... | untagged_plausible |  | 147 |
| 94 | — | `$$\tilde{s}_{t+1} = \theta_{s\pi}\, \pi_{t+1} + \theta_{sx}\, x_{t+1} + \alpha v_{t}^{s} + u_{s,t+1},$$` | Themodel,fromCochrane(2021b),addsfiscalandmonetarypolicyrulestothesticky price model with long-term debt and fiscal theory: | untagged_plausible |  | 147 |
| 95 | — | `$$v_{t+1}^{s} = \frac{\rho^{-1}}{1 - (1-\alpha)\,\rho^{-1} L} \left( \beta_{s} \varepsilon_{s,t+1} - u_{s,t+1} \right).$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 147 |
| 96 | — | `$$\rho v_{t+1} = v_{t} - \Delta E_{t+1} \pi_{t+1} - \tilde{s}_{t+1}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 147 |
| 97 | — | `$$\rho v_{t+1} = v_{t} - \Delta E_{t+1} \pi_{t+1} - \tilde{s}_{t+1}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 147 |
| 98 | — | `$$\Delta E_{t+1} \pi_{t+1}^{s} = -\beta_{s} \varepsilon_{s,t+1}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 147 |
| 99 | — | `$$u_{s,t+1} = \eta_{s} u_{s,t} + \varepsilon_{s,t+1}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 147 |
| 100 | — | `$$x_{t} = E_{t} x_{t+1} - \sigma\left(i_{t} - E_{t} \pi_{t+1}\right)$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 148 |
| 101 | — | `$$\pi_{t} = \beta E_{t} \pi_{t+1} + \kappa x_{t}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 148 |
| 102 | — | `$$i_{t} = \theta_{i\pi}\, \pi_{t} + \theta_{ix}\, x_{t} + u_{it}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 148 |
| 103 | — | `$$\tilde{s}_{t+1} = \theta_{s\pi}\, \pi_{t+1} + \theta_{sx}\, x_{t+1} + \alpha v_{t}^{s} + u_{s,t+1}$$` | The monetary policy rule (5.53) is conventional and straightforward. The Fed raises interest rates in reaction to inflation and to the output gap. ... | untagged_plausible |  | 148 |
| 104 | 5.53 | `$$\rho v_{t+1}^{s} = v_{t}^{s} + r_{t+1}^{n} - \pi_{t+1} - \tilde{s}_{t+1}$$` | The monetary policy rule (5.53) is conventional and straightforward. The Fed raises interest rates in reaction to inflation and to the output gap. ... | tagged |  | 148 |
| 105 | 5.56 | `$$\rho\left(v_{t+1}^{s} - v_{t+1}\right) = \left(v_{t}^{s} - v_{t}\right) - \left(\pi_{t+1}^{s} - \pi_{t+1}\right).$$` | Like the rest of the model, this surplus process can and should be generalized toward realism in many ways. News about future surpluses and histori... | tagged |  | 149 |
| 106 | 5.62 | `$$x_{t} = E_{t} x_{t+1} - \sigma\left(i_{t} - E_{t} \pi_{t+1}\right)$$` | The pair (5.51)-(5.52) has two expectational errors, one to output and one to inflation, but only one forward-looking root. The combination (5.55)-... | tagged |  | 149 |
| 107 | — | `$$\pi_{t} = \beta E_{t} \pi_{t+1} + \kappa x_{t}$$` | While we can feed the computer the entire system (5.51)-(5.62), and it will figure out vt = v ∗ t , π t = π ∗ t along the way, we can also now just... | untagged_plausible |  | 149 |
| 108 | — | `$$i_{t} = \theta_{i\pi}\, \pi_{t} + \theta_{ix}\, x_{t} + u_{it}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 149 |
| 109 | — | `$$u_{i,t+1} = \eta_{i} u_{i,t} + \varepsilon_{i,t+1}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 149 |
| 110 | — | `$$\Delta E_{t+1} \pi_{t+1} = -\beta_{s} \varepsilon_{s,t+1} - \beta_{s}' \varepsilon_{i,t+1}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 149 |
| 111 | — | `$$\tilde{s}_{t+1} = \theta_{s\pi}\, \pi_{t+1} + \theta_{sx}\, x_{t+1} + \alpha v_{t} + u_{s,t+1}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 149 |
| 112 | — | `$$u_{s,t+1} = \eta_{s} u_{s,t} + \varepsilon_{s,t+1}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 149 |
| 113 | — | `$$\rho v_{t+1} = v_{t} + r_{t+1}^{n} - \pi_{t+1} - \tilde{s}_{t+1}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 149 |
| 114 | — | `$$E_{t} r_{t+1}^{n} = i_{t}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 149 |
| 115 | — | `$$\Delta E_{t+1} \pi_{t+1}^{s} = -\tilde{\beta}_{s} \Delta E_{t+1} \tilde{s}_{t+1}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 150 |


## Section 5.5.1: The Unexpected Inflation Parameters

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 116 | 5.58 | `$$\left(v_{t+1} - v_{t+1}^{s}\right) = \rho^{-1}\left(v_{t} - v_{t}^{s}\right) - \rho^{-1}\left(\Delta E_{t+1} \pi_{t+1} - \Delta E_{t+1} \pi_{t+1}^{s}\right).$$` | Asin the simple model, linking the unexpected inflation target directly to policy shocks in (5.57) is a convenient reduced-form simplification but ... | tagged |  | 150 |
| 117 | 5.74 | `$$\frac{\sum_{j=0}^{\infty} \omega^{j} \Delta E_{t} \pi_{t+j}}{\sum_{j=0}^{\infty} \rho^{j} \Delta E_{t} u_{s,t+1}} = 0.4.$$` | and also simplify to θ sx = 0, yielding | tagged |  | 151 |
| 118 | — | `$$\Delta E_{t+1} \tilde{s}_{t+1} = \theta_{s\pi} \Delta E_{t+1} \pi_{t+1} + \varepsilon_{s,t+1}.$$` | Equation (5.74) then implies | untagged_plausible |  | 151 |
| 119 | — | `$$\Delta E_{t+1} \pi_{t+1} = -\tilde{\beta}_{s} \left( \theta_{s\pi} \Delta E_{t+1} \pi_{t+1} + \varepsilon_{s,t+1} \right)$$` | Equation (5.74) then implies | untagged_plausible |  | 151 |


## Section 5.5.2: Deficit Shocks without Policy Rules

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 120 | — | `$$\sum_{j=1}^{\infty} \rho^{j-1} u_{sj} = -1/(1-\rho \eta_{s}) \approx -3.33.$$` | I choose the value of β s , with the weighted inflation identity (3.20) in mind, so that the ω -weighted sum of current and expected future unexpec... | untagged_plausible |  | 152 |


## Section 5.5.3: Deficit Shocks with Policy Rules

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 121 | — | `$$\hat{\imath}_{t+1} = 0.25\,\pi_{t+1} + 1.0\,x_{t+1} + 0.2\,v_t^c + u_{i,t+1}$$` | Next, add fiscal and monetary policy reaction functions. I use values | untagged_plausible |  | 154 |
| 122 | — | `$$u_{i,t+1} = 0.7\,u_{it} + \varepsilon_{i,t+1}$$` | figure 5.7. Responses of the Sticky Price Model to a Fiscal Shock, with Policy Rules | untagged_plausible |  | 154 |
| 123 | — | `$$u_{s,t+1} = 0.5\,u_{s,t} + \varepsilon_{s,t+1}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 154 |
| 124 | — | `$$\beta_1 = 0.14.$$` | Figure 5.7 plots responses that include these policy rules. This plot presents the responses to a deficit shock ε s ,1 =-1, holding constant the mo... | untagged_plausible |  | 154 |
| 125 | — | `$$\rho v_{t+1}^{s} = (1-\alpha) v_{t}^{s} - \Delta E_{t+1} \pi_{t+1}^{s} = u_{s,t+1}$$` | Figure 5.7 plots responses that include these policy rules. This plot presents the responses to a deficit shock ε s ,1 =-1, holding constant the mo... | untagged_plausible |  | 154 |


## Section 5.5.4: Monetary Policy Shocks without Policy Rules

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 126 | 5.75 | `$$\sum_{j=0}^{\infty} \omega^j \Delta E_t \pi_{t+1+j} = 0.$$` | Again, the tricky question in this response is what value of β i to specify. What is the most interesting way to define a monetary policy shock tha... | tagged |  | 156 |


## Section 5.6: Alternative Surplus Processes

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 127 | — | `$$\rho v_{t+1} = (1 - \gamma) v_{t} - \Delta E_{t+1} \pi_{t+1} - u_{s,t+1}.$$` | Identifying the inflation target with actual inflation point by point, and identifying the latent variable v ∗ t with the value of debt point by po... | untagged_plausible |  | 159 |
| 128 | — | `$$i_{t} = \bar{i} + \phi\left(\pi_{t} - \pi_{t}^{*}\right), \quad \phi > 1,$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 159 |
| 129 | — | `$$\rho v_{t+1} = v_{t} - \beta_{s} \varepsilon_{s,t+1} - \tilde{s}_{t+1}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 160 |
| 130 | — | `$$i_t = E_t \pi_{t+1}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 160 |
| 131 | — | `$$u_{s,t+1} = \eta_{s} u_{s,t} + \varepsilon_{s,t+1}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 160 |
| 132 | — | `$$\frac{d}{dt}\left(\frac{B_{t}}{P_{t}}\right) = r\left(\frac{B_{t}}{P_{t}}\right) - \tilde{s}_{t}.$$` | Starting in (5.82) I write a two-component model of the surplus. The surplus has a backed component s ∗ t , and an unbacked component ˆ s t . The b... | untagged_plausible |  | 160 |
| 133 | 5.82 | `$$\lim_{T \to \infty} e^{-rT} \left(\frac{B_{t+T}}{P_{t+T}}\right) = 0.$$` | Starting in (5.82) I write a two-component model of the surplus. The surplus has a backed component s ∗ t , and an unbacked component ˆ s t . The b... | tagged |  | 160 |
| 134 | — | `$$\left(\frac{B_{t+T}}{P_{t+T}}\right) = e^{rT} \left[ \left(\frac{B_{t}}{P_{t}}\right) - \int_{0}^{T} e^{-r\tau}\, \tilde{s}_{t+\tau}\, d\tau \right],$$` | The latent variable structure (5.83)-(5.84) offers a different intuition than before. Here, we can think of the government's 'inflation target' as ... | untagged_plausible |  | 160 |
| 135 | — | `$$\frac{d}{dt} V_{t}^{s} = (r - \alpha)\, V_{t}^{s} - s_{0,t}$$` | You can verify that a (ρ) = 0 for the first term and a (ρ) = 1 /( 1 -ρη ˆ s ) for the second term. Thus, The state variable v ∗ follows | untagged_plausible |  | 160 |
| 136 | — | `$$V_{t+T}^{s} = e^{(r-\alpha)T} \left[ V_{t}^{s} - \int_{\tau=0}^{T} e^{-(r-\alpha)\tau}\, s_{0,t+\tau}\, d\tau \right].$$` | The state variable v ∗ follows | untagged_plausible |  | 160 |
| 137 | — | `$$\rho v_{t+1} = v_t - \Delta E_{t+1} \pi_{t+1} - \tilde{s}_{t+1}$$` | while the value of debt follows | untagged_plausible |  | 161 |
| 138 | — | `$$\tilde{s}_{t+1} = av_t^c + u_{\varepsilon,t+1}$$` | The state variable is not equal to the value of debt, and each value of debt cumulates its own surplus. | untagged_plausible |  | 161 |
| 139 | — | `$$\rho v_{t+1}^c = v_t^c - \tilde{s}_{t+1}$$` | This is a barebones beginning. The point is that one can also construct models of this sort to represent s-shaped surplus processes, and for quanti... | untagged_plausible |  | 161 |


## Section 5.7: Continuous Time

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 140 | — | `$$\tilde{s}_{t+1} = a \left[ E_t \left( r_{t+1}^e - \pi_{t+1} \right) V_t \right] + \theta_{i\pi} \pi_{t+1} + \theta_{ix} x_{t+1} + \cdots + u_{\varepsilon,t+}.$$` | I introduce the simple sticky price model in continuous time. | untagged_plausible |  | 162 |
| 141 | — | `$$dx_t = \sigma\,(i_t - \pi_t)\,dt + d\delta_{x,t}$$` | The models in this section and the following build on Cochrane (2017e) and Sims (2011). Cochrane (2015a) is a short introduction to continuous time... | untagged_plausible |  | 162 |
| 142 | — | `$$d\pi_t = (\rho\,\pi_t - \kappa x_t)\,dt + d\delta_{\pi,t}$$` | I start with a continuous time equivalent of the standard IS and Phillips curve model, with instantaneous debt: | untagged_plausible |  | 162 |
| 143 | — | `$$dp_t = \pi_t\,dt$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 162 |
| 144 | — | `$$dv_t = (rv_t + i_t - \pi_t - \tilde{s}_t)\,dt + d\delta_{v,t}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 162 |
| 145 | — | `$$dx_t = \sigma\,(i_t - \pi_t)\,dt + d\tilde{\delta}_{x,t}$$` | These equations are linearized and all variables are deviations from steady-state. Here dxt , roughly the limit of dxt = xt + /Delta1 -xt , is the ... | untagged_plausible |  | 163 |
| 146 | — | `$$d\pi_t = (\rho\,\pi_t - \kappa x_t)\,dt + d\tilde{\delta}_{\pi,t}$$` | These equations are linearized and all variables are deviations from steady-state. Here dxt , roughly the limit of dxt = xt + /Delta1 -xt , is the ... | untagged_plausible |  | 163 |
| 147 | — | `$$dp_t = \pi_t\,dt$$` | These equations are linearized and all variables are deviations from steady-state. Here dxt , roughly the limit of dxt = xt + /Delta1 -xt , is the ... | untagged_plausible |  | 163 |
| 148 | 5.86 | `$$dv_t = (rv_t + i_t - \pi_t - \tilde{s}_t)\,dt$$` | This is the obvious analogue of the integrated version of the discrete time IS equation, (5.3). Consumption and therefore output are low if future ... | tagged |  | 163 |


## Section 5.7.1: An Analytic Solution

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 149 | — | `$$\rho v_{t+1} = v_{t} + r_{t+1}^{n} - \pi_{t+1} - \tilde{s}_{t+1}$$` | ( d δ 0, d ε 0) at time 0. In the perfect foresight region t &gt; 0, we solve | untagged_plausible |  | 164 |
| 150 | — | `$$E_{t} r_{t+1}^{n} = E_{t} \pi_{t+1}$$` | ( d δ 0, d ε 0) at time 0. In the perfect foresight region t &gt; 0, we solve | untagged_plausible |  | 164 |
| 151 | 5.91 | `$$\Delta E_{t+1} \pi_{t+1} = -\beta_{s} \varepsilon_{s,t+1} - \beta_{s}' \varepsilon_{i,t+1}$$` | The solutions to the pair (5.91)-(5.92) are | tagged |  | 164 |
| 152 | 5.92 | `$$\frac{dx_t}{dt} = \sigma\,(i_t - \pi_t)$$` | The solutions to the pair (5.91)-(5.92) are | tagged |  | 165 |
| 153 | — | `$$\frac{d\pi_t}{dt} = \rho\,\pi_t - \kappa x_t$$` | where | untagged_plausible |  | 165 |
| 154 | 5.93 | `$$\frac{dv_t}{dt} = i_t - \pi_t + rv_t - \tilde{s}_t.$$` | and C 0 is an arbitrary constant. (Algebra in Online Appendix Section A1.7.) As in discrete time, equilibrium inflation is a two-sided average of e... | tagged |  | 165 |
| 155 | 5.95 | `$$\pi_t = C_0 e^{-\lambda_2 t} + \left(\frac{1}{\lambda_1} + \frac{1}{\lambda_2}\right)^{-1} \left[\int_{\tau=0}^{t} e^{-\lambda_2 t} i_\tau\,d\tau + \int_{\tau=t}^{\infty} e^{-\lambda_1 t} i_\tau\,d\tau \right]$$` | This is our usual linearized present value formula. The real value of debt is the present value of surpluses, discounted at the real interest rate.... | tagged |  | 165 |
| 156 | 5.94 | `$$\pi_t = (r + \lambda_2)\left(v_0 - \frac{\tilde{s}_0}{r}\right) e^{-\lambda_2 t} + i_0.$$` | The story and economic mechanism are different than that of a price level jump. In turn, that fact tells us to interpret the price level jumps of t... | tagged |  | 166 |
| 157 | — | `$$\pi_t = (\pi_0 - i_0)\,e^{-\lambda_2 t} + i_0.$$` | The government debt valuation equation (5.95) then becomes | untagged_plausible |  | 166 |
| 158 | — | `$$v_0 = \frac{\tilde{s}_0}{r} + \frac{\pi_0 - i_0}{r + \lambda_2}$$` | With no price level jumps, v 0 is predetermined, so we solve the second equation for π 0 and the first equation gives the path of inflation over ti... | untagged_plausible |  | 166 |
| 159 | — | `$$v_t - \frac{\tilde{s}_0}{r} = \left(v_0 - \frac{\tilde{s}_0}{r}\right) e^{-\lambda_2 t}.$$` | A fiscal shock, a decrease in surplus with no interest rate change, moves the first term but not the second. It results in a transitory rise in inf... | untagged_plausible |  | 166 |
| 160 | 5.96 | `$$\int_{t=0}^{\infty} \pi_t\,dt = (r + \lambda_2)\left(v_0 - \frac{\tilde{s}_0}{r}\right)\int_{t=0}^{\infty} e^{-\lambda_2 t}\,dt = \left(\frac{r}{\lambda_2} + 1\right)\left(v_0 - \frac{\tilde{s}_0}{r}\right),$$` | This is qualitatively different behavior than the discrete time case of Figure 5.1. In that case, we saw inflation rise immediately when the intere... | tagged |  | 167 |


## Section 5.7.2: S-Shaped Surpluses

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 161 | — | `$$\lim_{\kappa \to \infty} \int_{t=0}^{\infty} \pi_t\,dt = v_0 - \frac{\tilde{s}_0}{r}$$` | I add the s-shaped surplus process in continuous time. | untagged_plausible |  | 167 |
| 162 | — | `$$\tilde{s}_t = \left[\frac{\eta + r}{\eta + r - a}\frac{1}{\eta + D} - \frac{\alpha}{\eta + r - a} \frac{1}{(\alpha - r) + D} \right] D\varepsilon_{s,t}$$` | surplus then responds to a state variable v ∗ t , | untagged_plausible |  | 168 |
| 163 | — | `$$\tilde{s}_t = \frac{\eta + r}{\eta + r - a} \int_{\tau=0}^{\infty} e^{-\eta\tau}\,d\varepsilon_{s,t-\tau} - \left(\frac{\alpha}{\eta + r - a} - \alpha\beta_1\right) \int_{\tau=0}^{\infty} e^{-(a-r)\tau}\,d\varepsilon_{s,t-\tau}$$` | surplus then responds to a state variable v ∗ t , | untagged_plausible |  | 168 |
| 164 | — | `$$\tilde{s}_t = av_t^c + u_{s,t}$$` | The state variable v ∗ t is, in equilibrium, the value of debt in a flexible price version of the model, featuring a constant real rate r and allow... | untagged_plausible |  | 168 |
| 165 | — | `$$dv_t^c = (rv_t^c + \beta_1 d\varepsilon_{s,t} - \tilde{s}_t)\,dt$$` | The state variable v ∗ t is, in equilibrium, the value of debt in a flexible price version of the model, featuring a constant real rate r and allow... | untagged_plausible |  | 168 |
| 166 | — | `$$du_{s,t} = \eta\,u_{s,t}\,dt + d\varepsilon_{s,t}.$$` | Solving (below), the implied surplus process is the difference between two AR(1) processes. In operator notation with D = d / dt : | untagged_plausible |  | 168 |
| 167 | 5.97 | `$$u_{s,t} = \int_{\tau=0}^{\infty} e^{-\eta\tau}\,d\varepsilon_{s,t-\tau}.$$` | or explicitly, | tagged |  | 168 |
| 168 | 5.100 | `$$\tilde{s}_t = av_t^c + u_t$$` | As in discrete time, we can regard the moving average representation (5.101) as primitive, or we can regard the government as 'reacting to' the sta... | tagged |  | 169 |
| 169 | — | `$$u_t = \frac{1}{\eta + D} D\varepsilon_{s,t}$$` | Hansen-Sargent prediction formulas capture present values in continuous time as well. If we write the surplus moving average such as (5.100) in ope... | untagged_plausible |  | 169 |
| 170 | — | `$$Dv_t^c = rv_t^c + \beta_1 D\varepsilon_{s,t} - \tilde{s}_t$$` | then The shock, loosely speaking Et + /Delta1 -Et of the present value, is given by | untagged_plausible |  | 169 |
| 171 | — | `$$\frac{\Delta_t(1/P_t)}{1/P_t} = \left[\frac{d(1/P_t)}{1/P_t} - \frac{E_t d(1/P_t)}{1/P_t}\right] = -\mathcal{L}(r)\,d\varepsilon_{s,t} = \beta_1 d\varepsilon_{s,t}.$$` | which in this case is just L ( r ) =-β s . Here I use the notation /Delta1 t ( xt ) = dxt -Et ( dxt ) to denote an innovation in continuous time, e... | untagged_plausible |  | 169 |
| 172 | 5.101 | `$$Dv_t^c = -(a - r)v_t^c + \beta_1 D\varepsilon_{s,t} - u_t$$` | L ( r ) is the continuous time equivalent of a (ρ) . With β s = 0, deficits are fully repaid. | tagged |  | 169 |
| 173 | — | `$$dq_t = \left[(r + \omega)\,q_t + i_t\right]\,dt + d\delta_{q,t}$$` | To derive (5.101), as in discrete time, first substitute (5.97) in (5.98) to find the v ∗ t process, then substitute back in to (5.97) to find the ... | untagged_plausible |  | 170 |
| 174 | — | `$$dv_t = (rv_t + i_t - \pi_t - \tilde{s}_t)\,dt + d\delta_{q,t}$$` | To derive (5.101), as in discrete time, first substitute (5.97) in (5.98) to find the v ∗ t process, then substitute back in to (5.97) to find the ... | untagged_plausible |  | 170 |
| 175 | 5.104 | `$$di_t = -\zeta_i \left[i_t - (\theta_{i\pi}\,\pi_t + \theta_{ix}\,x_t + u_{i,t})\right]\,dt + \theta_{iq}\,d\varepsilon_{i,t}$$` | where, loosely, Dxt ≡ ( 1 / dt ) dxt , and dxt is the forward differential operator. First eliminate ˜ s t in (5.104), | tagged |  | 170 |
| 176 | 5.102 | `$$\tilde{s}_t = \theta_{s\pi}\,\pi_t + \theta_{sx}\,x_t + av_t^c + u_{s,t}$$` | First eliminate ˜ s t in (5.104), | tagged |  | 170 |
| 177 | — | `$$dv_t^c = (rv_t^c + i_t - \pi_t^e - \tilde{s}_t)\,dt + (r + \omega)\,d\delta_{q,t}$$` | Then, substituting back in (5.102), | untagged_plausible |  | 170 |
| 178 | — | `$$E_t\,d\pi_t^e = E_t\,d\pi_t$$` | Then, substituting back in (5.102), | untagged_plausible |  | 170 |
| 179 | — | `$$d\pi_t^e - E_t d\pi_t^e = -\beta_1 d\varepsilon_{s,t} - \beta_\pi d\varepsilon_{\pi,t}$$` | Decomposing the last expression by partial fractions, | untagged_plausible |  | 170 |


## Section 5.7.3: Long-Term Debt and Policy Rules

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 180 | — | `$$i_t = (1 - \zeta_i) i_{t-1} + \zeta_i \left( \theta_{i\pi} \pi_t + \theta_{ix} x_t \right) + \zeta_i u_{i,t} + \theta_{i\rho} \varepsilon_{i,t}$$` | I add long-term debt and monetary and fiscal policy rules to the model. Next, I add long-term bonds and monetary and fiscal policy rules, mirroring... | untagged_plausible |  | 171 |
| 181 | — | `$$i_t = (1 - \zeta_i) i_{t-1} + \zeta_i (\theta_{i\pi} \pi_t + \theta_{ix} x_t) + \zeta_i u_{i,t} + \theta_{i\rho} \varepsilon_{i,t}$$` | Next, I add long-term bonds and monetary and fiscal policy rules, mirroring the discrete time treatment. The model becomes | untagged_plausible |  | 171 |
| 182 | — | `$$i_t - i_{t-1} = -\zeta_i \left[ i_t - (\theta_{i\pi} \pi_t + \theta_{ix} x_t + a_{i,t}) \right] + \theta_{i\rho} \varepsilon_t$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 171 |
| 183 | — | `$$u_{i,t+1} - u_{i,t} = -\eta_i u_{i,t} + \varepsilon_{i,t}.$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 171 |
| 184 | — | `$$u_{i,t+1} = (1 - \eta_i) u_{i,t} + \varepsilon_{i,t}.$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 171 |
| 185 | — | `$$di_t = -\zeta_i \left[ i_t - (\theta_{i\pi} \pi_t + \theta_{ix} x_t) \right] dt + d\varepsilon_{i,t}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 171 |
| 186 | — | `$$di_t = -\psi_i (i_t - \theta_{i\pi} \pi_t) dt$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 171 |
| 187 | — | `$$d\left(v_t^* - v_t\right) = \left[ -\left(\pi_t^* - \pi_t\right) + r\left(v_t^* - v_t\right) \right] dt.$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 172 |
| 188 | — | `$$\tilde{s}_t = \theta_{s\pi} \pi_t + \theta_{sx} x_t + a_{s,t} + u_{s,t}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 172 |
| 189 | — | `$$d\delta_{v,t} = -\beta_f d\varepsilon_{i,t} - \beta_f d\varepsilon_{s,t}.$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 172 |
| 190 | — | `$$dx_t = Ax_t dt + Bd\varepsilon_t + Cd\delta_t,$$` | Again, the equations are linearized and all variables in the model are deviations from steady-state with π = 0, i = r , ˜ s = rv . | untagged_plausible |  | 172 |
| 191 | — | `$$d \left( v_t^* - v_t \right) = \left[ -\left( \pi_t^* - \pi_t \right) + r \left( v_t^* - v_t \right) \right] dt.$$` | Again, the equations are linearized and all variables in the model are deviations from steady-state with π = 0, i = r , ˜ s = rv . | untagged_plausible |  | 172 |
| 192 | — | `$$dx_t = Ax_t \, dt + B d\varepsilon_t + C d\delta_t,$$` | Equation (5.105) derives from the linearized bond pricing equation (3.48), I use a geometric maturity structure as described in Section 3.6.3. A bo... | untagged_plausible |  | 172 |
| 193 | — | `$$E_{t} r_{t+1}^{n} = i_{t}$$` | I impose the expectations hypothesis so that Et ( dR n t ) = i t , and I denote the unexpected bond price | untagged_plausible |  | 172 |
| 194 | 5.106 | `$$V_t = \frac{Q_t^{(\infty)} B_t}{P_t} = \int_{\tau=0}^{\infty} e^{-\int_0^\tau r_{s+u,t} du} \hat{s}_t \, d\tau.$$` | In steady-state, dR n t = rdt and q = 1. The model describes deviations from steady-state while (3.48) describes the actual variables, so the rdt a... | tagged |  | 173 |
| 195 | 5.112 | `$$r_{t+1}^{n} = \omega q_{t+1} - q_{t}$$` | I make the same substitution (5.114). I drop rdt to take deviations from steady-state. Debt grows with the real interest rate, and declines with pr... | tagged |  | 173 |
| 196 | 5.107 | `$$u_{i,t+1} = \eta_{i} u_{i,t} + \varepsilon_{i,t+1}$$` | This is equivalent to a rule with a lagged interest rate and a serially correlated disturbance, | tagged |  | 173 |
| 197 | — | `$$u_{s,t+1} = \eta_{s} u_{s,t} + \varepsilon_{s,t+1}.$$` | I add a direct impact of the shock d ε i , t in (5.107). Without it, the interest rate itself does not jump or have diffusions. The federal funds r... | untagged_plausible |  | 173 |
| 198 | — | `$$r_{t+1}^{n} = \omega q_{t+1} - q_{t}.$$` | Apartial-adjustment dynamic formulation is important in continuous time. Recall the discrete-time flexible-price model with a monetary policy rule ... | untagged_plausible |  | 173 |
| 199 | — | `$$\Delta E_{t+1} \pi_{t+1} = -\frac{\tilde{\beta}_{s}}{1 + \tilde{\beta}_{s} \theta_{s\pi}} \varepsilon_{s,t+1} = -\beta_{s} (\theta_{s\pi}) \varepsilon_{s,t+1}.$$` | Apartial-adjustment dynamic formulation is important in continuous time. Recall the discrete-time flexible-price model with a monetary policy rule ... | untagged_plausible |  | 173 |
| 200 | — | `$$\tilde{s}_t = \tilde{s}_t^c + \tilde{s}_t$$` | together with i t = π t , we have and thus | untagged_plausible |  | 174 |
| 201 | 5.109 | `$$\tilde{s}_t = u_{\varepsilon,t+1}$$` | Equation (5.111) expresses the relation between the inflation innovation and innovations in the structural shocks of the model. As in discrete time... | tagged |  | 174 |
| 202 | 5.111 | `$$\tilde{s}_{t+1} = \frac{(1-\rho^{-1}L)}{\left[1-(1-a)\,\rho^{-1}L\right]} \frac{1}{(1-\eta_\varepsilon L)} \varepsilon_{\varepsilon,t+1} + \frac{1}{(1-\eta_\varepsilon L)} \varepsilon_{\varepsilon,t+1}$$` | Thetransversality condition ruling out debt explosions then implies vt = v ∗ t and π t = π ∗ t . Wecan now simplify equations (5.108)-(5.111) to el... | tagged |  | 175 |
| 203 | 5.90 | `$$\Delta E_{t+1} \pi_{t+1} = -\frac{1}{1-\rho\eta_\varepsilon} \varepsilon_{\varepsilon,t+1}.$$` | Thepricelevel does not jump. Inflation, driving real discount rate changes, brings the present value relation in line. As pricing frictions are rem... | tagged |  | 175 |
| 204 | — | `$$\int_{t=0}^{\infty} e^{-(r+\omega)t} \pi_t \, dt = -\int_{\tau=0}^{\infty} e^{-r\tau} \tilde{s}_t \, dt + \int_{\tau=0}^{\infty} \left( e^{-r\tau} - e^{-(r+\omega)\tau} \right) (i_t - \pi_t) \, d\tau.$$` | The smooth frictionless limit means that the simple frictionless models provide a useful approximation. The frictionless model generates a downward... | untagged_plausible |  | 176 |


## Section 5.7.5: Monetary-Fiscal Coordination

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 205 | — | `$$v_{t+1}^c = -\frac{\rho^{-1}}{\left[1-(1-a)\,\rho^{-1}L\right](1-\eta_\varepsilon L)} \varepsilon_{\varepsilon,t+1} = E_{t+1} \sum_{j=0}^{\infty} \mu^j \tilde{s}_{t+1+j}$$` | Despite low price stickiness, the real interest rate rises substantially for four years. To better understand the mechanisms, Table 5.2 presents th... | untagged_plausible |  | 178 |
| 206 | — | `$$di_t = -\zeta_i (i_t - \theta_{i\pi} \pi_t - \theta_{ix} x_t) \, dt + d\varepsilon_{i,t}$$` | Sims (2011) is a model of this form that illustrates the sorts of steps one can take toward realism by including standard elements of DSGE models. ... | untagged_plausible |  | 180 |
| 207 | — | `$$d\pi_t = (\sigma \pi_t - \kappa x_t) \, dt + d\delta_{\pi,t}$$` | Sims (2011) is a model of this form that illustrates the sorts of steps one can take toward realism by including standard elements of DSGE models. ... | untagged_plausible |  | 180 |
| 208 | — | `$$dq_t = (r q_t + v_t) \, dt + d\delta_{q,t}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 180 |
| 209 | — | `$$d\tilde{s}_t = \theta_{sx} \tilde{x}_t \, dt + d\varepsilon_{s,t}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 180 |
| 210 | — | `$$v_{t+1} = \frac{\eta_\varepsilon}{(1-\rho\eta_\varepsilon)} \frac{1}{(1-\eta_\varepsilon L)} \varepsilon_{\tilde{s},t+1} + \frac{\rho^{-1}}{\left[1-(1-a)\,\rho^{-1}L\right](1-\eta_\varepsilon L)} \varepsilon_{\varepsilon,t+1}$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 181 |
| 211 | — | `$$v_{t+1} = E_{t+1} \sum_{j=0}^{\infty} \rho^j \tilde{s}_{t+1+j} + E_{t+1} \sum_{j=0}^{\infty} \rho^j \tilde{s}_{t+1+j}^c$$` | [NEEDS DESCRIPTION] | untagged_plausible |  | 181 |
| 212 | — | `$$di_t = d\varepsilon_{i,t}$$` | Equation (5.118) is a monetary policy rule. Sims specifies that the policy rule reacts to output gap growth, dit = . . . θ i ˙ x ˙ xt . . . . I use... | untagged_plausible |  | 181 |
| 213 | 5.118 | `$$d\tilde{s}_t = d\varepsilon_{s,t}$$` | Equation (5.118) is a monetary policy rule. Sims specifies that the policy rule reacts to output gap growth, dit = . . . θ i ˙ x ˙ xt . . . . I use... | tagged |  | 181 |
