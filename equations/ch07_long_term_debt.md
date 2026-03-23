# Chapter 7: Long-Term Debt Dynamics

**Lines**: 5881–6339 | **Pages**: 211–234 | **Equations**: 8 tagged, 27 untagged plausible, 0 untagged suspect | **Decoded**: 35/35 | **Viz keys**: 0



## Section 7.1: Forward Guidance and Bond Price Targets

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 1 | — | `$$\frac{B_{t-1}^{(t)}}{P_t} = s_t + \sum_{j=1}^{\infty} \beta^j \left(B_t^{(t+j)} - B_{t-1}^{(t+j)}\right) E_t\left(\frac{1}{P_{t+j}}\right),$$` | mechanism eventually loses its power altogether once the guidance period exceeds the longest outstanding bond maturities. To see these points, supp... | untagged_plausible |  | 212 |
| 2 | — | `$$\sum_{j=0}^{\infty} \beta^j B_{t-1}^{(t+j)} E_t\left(\frac{1}{P_{t+j}}\right) = E_t \sum_{j=0}^{\infty} \beta^j s_{t+j}$$` | only the second term in the numerator on the left-hand side is affected by this forward guidance shock. Furthermore, for a given interest rate rise... | untagged_plausible |  | 212 |


## Section 7.2: Bond Quantities

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 3 | — | `$$\frac{\sum_{j=0}^{T} Q_0^{(j)} B_{-1}^{(j)} + \sum_{k=T+1}^{\infty} Q_0^{(k)} B_{-1}^{(k)}}{P_0} = E_0 \sum_{j=0}^{\infty} \beta^j s_j,$$` | What are the effects of long-term bond sales on the sequence of prices, given surpluses? What is the effect of surplus shocks on the sequence of pr... | untagged_plausible |  | 213 |
| 4 | — | `$$Q_0^{(T+j)} = \frac{1}{(1+r)^T} \cdot \frac{1}{(1+i)^j} > \frac{1}{(1+i)^{T+j}}.$$` | or present value conditions | untagged_plausible |  | 213 |


## Section 7.2.1: Maturing Debt and a Buffer

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 5 | — | `$$\frac{B_{t-1}^{(t)}}{P_t} = s_t + \sum_{j=1}^{\infty} \beta^j \left(B_t^{(t+j)} - B_{t-1}^{(t+j)}\right) E_t\left(\frac{1}{P_{t+j}}\right)$$` | I start with a simple case: Turn off sales or repurchases, the right-hand side of the flow condition (7.4). The government pays off outstanding lon... | untagged_plausible |  | 214 |
| 6 | 7.6 | `$$B_{t-1}^{(1)} = P_t s_t + \sum_{j=1}^{\infty} Q_t^{(t+j)} \left(B_t^{(t+j)} - B_{t-1}^{(t+j)}\right),$$` | Thereis still a full spectrum of bonds outstanding, { B ( t + j ) t -1 } at each date. Their presence just doesn't affect the price level until the... | tagged |  | 214 |


## Section 7.2.2: Intertemporal Linkages, Runs, and Defaults

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 7 | — | `$$\frac{\sum_{j=0}^{\infty} Q_t^{(t+j)} B_{t-1}^{(t+j)}}{P_t} = \sum_{j=0}^{\infty} \beta^j B_{t-1}^{(t+j)} E_t\left(\frac{1}{P_{t+j}}\right) = E_t \sum_{j=0}^{\infty} \beta^j s_{t+j}$$` | Figure 7.3 reminds us of the mechanics of short-term debt, in contrast to Figure 7.2. In this case, money printed to redeem bonds each day is soake... | untagged_plausible |  | 216 |
| 8 | — | `$$\frac{\sum_{j=0}^{\infty} Q_t^{(t+j)} B_t^{(t+j)}}{P_t} = E_t \sum_{j=0}^{\infty} \beta^j s_{t+j}$$` | they realize that disappointing revenue from bond sales at T -1 (the second term) will lead to a greater price level at time T -1. Working backward... | untagged_plausible |  | 216 |


## Section 7.3: Bond Sales and Bond Price Targets

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 9 | — | `$$\frac{B_{t-2}^{(T-1)}}{P_{T-2}} = s_{T-1} + E_{T-1}\left(\frac{B_{t-1}^{(T)}}{P_T}\right) = s_{T-1} + E_{T-1}(\beta s_T),$$` | The t = 0 flow condition is now | untagged_plausible |  | 218 |
| 10 | — | `$$Q_t^{(t+j)} = E_t\left(\beta^j \frac{P_t}{P_{t+j}}\right)$$` | Weneedto find bond prices Q ( j ) 0 . After the time 0 bond sales, the situation is the same as with outstanding debt, in that each subsequent peri... | untagged_plausible |  | 218 |
| 11 | — | `$$\frac{B_{t-1}^{(t)}}{P_t} = \frac{B_t^{(t)}}{P_t} = s_t.$$` | and hence bond prices and the revenue from bond sales are | untagged_plausible |  | 219 |
| 12 | 7.11 | `$$\frac{B_{-1}^{(0)}}{P_0} = s_0 + \sum_{j=1}^{\infty} \beta^j \frac{\left(B_0^{(j)} - \bar{B}_{-1}^{(j)}\right)}{B_0^{(j)}} E_0(s_j).$$` | and hence bond prices and the revenue from bond sales are | tagged |  | 219 |
| 13 | 7.8 | `$$\frac{B_{-1}^{(0)}}{P_0} = s_0 + \sum_{j=1}^{\infty} \beta^j E_0(s_j).$$` | Equation (7.11) tells us that if surpluses are fixed, the total end-of-period real value of date j debt is independent of the total amount. Substit... | tagged |  | 219 |


