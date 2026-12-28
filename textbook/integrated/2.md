At 16:00 Treasury books tomorrow's borrowing capacity. It can pay for unused funds or face an expensive emergency draw. Yesterday's maximum from Project 1 was AED 3.5 million. A supplier delay could have raised it to 6.5. Should the same amount be reserved every day?

Credit wants to know whether the customer can repay. Treasury wants the hour and amount it must fund. The two questions share cash flows and require different evidence. We will price a short bridge, build one-day forecasts from a synthetic daily history, then use **out-of-time** costs to challenge a flat limit, last week's draw and a learned rule. A low average error earns no automatic approval.

**Recall.** Reconstruct the required draw from a path of 2, −1, +4, −3. It is 3 because the constraint binds at the lowest balance. The target below compresses a day to that maximum need. This loses the duration and timing of the draw, so retain the event ladder for actual payments.

@@
Suppose a client owes AED 100,000. In 2 of 100 comparable cases it defaults. In a default the bank recovers 60,000 in present-value terms after costs. Across those 100 cases, the two losses of 40,000 average to 800 per loan. The shortcut uses default probability (PD), exposure at default (EAD) and the fraction lost given default (LGD). For fixed exposure and conditional mean severity, the average loss is $0.02\times100000\times0.40$.

A delayed receipt can raise **both** default probability and the amount drawn. Calculate the product inside each economic scenario before averaging. Multiplying pooled averages discards their dependence. In the stress case below, start with a 150,000 commitment and assume half the undrawn 50,000 is used before default. EAD becomes 125,000. For a one-year exercise assume end-year losses and a 5% effective discount rate. Divide by 1.05 because that much future money replaces one unit today. Keep these cash losses separate from the already discounted example above.

```python
from desk import publish, evidence
import numpy as np

origin, cash = evidence(1)
base = cash["metrics"]["base_aed"] / 1e6
delay = (cash["metrics"]["late_aed"] / 1e6) - base
print("Previous ladder from", origin, "· base and extra delay draw (AED m)", base, delay)
# probability of scenario, probability of default, exposure in AED, cash loss fraction
states = np.array([[.8, .02, 100_000, .40], [.2, .08, 125_000, .55]])
weight, pd, ead, lgd = states.T
assert np.isclose(weight.sum(), 1)
discounted_loss = weight @ (pd * ead * lgd) / 1.05
pooled = (weight @ pd) * (weight @ ead) * (weight @ lgd) / 1.05
print("Scenario loss and pooled shortcut, AED", round(discounted_loss, 2), round(pooled, 2))
assert np.isclose(discounted_loss, (640 + 1100) / 1.05)
```

