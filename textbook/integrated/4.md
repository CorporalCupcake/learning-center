A merchant wants protection against an asset rising above SAR 100 by a future date. Markets can sell that right, but Treasury must hedge the exposure and Risk needs a defensible price. A research team suggests estimating it with a quantum circuit. Their proposed tolerance is SAR 0.05 per contract. Before comparing speed, agree on a price that both implementations must recover.

The desk uses a one-period tree for transparent payoffs and path simulation for harder contracts. We will reconstruct the hedge, encode a path payoff, test an ideal amplification step and quantify the work hidden by a sampling claim. The synthetic currency and asset in this project are independent of the AED line. Bring forward the discipline of keeping a promise, a model and a measurement separate.

@@
Pay 100 now for one unit of the underlying. Tomorrow it can be worth 120 or 80. A call gives the holder the choice to buy for 100. Its two payoffs are therefore 20 and 0. Ignore dividends, default, spreads and position limits. Assume you can trade fractional units and lend or borrow at 2% for this period.

If a portfolio holds $d$ units and a bank account worth $B$ **tomorrow**, matching the two payments requires $120d+B=20$ and $80d+B=0$. Subtract. The debt cancels and $40d=20$, giving $d=1/2$. Substitute into the down state to obtain $B=-40$. Borrow $40/1.02$ now and buy half a unit for 50. The net cost is 10.7843. Under the trading assumptions, a cheaper copy and a more expensive identical promise would allow a locked-in gain by buying one and selling the other.

Another description weights the up state by $q$. For a traded asset, the discounted weighted terminal price must reproduce 100. Solve $120q+80(1-q)=102$ to get $q=.55$. Linearity gives the same price for the call. These **pricing weights** enforce consistency. Physical frequencies belong in a different calculation, such as the chance the bank must post collateral.

```python
import numpy as np
from desk import publish
spot, strike, growth = 100., 100., 1.02
terminal = np.array([120., 80.])
pay = np.maximum(terminal-strike, 0)
hedge, bank = np.linalg.solve(np.column_stack([terminal, np.ones(2)]), pay)
price = hedge*spot + bank/growth
q = (spot*growth-terminal[1]) / (terminal[0]-terminal[1])
assert 0 < q < 1 and np.allclose(terminal*hedge + bank, pay)
assert np.isclose(price, q*20/growth)
print("Units, terminal bank cash, up weight, premium", hedge, bank, q, price)
```