## Section 7.3.1: No Outstanding Debt

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 14 | 7.12 | `$$p = B^{-1} R s.$$` | Start with the case that no long-term debt is outstanding, so B ( j ) -1 = 0 for j &gt; 0. Equation (7.12) reduces to | tagged |  | 219 |


## Section 7.3.2: Outstanding Debt

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 15 | — | `$$W_t^{(1)} = A_t^{(t+1)}$$` | This debt operation adds a second important element of quantitative easing or tightening. Now a long-term debt purchase at time 0 stimulates inflat... | untagged_plausible |  | 221 |


## Section 7.4: AGeneral Formula

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 16 | — | `$$\frac{B_{-1}^{(0)}}{P_{-1}} \Delta E_0 \left(\frac{P_{-1}}{P_0}\right) = \Delta E_0 s_0 + \sum_{j=1}^{\infty} \beta^j \Delta E_0 + \left[\frac{B_0^{(j)} - \bar{B}_{-1}^{(j)}}{B_0^{(j)}}\right]$$` | I display a general formula for finding the price level Pt given paths of debt { B ( t + j ) t } and surpluses { s t } . Again, our task is to solv... | untagged_plausible |  | 222 |
| 17 | — | `$$W_t^{(2)} = A_{t+1}^{(t+2)} W_t^{(1)} + A_t^{(t+2)}$$` | or present value relations | untagged_plausible |  | 222 |
| 18 | 7.15 | `$$W_t^{(3)} = A_{t+2}^{(t+3)} W_t^{(2)} + A_{t+1}^{(t+3)} W_t^{(1)} + A_t^{(t+3)}$$` | for { Pt } on one side and all the { B } and { s } on the other side. The problem is not mathematically difficult. These are linear equations. Supp... | tagged |  | 222 |
| 19 | — | `$$W_t^{(j)} = \sum_{k=1}^{j} A_{t+k}^{(t+j)} W_t^{(k-1)}.$$` | Wecould write this equation as and hence write its solution as | untagged_plausible |  | 222 |
| 20 | — | `$$\frac{B_{t-1}^{(t)}}{P_t} = s_t + \sum_{j=1}^{\infty} \beta^j E_t\left(\frac{1}{P_{t+j}}\right) \left(B_t^{(t+j)} - B_{t-1}^{(t+j)}\right)$$` | Wecould write this equation as and hence write its solution as | untagged_plausible |  | 223 |
| 21 | — | `$$\sum_{j=0}^{\infty} \beta^j E_t\left(\frac{1}{P_{t+j}}\right) B_{t-1}^{(t+j)} = E_t \sum_{j=0}^{\infty} \beta^j s_{t+j}$$` | My best attempt at a pretty formula, from Cochrane (2001), has again the form of a weighted present value: | untagged_plausible |  | 223 |
| 22 | — | `$$\begin{bmatrix} B_{-1}^{(0)} & B_{-1}^{(1)} & \beta^2 B_{-1}^{(2)} & \cdots \\ B_0^{(1)} & B_0^{(2)} & \beta^2 B_0^{(2)} & \cdots \\ & B_1^{(2)} & B_1^{(3)} & \cdots \\ & & B_2^{(3)} & \cdots \end{bmatrix} \begin{bmatrix} 1/P_0 \\ 1/P_1 \\ 1/P_2 \\ 1/P_3 \\ \vdots \end{bmatrix} = \begin{bmatrix} 1 & \beta & \beta^2 & \cdots \\ & 1 & \beta & \cdots \\ & & 1 & \cdots \\ & & & \ddots \end{bmatrix} \begin{bmatrix} s_0 \\ s_1 \\ s_2 \\ \vdots \end{bmatrix}$$` | The weights are defined recursively. Start by defining the fraction of time t + j debt sold at time t , Then, the weights are | untagged_plausible |  | 223 |
| 23 | — | `$$Bp = Rs$$` | Then, the weights are | untagged_plausible |  | 223 |


