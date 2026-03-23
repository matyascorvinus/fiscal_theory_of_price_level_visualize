# Chapter 20: The Zero Bound

**Lines**: 11632–11866 | **Pages**: 458–477 | **Equations**: 2 tagged, 16 untagged plausible, 0 untagged suspect | **Decoded**: 17/18 | **Viz keys**: 0



## Section 20.2.1: Removing Sunspots?

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 1 | — | `$$x_t = -\sigma(i_t - E_t \pi_{t+1} - u_{xt})$$` | One could use the future selection scheme to argue that the new-Keynesian model does not, after all, predict sunspot volatility at the zero bound. ... | untagged_plausible |  | 463 |
| 2 | — | `$$\pi_t = E_t \pi_{t+1} + \kappa x_t$$` | One could use the future selection scheme to argue that the new-Keynesian model does not, after all, predict sunspot volatility at the zero bound. ... | untagged_plausible |  | 463 |
| 3 | — | `$$i_t = \max\left[\pi^* + \phi(\pi_t - \pi^*), 0\right].$$` | I call ur , t a 'natural rate' disturbance. One can model this disturbance as an increase in impatience, leading to a desire to save, perhaps due t... | untagged_plausible |  | 463 |
| 4 | — | `$$\max\left[\pi^* + \phi\left(\pi_t - \pi^*\right), 0\right] = -\frac{\sigma}{1+\sigma\kappa} \pi_t + \left(\frac{1+\sigma\kappa}{\sigma\kappa}\right) E_t \pi_{t+1} + u_{xt},$$` | ThismodelexhibitsapiecewiselinearversionofthedynamicsofFigure16.2. (Thismodel comes from Cochrane (2018), which has more detail.) Eliminating xt , ... | untagged_plausible |  | 464 |
| 5 | — | `$$E_t \pi_{t+1} = \frac{1}{1+\sigma\kappa} \pi_t - \frac{\sigma\kappa}{1+\sigma\kappa} u_{xt}$$` | or, more clearly, and | untagged_plausible |  | 464 |
| 6 | — | `$$E_t \pi_{t+1} - \pi^* = \frac{1+\phi\sigma\kappa}{1+\sigma\kappa} \left(\pi_t - \pi^*\right) - \frac{\sigma\kappa}{1+\sigma\kappa} u_{xt}$$` | With ur , t = 0, there is a stable steady-state at π = 0, where the inflation phase diagram has slope less than one, and an unstable locally determ... | untagged_plausible |  | 464 |
| 7 | — | `$$\frac{dx_t}{dt} = \sigma(i_t - \pi_t - u_{xt})$$` | With ur , t = 0, there is a stable steady-state at π = 0, where the inflation phase diagram has slope less than one, and an unstable locally determ... | untagged_plausible |  | 464 |


## Section 20.2.2: Deflation Jump

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 8 | — | `$$\frac{d\pi_t}{dt} = \rho\pi_t - \kappa(x_t + g_t).$$` | Figure 20.3 illustrates a predictive failure of this model. It predicts a jump to deflation at t = 0 when the shock hits, which then rapidly improv... | untagged_plausible |  | 466 |
| 9 | — | `$$i_t = i_t^* + \phi(\pi_t - \pi_t^*)$$` | To display this behavior and other features of the model more carefully, I use the continuous time model from Section 5.7. The model comes from Wer... | untagged_plausible |  | 466 |
| 10 | 20.6 | `$$\pi_t = Ce^{-\lambda^f t} + \frac{1}{\lambda^f + \lambda^s} \left[ \int_t^\infty e^{-\lambda^f(u-t)} z_u du + \int_t^\infty e^{-\lambda^s(v-t)} z_v dv \right],$$` | Here, ur , t is the natural rate, and gt is a Phillips curve disturbance discussed below. Among other purposes we will verify that the analysis of ... | tagged |  | 466 |
| 11 | — | `$$z_t \equiv \kappa\sigma(i_t - r_t) + \kappa \frac{dg_t}{dt}$$` | where and | untagged_plausible |  | 466 |
| 12 | — | `$$\lambda^f = \frac{1}{2}\left(\sqrt{\rho^2 + 4\kappa\sigma + \rho}\right); \quad \lambda^s = \frac{1}{2}\left(\sqrt{\rho^2 + 4\kappa\sigma - \rho}\right),$$` | where and | untagged_plausible |  | 467 |
| 13 | — | `$$\kappa x_t = -\kappa g_t + \lambda^f C e^{-\lambda^f t} + \frac{1}{\lambda^f + \lambda^s} \left[ \lambda^f \int_t^\infty e^{-\lambda^f(u-t)} z_u du - \lambda^s \int_t^\infty e^{-\lambda^s(v-t)} z_v dv \right].$$` | where and | untagged_plausible |  | 467 |
| 14 | — | `$$\frac{d\pi_t}{dt} = \rho\pi_t - \kappa(x_t + g_t),$$` | From (17.2), then, the output gap follows | untagged_plausible |  | 467 |


## Section 20.2.5: Magical Multipliers and Bastiat Banished

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 15 | — | `$$x_t = -\int_{s=0}^\infty \frac{dx_{t+s}}{ds} ds = -\int_0^\infty \sigma(i_{t+s} - u_{x,t+s} - \pi_{t+s}) ds.$$` | The new-Keynesian equilibrium choice has additional puzzling-or tantalizing, depending on your tastes-predictions. Government spending, even if tot... | untagged_plausible |  | 472 |
| 16 | 20.5 | `$$x_t = ME_t x_{t+1} - \sigma(i_t - E_t \pi_{t+1})$$` | FollowingWerning(2012)andWieland(2019), thevariable gt canrepresent government spending. It also can represent deliberate destruction of capital or... | tagged |  | 472 |


## Section 20.2.6: Literature and Patches

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 17 | — | `$$\pi_t = M^f \beta E_t \pi_{t+1} + \kappa x_t$$` | At heart, as I digest them, these modifications move the new-Keynesian model back toward the old-Keynesian model with dynamics that are stable back... | untagged_plausible |  | 474 |
| 18 | — | `<!-- formula-not-decoded (line 11866) -->` | Gabaix (2020) is an excellent and concrete example. Gabaix uses a model of rational inattention to argue that people and firms pay less attention t... | untagged_plausible |  | 474 |