The two columns are terminal asset values and one unit of certain terminal cash. They become indistinguishable when up and down coincide, so the solver then has no unique hedge. A $q$ outside the unit interval signals inconsistency with these market assumptions. For context, compare the [MIT option valuation material](https://ocw.mit.edu/courses/15-433-investments-spring-2003/) and the study's separate treatment of accrued interest, curve construction and counterparty exposure.

Now let the same proportional moves repeat twice. Fix the strike at 100 and pay the positive excess of the average of the **two observed future prices**. Up-down and down-up both end at 96. Their averages are 108 and 88. Dropping path history loses 8 of payoff in the first route. Multiply branch probabilities along a path and discount twice.

```python
from itertools import product

moves = np.array([1.2, .8])
weights = np.array([q, 1-q])
paths = np.array(list(product([0, 1], repeat=2)))  # 0 denotes up
levels = spot * np.cumprod(moves[paths], axis=1)
prob = np.prod(weights[paths], axis=1)
payoff = np.maximum(levels.mean(axis=1)-strike, 0)
target = prob @ payoff / growth**2
print("First, final, weight, payoff", np.column_stack([levels, prob, payoff]), sep="\n")
assert np.allclose(payoff, [32, 8, 0, 0]) and np.isclose(prob.sum(), 1)
print("Reference SAR", target)
```

Here enumerating four paths is exact and inexpensive. For $m$ binary dates the unrecombined tree has $2^m$ paths. Recombining by terminal price alone works for many price-only payoffs. This average needs a running sum or another sufficient description. Identify the missing information before choosing simulation.

@@
Turn money into a detector frequency. Choose an upper bound of 32 for these four payoffs and attach one flag qubit per superposed address. On the up-down path we want chance $8/32=1/4$ for flag one. Rotate a zero flag by $\pi/3$ as in Project 3. Each path amplitude starts at the square root of its probability. Splitting it into flag-zero and flag-one branches with multipliers $\sqrt{1-f_i}$ and $\sqrt{f_i}$ preserves its squared length, where $f_i$ is payoff divided by the bound.

Thus the total probability $a$ of one is $\sum_i p_i f_i$ because different addresses are orthogonal. Multiply by 32 and discount to recover the price. An underestimated bound can make square roots invalid. Clipping silently prices a different instrument.

Consider four **equally likely** addresses with just one flagged certainty to see amplification by hand. Start with amplitudes $(.5,.5,.5,.5)$. Negate the marked entry. The new mean is .25. Reflect each entry $v$ to $2(.25)-v$. The result is zero for each unmarked entry and one for the marked entry. Unequal amplitudes need reflection about the prepared vector instead of this simple mean.

For a normalised prepared vector $s$, project another vector $v$ onto it by $s(s^\dagger v)$. The dagger transposes and conjugates. Keeping that part and reversing the perpendicular remainder gives $2s(s^\dagger v)-v$. First change the sign where the flag is one, then reflect. In the plane of normalised unmarked and marked parts, $s$ has components $(\cos\theta,\sin\theta)$ with $\sin^2\theta=a$. Marking changes angle $\theta$ to $-\theta$. Reflection across the line through $s$ gives $2\theta-(-\theta)=3\theta$. Each repetition adds another $2\theta$.

```python
import matplotlib.pyplot as plt
bound = 32.
fraction = payoff / bound
assert np.all((0 <= fraction) & (fraction <= 1))
s = (np.sqrt(prob[:, None]) * np.sqrt(np.column_stack([1-fraction, fraction]))).ravel()
assert np.isclose(np.vdot(s, s), 1)
v = s.copy()
history = []
for k in range(7):
    history.append(float(np.sum(abs(v[1::2])**2)))  # address first, flag last
    v[1::2] *= -1
    v = 2*s*np.vdot(s, v) - v
    assert np.isclose(np.vdot(v, v), 1)
theta = np.arcsin(np.sqrt(history[0]))
assert np.allclose(history, np.sin((2*np.arange(7)+1)*theta)**2)
assert np.isclose(bound*history[0]/growth**2, target)
fig, ax = plt.subplots(figsize=(7, 2.8))
ax.plot(range(7), history, "o-")
ax.set(xlabel="Mark and reflect repetitions", ylabel="Flag-one probability", ylim=(-.02, 1.02))
plt.show()
print("Before and after one round", history[:2])
```

The curve can turn back. A single amplified frequency cannot identify which angle produced it. Estimation needs several powers and a disambiguation rule, or controlled powers with phase estimation. The [amplitude estimation paper](https://arxiv.org/abs/quant-ph/0005055) counts coherent uses of an appropriate preparation and its inverse. The linked Fourier and phase studies explain the grid and measurement. Our eight-amplitude calculation constructs the state directly. It makes no claim to implement an efficient reversible payoff loader.

@@
Test an actual finite-sample angle estimate in a restricted interval. At powers 0, 1 and 2, repeated shots produce counts $h_k$ out of $n$ with success chances $p_k=\sin^2((2k+1)\theta)$. An observed pattern has likelihood proportional to $\prod_k p_k^{h_k}(1-p_k)^{n-h_k}$. Sum logs and select the highest-scoring grid point. The unamplified batch helps distinguish multiple peaks. Exclude exact endpoints for this interior test and clip roundoff in the logarithm. Boundary payoffs require separate endpoint hypotheses.

Compare with sampling the actual discounted cash directly. One classical path gives the amount, whereas one unamplified flag gives only a bit. In this tiny example use 256 shots per power and count $1+3+5=9$ preparation or inverse calls per group of three shots. Give the classical method 2,304 paths. Equal counts do **not** imply equal runtime. Repeat 120 times and track price errors, including catastrophic wrong-peak selections.

```python
rng = np.random.default_rng(411)
powers = np.array([1, 3, 5])
shots, trials = 256, 120
grid = np.linspace(0, np.pi/2, 4003)[1:-1]
pred = np.clip(np.sin(powers[:, None]*grid)**2, 1e-14, 1-1e-14)
hits = rng.binomial(shots, history[:3], size=(trials, 3))
loglike = hits @ np.log(pred) + (shots-hits) @ np.log1p(-pred)
estimate = bound * np.sin(grid[loglike.argmax(axis=1)])**2 / growth**2
calls = shots * int(powers.sum())
mc = rng.choice(payoff, size=(trials, calls), p=prob).mean(axis=1)/growth**2
results = {}
for name, prices in [("Direct paths", mc), ("Ideal flags", estimate)]:
    err = prices-target
    results[name] = dict(rmse=float(np.sqrt(np.mean(err**2))),
                         within=float(np.mean(abs(err) <= .05)), worst=float(abs(err).max()))
    print(name, results[name])

# Under the model, the worst 20% lies entirely inside the up-up atom.
assert prob[0] > .20
tail_payment = payoff[0] / growth**2
print("Mean discounted obligation in the highest fifth", tail_payment)
publish(4, dict(reference_sar=float(target), calls=calls, estimates=results),
        "Use exact enumeration here. Test larger path sets against variance-reduced "
        "classical simulation and budget preparation, depth, readout and model error.")
```

With the fixed seed, the flag estimator lands within five halalas on about 26% of batches and the direct estimator on about 17%. Both miss the tolerance on most runs. The flag method has the larger worst error. A larger simulation would help distinguish sampling variability from occasional selection of the wrong peak.

The worst fifth uses only 0.20 of the 0.3025 probability mass at the top value. Including the entire atom changes the denominator. This is a pricing-weight tail of payments owed. A capital study needs a physical scenario distribution, hedge results and loss definitions. On a small tree enumeration also eliminates Monte Carlo error altogether.

**Research handoff.** Write a falsifiable proposal for a larger test. Pre-register a tolerance, confidence level and maximum wall time. Try a doubled bound and an unamplified flag baseline. Is a smaller sampling error enough?

<details><summary>One defensible response</summary>Use the same contractual dates and independently validated reference on tractable instances. Double the bound and re-encode all rotations. The flag probability halves, and multiplication back to SAR increases single-shot variance for positive payoffs. Compare repeated errors and failures against exact methods where available, control variates and matched path budgets elsewhere. A loader approximation or an unhedgeable exposure can consume the tolerance before sampling begins.</details>

You can now reconcile replication, weighted expectation and a flag measurement. In Project 5 the measured string will describe a candidate allocation. It needs an independent feasibility check before it has any cash value.