Each row contributes its chance times the loss conditional on that economy. The matrix transpose lets each named vector collect the same field across states. The dot product multiplies matched entries and adds them. A 20% scenario contributes more than the 80% scenario. A credit committee still needs scenarios calibrated to the borrower, default timing, recovery lags, discount rules and staging. Under [IFRS 9](https://www.ifrs.org/issued-standards/list-of-standards/ifrs-9-financial-instruments/), a 12-month expected credit loss concerns lifetime losses associated with defaults possible in that window. This exercise cannot set an allowance.

**Check before proceeding.** Explain why a facility with minimal expected loss can still exhaust cash today. Then set the stress weight to zero and restore the other weight to one. Both products should agree.

@@
Construct 420 hypothetical operating days. On each, scheduled payroll, weekly patterns and noise change normal use. A delay adds the Project 1 difference. Its frequency rises after day 350. This is a designed change to test resilience. The learner and evaluator know the simulator. The forecasting rule may see only past draws and the known calendar.

Let each row contain a constant, the previous draw, the draw seven days ago, the payroll indicator and a sine and cosine pair. A full week turns through $2\pi$ radians. Using both coordinates distinguishes days on opposite sides of a peak with the same sine. The first seven days initialise the lags. We assume the last draw is confirmed by the next forecast origin.

```python
rng = np.random.default_rng(2026)
day = np.arange(420)
payroll = (day % 28 == 0).astype(float)
angle = 2*np.pi*day/7
late = rng.random(len(day)) < np.where(day < 350, .055, .18)
draw = base + .55*np.sin(angle) + .8*payroll + rng.normal(0, .24, len(day)) + late*delay
t = day[7:]
X = np.column_stack([np.ones(len(t)), draw[t-1], draw[t-7],
                     payroll[t], np.sin(angle[t]), np.cos(angle[t])])
y = draw[t]
assert np.all(draw > 0) and X[0, 2] == draw[0]
print("Rows × fields", X.shape, "first row", X[0].round(2))
```

Fit a straight response first. For weights $w$ the row product $Xw$ gives one prediction per day. Squaring the misses penalises large errors. A penalty $\lambda \sum_{j>0} w_j^2$ discourages extreme slopes when two columns partly repeat the same information. Here columns are in fixed units and we leave the intercept free. Rescaling a column changes this penalty.

For a single row $x$ with target $y$, changing weight $j$ by a tiny amount changes the prediction at rate $x_j$. Squaring the error contributes $2x_j(xw-y)$ to the slope. Stack and sum these terms, add $2\lambda Dw$ where diagonal matrix $D$ skips the intercept, then set the slopes to zero. Divide by two and move the target term to the right.

$$(X^\top X+\lambda D)w=X^\top y.$$

`solve` finds the vector satisfying that system without explicitly inverting the matrix. It requires full rank after penalisation. On ill-conditioned large designs prefer QR or SVD on an augmented design. For an intercept alone the equation reads $nw=\sum y_i$, recovering the mean.

Fit at the beginning of each seven-day block. Daily features still update between fits. Reserve days 210–279 for tuning, 280–349 to estimate safety margins and 350–419 for final evaluation. For the non-linear challenger use shallow boosted trees. Each round fits a partition to residuals, adds a fraction of the correction and repeats. Limiting leaves and rounds controls flexibility. Internal early stopping is off so no random validation split interferes with chronology.

```python
from sklearn.ensemble import HistGradientBoostingRegressor

def forecast(start, penalty):
    train = t < start
    week = (t >= start) & (t < start + 7)
    x, target = X[train], y[train]
    if penalty is None:
        tree = HistGradientBoostingRegressor(max_leaf_nodes=5, max_iter=40,
                    learning_rate=.08, early_stopping=False, random_state=4)
        return tree.fit(x, target).predict(X[week])
    D = np.diag([0, 1, 1, 1, 1, 1])
    w = np.linalg.solve(x.T @ x + penalty*D, x.T @ target)
    return X[week] @ w

def replay(first, stop, penalty):
    return np.concatenate([forecast(s, penalty) for s in range(first, stop, 7)])

errors = {p: np.mean(abs(draw[210:280] - replay(210, 280, p))) for p in (.1, 2, 20)}
chosen = min(errors, key=errors.get)
print("Validation MAE (AED m)", errors, "selected penalty", chosen)
predictions = {"Weekly": draw[273:413], "Ridge": replay(280, 420, chosen),
               "Trees": replay(280, 420, None)}
assert all(len(p) == 140 for p in predictions.values())
```

Each weekly fit can use already closed prior test days. Its choices of model structure and penalty stay fixed. This evaluates a **refitting policy**. A single frozen fit answers a different question. Inspect the weekly baseline after an isolated shock. It repeats the shock exactly seven days later even when conditions have returned to normal. Compare [rolling forecast origins](https://otexts.com/fpp3/tscv.html), [linear systems](https://numpy.org/doc/stable/reference/generated/numpy.linalg.solve.html) and the [boosting API](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html).

@@
In invented fee units per AED million, unused capacity costs 1 and uncovered need costs 9. Reserving slightly more costs 1 on days already covered and saves 9 on days still short. With covered fraction $F$, the expected marginal cost is $F-9(1-F)$. The sign changes at $F=0.9$. At a jump take the first amount whose cumulative frequency reaches 90%. Thus the target is a quantile, even if a point model was fit to the mean.

For each model take the 90th percentile of its 70 calibration residuals, using the first observed residual reaching that fraction. Add this **signed** margin to each later prediction. Compare with reserving a constant empirical quantile and a hard stress amount. These are hypothetical purchasable amounts. If only four million is available, excess must be arranged or obligations restricted in advance.

```python
import matplotlib.pyplot as plt
quantile = lambda values: np.quantile(values, .9, method="inverted_cdf")
actual = draw[350:]
plans = {"Flat": np.full(70, quantile(draw[280:350])),
         "Stress": np.full(70, base + delay)}
for name, pred in predictions.items():
    plans[name] = pred[70:] + quantile(draw[280:350] - pred[:70])

scores = {}
for name, plan in plans.items():
    miss = actual - plan
    cost = 9*np.maximum(miss, 0) + np.maximum(-miss, 0)
    scores[name] = dict(short_days=int((miss > 0).sum()), mean_cost=float(cost.mean()),
                        worst_gap=float(max(0, miss.max())))
    print(name, scores[name], "weekly costs", cost.reshape(-1, 7).mean(1).round(2))

fig, ax = plt.subplots(figsize=(9, 3))
ax.plot(day[350:], actual, ".", color="black", label="Actual draw")
for name in ["Flat", "Ridge", "Stress"]:
    ax.plot(day[350:], plans[name], label=name)
ax.set(xlabel="Test day", ylabel="AED millions")
ax.legend(ncols=4)
plt.show()
publish(2, dict(loss_aed=float(discounted_loss), costs=scores),
        "Compare observed short days with the intended 10%. Recalibrate after a shift "
        "and secure a contingency line before relying on a statistical reserve.")
```

Count the dots above each line. In the seeded run the ridge plan falls short on 15 days, the tree plan on 18 and the fixed stress plan on 6 out of 70. The stress amount sacrifices cheap quiet days to avoid some large penalties. It still fails on days where a high normal draw coincides with a delay. A low weekly cost can coexist with an unacceptable worst gap. Ten weekly figures reveal clustering but cannot establish a stable long-run rate. This calibration is empirical. Distribution shift and serial dependence undermine simple exchangeability arguments. A test winner selected now would require a new prospective trial.

**Transfer.** Set uncovered cost to 4. Explain the new quantile, rerun with that change everywhere and propose an explicit stop if the payroll calendar arrives late. Project 3 moves the scarce resource from cash to human attention.

<details><summary>Worked check</summary>Balance one unit of excess against four units of shortage. The target becomes 4/5. Lower reserves can reduce excess fees and increase short days. With no timely calendar, switch to a pretested fallback or suspend additional commitments. Replaying with the missing field restored after the fact would overstate performance.</details>
