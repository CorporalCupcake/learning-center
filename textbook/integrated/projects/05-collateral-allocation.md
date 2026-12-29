Two eligible securities are free until tomorrow. Desk A needs the first, C needs the second, and B needs both. Each funded request avoids three units of cost. The dealer wants an answer before the collateral cutoff. A supplier proposes a neutral-atom processor. Treasury already has an integer solver. Which comparison would justify spending money on a pilot?

Separate three jobs. Establish the best legal allocation, find out which physical controls can sample it, then audit a separate four-day scheduling claim against the bank's ten-second deadline. Select a fallback **before** looking at the test days. A solution received late can be worthless even when its score is perfect.

@@
A 10 million security with a 5% haircut supports at most 9.5 million of cash under the assumed agreement. The difference covers possible changes in value. A different agreement may reject the same security altogether. In this instance each request is prequalified for value, currency and settlement. The remaining constraint is exclusive use. A triple $(a,b,c)$ lists acceptance bits in desk order. The first security is used $a+b$ times, the second $b+c$ times. Each count must be at most one.

Enumerate eight triples to create an independent certificate. For a scalable comparator use [SciPy's mixed-integer linear solver](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html). Its objective is minimisation, hence negative benefits. A bound of zero to one plus integrality forces binary choices. Each matrix row computes one usage count. Rounded solutions must pass the original constraints independently. A solver time limit may leave only an incumbent. Check status and optimality gap before calling it optimal.

```python
import numpy as np
from itertools import product
from scipy.optimize import milp, Bounds, LinearConstraint
from desk import rows, publish

bits = np.array(list(product([0, 1], repeat=3)))
usage = np.array([[1, 1, 0], [0, 1, 1]])
value = np.array([3., 3., 3.])
legal = (bits @ usage.T <= 1).all(axis=1)
benefit = bits @ value
best = np.max(benefit[legal])
winners = legal & (benefit == best)
result = milp(-value, integrality=np.ones(3), bounds=Bounds(0, 1),
              constraints=LinearConstraint(usage, 0, 1))
assert result.success and np.allclose(result.x, np.rint(result.x))
picked = np.rint(result.x).astype(int)
assert np.all(usage @ picked <= 1) and picked @ value == best
print("Exact selection", picked, "benefit", best, "gap", result.mip_gap)
```

The winning 101 gives six. Choosing B alone gives three. To encode a preference without hard constraints, give each overlap a penalty of eight. The energy $E=-3(a+b+c)+8(ab+bc)$ adds eight exactly when both users want a security. For these nonnegative rewards, dropping one endpoint of a conflict loses at most three benefit and removes at least eight penalty. Thus an infeasible point cannot minimise this energy. If every benefit changes, revisit the proof. A zero penalty would rank 111 first.

@@
A gate model can prepare equal amplitudes $1/\sqrt8$ with three H gates. Multiply each by $\exp(-i\gamma E)$ where $i^2=-1$ and $\gamma$ converts score to phase. No measurement probability changes yet. Mix each bit by the same rotation with diagonal entries $\cos\beta$ and off-diagonal entries $-i\sin\beta$. An output receives contributions from every input. If they differ in $d$ bits, $d$ factors come from flips and $3-d$ from stays. This is the matrix element of three independent mixers. Squaring the magnitude **after** summing gives a probability. Compare with the [original alternating-operator construction](https://arxiv.org/abs/1411.4028).

For a physical array, exciting two nearby atoms changes their joint energy. In the illustrative van der Waals model interaction scales as inverse distance to the sixth power. At spacing 5 micrometres nearest neighbours cost 8 radians per microsecond. End atoms are twice as far apart, so their residual cost is $8/64$. Even the ideal pulse represents a slightly different energy. The [Pasqal device catalogue](https://docs.pasqal.com/qpu-emulators/qpus/) distinguishes available controls. A simulator accepting gates provides no assurance of gate access on an analog device.

Predict which probabilities change when the mixer is removed. `distance` compares one output string with every input. A row of the mixer is therefore a vector of eight products. The state update uses matrix multiplication so contributions add as complex amplitudes.

```python
import quantum_lab as qlab
import matplotlib.pyplot as plt

a, b, c = bits.T
energy = -benefit + 8*(a*b + b*c)
distance = (bits[:, None, :] != bits[None, :, :]).sum(axis=2)
def layer(gamma, beta):
    phases = np.exp(-1j*gamma*energy) / np.sqrt(8)
    mixer = np.cos(beta)**(3-distance) * (-1j*np.sin(beta))**distance
    return mixer @ phases

digital = layer(np.pi/8, 3*np.pi/8)
assert np.allclose(digital, qlab.digital())
assert np.allclose(abs(layer(.9, 0))**2, 1/8)
assert np.flatnonzero(winners).tolist() == [5]  # 101 in binary
```

For the pulse simulation start in 000. Over two microseconds change the detuning from −3 to +3 and raise then lower a global drive. Freeze parameters at the midpoint of each short interval. For fractional time $u$, use drive $2\sin(\pi u)$ and reward $-3+6u$. With $\hbar$ absorbed into angular frequency, evolution for duration $h$ under a fixed generator $H$ is $e^{-iHh}$. The diagonal energy and drive generally fail to commute. For each step use half a diagonal phase, the full drive, then the remaining half phase. Reduce step size to check numerical error.

`qlab.analog` implements this loop in [the local simulator](resources/quantum_lab.py). Each drive applies the same X rotation to pairs differing in one bit. The pair update reads both old entries before writing either new one. Count legal outcomes using the **original contract matrix** for both proposals. Include all invalid samples in the denominator.

```python
coarse = np.abs(qlab.analog(steps=400))**2
fine = np.abs(qlab.analog(steps=1600))**2
assert np.max(abs(coarse-fine)) < 1e-4
alternatives = {"Uniform": np.full(8, .125), "One gate layer": abs(digital)**2,
                "Ideal pulse": fine, "Wider layout": np.abs(qlab.analog(distance=10))**2}
fig, ax = plt.subplots(figsize=(9, 3.5))
for j, (name, p) in enumerate(alternatives.items()):
    assert np.isclose(p.sum(), 1)
    print(name, "optimal", round(p[winners].sum(), 4), "invalid", round(p[~legal].sum(), 4))
    ax.bar(np.arange(8)+.19*(j-1.5), p, .18, label=name)
ax.set_xticks(range(8), ["".join(map(str,row)) for row in bits])
ax.set(xlabel="Measured request bits A, B, C", ylabel="Ideal probability")
ax.legend()
plt.show()
```

Look at 101 and 111 together. At the chosen settings the chance of 101 rises from 12.5% for uniform sampling to about 31.6% for the gate layer and 56.3% for the pulse. Doubling the spacing pushes the pulse result down to about 9.5% and roughly 86% of its samples violate a constraint. A layout that weakens conflicts may make illegal combinations more likely. The analog and digital settings here are fixed illustrative controls, with different initial states and schedules. Their probabilities do not rank hardware. To tune, reserve separate instances, cap total search cost, use multiple seeds and keep the verifier fixed. An exact solver already certifies six for this instance.

@@
Suppose a shot independently succeeds with probability $p$. Missing $n$ times has probability $(1-p)^n$. For at least 99% chance of a hit require this at most .01. Divide the logarithms, reversing the inequality because $\log(1-p)$ is negative, and round up. Zero success has no finite answer. At certainty one shot suffices. This excludes queueing, serial calibration failures, batch granularity and verification. `log1p(-p)` retains precision when $p$ is tiny.

The [separate scheduling file](resources/data/schedules.csv) records millions of cash required by each end-to-end method, not collateral scores. Add encoding, queue, run and check seconds before accepting a row. Keep the same four days. A miss or timeout is a failure even if the cash column looks attractive. Choose GPU as the proposed fallback before comparing valid coverage. We lack evidence that it can always run after a timeout.

```python
import math
def shots99(p):
    if not 0 <= p <= 1:
        raise ValueError("Expected a probability")
    if p == 0 or p == 1:
        return math.inf if p == 0 else 1
    return math.ceil(math.log(.01) / math.log1p(-p))

assert shots99(.02) == 228
print("Independent shots for the fixed ideal pulse", shots99(fine[winners].sum()))
def audit(limit):
    report = {}
    for r in rows("schedules.csv"):
        elapsed = sum(int(r[f+"_s"]) for f in ("encoding","queue","run","check"))
        valid = elapsed <= limit and int(r["missed_payouts"]) == 0
        report.setdefault(r["method"], {})[int(r["day"])] = (elapsed, valid, int(r["cash_millions"]))
    assert all(set(days) == {1, 2, 3, 4} for days in report.values())
    return report

runs = audit(10)
passed = {m: [day for day, (_, good, _) in run.items() if good] for m, run in runs.items()}
matched = sorted(set.intersection(*(set(days) for days in passed.values())))
for m, run in runs.items():
    print(m, "valid days", passed[m], "matched cash", np.mean([run[d][2] for d in matched]),
          "mean time over all attempts", np.mean([r[0] for r in run.values()]))
assert matched == [3, 4] and passed["GPU"] == [1,2,3,4]
assert all(row[1] for row in audit(8)["GPU"].values())
publish(5, dict(exact_value=float(best), hybrid_days=passed["hybrid"], matched_days=matched,
                gpu_days=passed["GPU"], deadline_s=10),
        "Keep the verified classical path. Test any hybrid proposal in shadow with "
        "the same repair, independent validator, clock and reserved fallback.")
```

On days 3 and 4 hybrid averages 9.5 million and GPU averages 10. Hybrid missed a payout on day 1 and took 13 seconds on day 2. The conditional saving cannot be booked across all days. Even a genuine 0.5 million reduction would release funding for a duration. Its economic value depends on that duration and funding spread.

**Independent experiment.** Raise B's benefit to seven. Re-derive the optimum and the penalty bound. Decide whether a uniform global drive faithfully represents the new objective. Specify a fallback experiment with clock stops.

<details><summary>Worked check</summary>010 now earns seven versus six for 101. Eight still exceeds every individual reward, so removing an endpoint of a conflict improves the penalised objective. Global uniform detuning alone cannot express the desk-specific reward. Require documented local controls or test the gate model separately. In a timed trial start the fallback early enough to finish and validate within ten seconds, count its resources on every attempt and reject all late answers.</details>

The same discipline transfers to documents. The highest-scoring item can still be ineligible. Project 6 will enforce that restriction both before retrieval and at the proposed action.