## Section 7.5: Constraints on Policy

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 24 | — | `$$\frac{B_{t-1}^{(t)}}{P_t} = E_t \sum_{j=0}^{\infty} \beta^j W_t^{(j)} s_{t+j}.$$` | The present value condition at time 0 | untagged_plausible |  | 224 |
| 25 | — | `$$A_t^{(t+j)} = \frac{B_t^{(t+j)} - B_{t-1}^{(t+j)}}{B_{t+j-1}^{(t+j)}}.$$` | price level paths inconsistent with this formula. Debt policy can raise or lower P 0 in particular, by accepting contrary movements in future price... | untagged_plausible |  | 224 |
| 26 | 7.18 | `$$W_t^{(0)} = 1$$` | is independent of the quantity of debt B ( j ) 0 . What price level paths can debt policy-changes in debt without changes in surplusesaccomplish? T... | tagged |  | 224 |
| 27 | — | `$$\frac{\sum_{j=1}^{\infty} B_{-1}^{(j)} Q_{-1}^{(j)}}{P_0} = \sum_{j=1}^{\infty} \beta^j B_{-1}^{(j)} E_0\left(\frac{1}{P_j}\right) = E_0 \sum_{j=1}^{\infty} \beta^j s_j$$` | To prove existence of a debt policy that achieves a price level path, we can just give an example. To show there are multiple debt policies that su... | untagged_plausible |  | 225 |
| 28 | — | `$$\frac{\sum_{j=0}^{\infty} Q_0^{(j)} B_0^{(j)}}{P_0} = \sum_{j=0}^{\infty} \beta^j B_0^{(j)} E_0\left(\frac{1}{P_j}\right) = E_0 \sum_{j=0}^{\infty} \beta^j s_j.$$` | quantity to set P 1, P 2, etc. as desired via | untagged_plausible |  | 225 |
| 29 | — | `$$\frac{B_{-1}^{(0)}}{P_t} = E_t \sum_{k=0}^{\infty} \beta^k s_{t+k}.$$` | Section 7.2.1 showed how long-term debt can be a passive buffer, absorbing surplus shocksintothepriceofbondsratherthanthepricelevel, andtherebypost... | untagged_plausible |  | 226 |


## Section 7.6.1: QEwith a Separate Treasury and Central Bank

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 30 | — | `$$\sum_{j=0}^{\infty} \beta^{\omega j} \frac{B}{P} = \frac{B}{P} \frac{1}{1 - \beta \omega} = \frac{1}{1 - \beta^s}.$$` | Suppose the Treasury keeps a geometric maturity structure B ( t + j ) t -1 = ω j Bt -1. Suppose the central bank adjusts this structure by selling ... | untagged_plausible |  | 228 |
| 31 | — | `$$\tilde{B}_t^{(0)} = B_0^{(0)} = \bar{B}_{-1}^{(j)}, \quad i = 1, 2, 3 \ldots$$` | Suppose that the Treasury keeps this nominal debt quantity unchanged so Bt = B -1 = B , and all adjustments come from the central bank's Mt and ˜ B... | untagged_plausible |  | 228 |
| 32 | 7.22 | `$$\frac{M_{t-1}^{(0)}}{P_t} + \sum_{j=1}^{\infty} \beta^{j-1} \omega^{j-1} \frac{\tilde{B}^{(j)}}{P_j} = \frac{1}{1 - \beta \omega} \frac{B}{P} = \frac{1}{1 - \beta^s}.$$` | This is the central bank's quantitative-easing intervention. In addition, the central bank maintains a one-period interest rate target by reserve s... | tagged |  | 228 |
| 33 | — | `$$\frac{M_{t-1}^{(0)}}{P_t} \frac{P}{B} + \sum_{j=1}^{\infty} \beta^{j-1} \left(\omega^{j-1} + \frac{\tilde{B}_0^{(j)}}{B}\right) \frac{P}{P_j} = \frac{1}{1 - \beta \omega} \frac{P}{P}.$$` | Using (7.22), we can write this present value relation as | untagged_plausible |  | 228 |
| 34 | 7.23 | `$$\sum_{j=0}^{\infty} \beta^j B_{t-1}^{(t+j)} E_t\left(\frac{1}{P_j}\right) = E_t \sum_{j=0}^{\infty} \beta^j s_j$$` | In these definitions, the rise in reserves Mt is not equal to the change in value of debt ˜ Bt , and debt Bt remains held by the public. You might ... | tagged |  | 229 |


## Section 7.6.2: Quantitative Easing and Maturity Structure

| # | Tag | Equation | Description | Quality | Viz | Page |
|---|-----|----------|-------------|---------|-----|------|
| 35 | — | `$$\frac{M_{t-1}^{(0)} + \sum_{j=1}^{\infty} \left(B \omega^{j-1} + \tilde{B}_0^{(j)}\right) Q_j^{(j)}}{P_t} = \frac{1}{1 - \beta \omega} \frac{B}{P}$$` | In these examples, there are lots of ways to produce a given price level path. The present value relation states | untagged_plausible |  | 230 |
