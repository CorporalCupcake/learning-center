The bank can call six customers before a batch of 80 payments leaves. An analyst suggests sorting by amount. A vendor offers a classifier whose score comes from repeated qubit measurements. Investigate what the bank would gain, what the queue would lose to measurement variation and what evidence could justify a pilot.

Follow one **review opportunity** per payment. The outcome here is a fictional, independently adjudicated problem. Review consumes a slot whether the problem is confirmed or not. For the primary comparison count confirmed problems in six calls. Prevented loss would also require evidence that calling changes the outcome. The retention trial in Project 7 tackles that distinction.

@@
A payment twice the customer's typical size may be routine on a familiar route. Combine a standardised log amount and a new-beneficiary flag. A straight score of zero should correspond to even odds. A one-unit score increase multiplies odds by $e$, the base of natural logarithms. If score $z$ is the logarithm of odds, exponentiating gives $p/(1-p)=e^z$. Multiplying through and collecting terms in $p$ gives $p=1/(1+e^{-z})$. At $z=-3$ this yields about 0.047.

Generate 60 days, with a separate customer in each row and no persistent customer effects. The last 15 days stay untouched during model choice. The first 35 train, the next ten validate. Assume labels arrive at day end. This is intentionally more complete than a bank with selectively blocked payments. Hold out whole families and allow for disputes before transferring the design to real data.

```python
import numpy as np
from scipy.special import expit
from desk import publish
rng = np.random.default_rng(323)
size = rng.normal(size=4800)
new = rng.binomial(1, .26, len(size))
probability = expit(-3.6 + .8*size + 1.2*new + .7*new*size)
y = rng.binomial(1, probability)
X = np.column_stack([np.ones(len(size)), size, new, size*new])
train, validation, test = slice(0, 2800), slice(2800, 3600), slice(3600, 4800)
print("Training prevalence", y[train].mean(), "validation cases", y[validation].sum())
```

A positive label contributes probability $p$ to the observed data likelihood. A negative contributes $1-p$. Taking minus the logarithm turns the product into a sum and penalises confident mistakes. Differentiating $-y\log p-(1-y)\log(1-p)$ gives $-y/p+(1-y)/(1-p)$. Multiply by the logistic derivative $p(1-p)$ and the result simplifies to $p-y$. Each coefficient's gradient is the mean of that residual times its own input. Starting at zero gives equal predicted probabilities. With rare positives the first intercept step should move down.

Subtract 0.3 times this mean gradient. Check one gradient numerically by perturbing the second coefficient in both directions. `logaddexp(0,z)` computes $\log(1+e^z)$ stably. A step that is too large can increase loss. A small change late in training does not prove calibration.

```python
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier

x, target = X[train], y[train]
def loss(w):
    z = x @ w
    return np.mean(np.logaddexp(0, z) - target*z)

w = np.zeros(x.shape[1])
g = x.T @ (expit(x @ w) - target) / len(x)
eps = np.array([0, 1e-5, 0, 0])
assert np.isclose(g[1], (loss(eps) - loss(-eps)) / 2e-5)
start = loss(w)
for _ in range(1200):
    w -= .3 * x.T @ (expit(x @ w) - target) / len(x)
print("Initial and fitted loss", start, loss(w), "weights", w.round(3))
assert loss(w) < start

# The library adds its own intercept. One probability per positive class is needed.
linear = LogisticRegression(alpha=1e-6, max_iter=500, tol=1e-9).fit(x[:, 1:], target)
tree = HistGradientBoostingClassifier(max_iter=60, max_leaf_nodes=6,
        learning_rate=.08, early_stopping=False, random_state=33).fit(x[:, 1:], target)
scores = {"Size": size, "Logistic": linear.predict_proba(X[:, 1:])[:, 1],
          "Trees": tree.predict_proba(X[:, 1:])[:, 1]}
assert np.mean(abs(scores["Logistic"][validation] - expit(X[validation] @ w))) < .01
```

Small `alpha` weakens the library penalty so the comparison isolates optimisation. A small absolute difference in probabilities can still change a tie. The tree is a flexible comparator, fitting successive corrections with bounded leaves. Freeze one challenger on validation hits. `argsort` on negatives sorts high to low. Stable sorting chooses the earlier row on ties. `take_along_axis` gathers labels within each day, preventing today's unused slots from migrating to tomorrow.

```python
def queue(score, period):
    s = score[period].reshape(-1, 80)
    return np.argsort(-s, axis=1, kind="stable")[:, :6]

def hits(score, period):
    return np.take_along_axis(y[period].reshape(-1, 80), queue(score, period), axis=1).sum(1)

for name, score in scores.items():
    print(name, "validation hits", hits(score, validation).sum())
chosen = max(("Logistic", "Trees"), key=lambda n: hits(scores[n], validation).sum())
for name, score in scores.items():
    found = hits(score, test).sum()
    print(name, "hits", found, "precision", found/90, "recall", found/y[test].sum())
```

In the supplied run the straight model wins validation by one hit over the trees. During testing it finds 30 of 76 problems, compared with 28 for the trees and 23 for size alone. Precision divides by 90 reviewed payments. Recall divides by all adjudicated problems in the 1,200 payments. The availability of that denominator is a powerful assumption. The same table built from disputes on released payments alone could reward the policy that hides the most outcomes. Consult the [logistic estimator](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html), [boosting estimator](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingClassifier.html) and [logistic function](https://docs.scipy.org/doc/scipy/reference/generated/scipy.special.expit.html).

@@
A detector returns one of two labels. A 50/50 histogram could come from tossing a coin to select a definite preparation, or from a single coherent preparation. To see the difference, start with a two-level physical system, for example two addressable atomic levels. We label them $|0\rangle$ and $|1\rangle$. In this basis a pure state has two complex amplitudes $a,b$. The measurement rule assigns probabilities $|a|^2, |b|^2$, which must sum to one. Two real examples suffice to reveal the missing information.

An ideal operation called H produces $(a+b,a-b)/\sqrt2$. For input $(1,0)$ both outputs are $1/\sqrt2$. Flip the sign of the second component. The two squares still equal one half. Apply H again. The first output is $(1-1)/2=0$, the second $(1+1)/2=1$. Without the sign change those answers exchange places. A coin mixture remains 50/50 under H because each possible input separately gives 50/50. Relative phase becomes visible through interference.

Before the next circuit, work through the linked state and measurement studies if these operations are new. Then predict the final reading when the sign is reversed twice. Matrix rows specify the weighted sums above. The conjugate transpose followed by the matrix must leave every input unchanged for a unitary gate. A physical pulse must also avoid leaving the two chosen levels.

```python
import matplotlib.pyplot as plt
H = np.array([[1, 1], [1, -1]], complex)/np.sqrt(2)
Z = np.diag([1, -1])
zero = np.array([1, 0], complex)
path = np.stack([zero, H @ zero, Z @ H @ zero, H @ Z @ H @ zero])
assert np.allclose(H.conj().T @ H, np.eye(2))
assert np.allclose(H @ Z @ Z @ H @ zero, zero)
print("Amplitudes by stage", path.real.round(3), sep="\n")
fig, axes = plt.subplots(1, 2, figsize=(9, 3))
for ax, values, title in zip(axes, [path.real, abs(path)**2], ["Real amplitude", "Readout probability"]):
    for bit in (0, 1):
        ax.plot(["Start", "H", "Z", "H again"], values[:, bit], "o-", label=f"Bit {bit}")
    ax.axhline(0, color="grey", linewidth=.6)
    ax.set_ylabel(title)
    ax.legend()
plt.tight_layout()
plt.show()
```

The left panel changes sign at Z. The right panel waits until the final H to separate the results. In the next test rotate about the Y axis by angle $x$ in radians. The matrix has rows $(\cos(x/2),-\sin(x/2))$ and $(\sin(x/2),\cos(x/2))$. Applied to zero it uses the first column, so the chance of one is $\sin^2(x/2)$. At $x=\pi/3$ that is 1/4. The half-angle makes a Bloch-sphere turn of $\pi$ exchange the basis states.

`QuantumCircuit` stores instructions. `measure_all` adds classical readout bits. The seeded [StatevectorSampler](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.primitives.StatevectorSampler) samples the ideal distribution on a classical computer. Its first result contains a bit array named `meas`. Counts are finite outcomes. They can miss a possible label altogether.

```python
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector

circuit = QuantumCircuit(1)
circuit.ry(np.pi/3, 0)
assert np.isclose(Statevector.from_instruction(circuit).probabilities()[1], .25)
circuit.measure_all()
print(circuit.draw(output="text"))
counts = StatevectorSampler(seed=19).run([circuit], shots=256).result()[0].data.meas.get_counts()
print(counts, "fraction of ones", counts.get("1", 0)/256)
assert sum(counts.values()) == 256
```

Independent shots give typical fraction error $\sqrt{.25(.75)/256}\approx.027$. More shots reduce sampling variation. They cannot resolve systematic readout bias. Prepare known zeros and ones, estimate both error directions and check a held-out setting before claiming a calibrated device.

@@
Test a **measurement interface** for the selected score. The vendor could encode probability $p$ as $x=2\arcsin\sqrt p$. Taking a square root undoes the square, inverse sine recovers half the angle and doubling restores the physical rotation. This deliberately feeds a known classical result into the circuit. Any gain would need a different learning mechanism. The linked studies derive a trainable kernel and parameter-shift alternative.

For a rotation followed by an adjustable rotation $w$, the probability is $f(w)=(1-\cos(x+w))/2$. Use $\cos(u+\pi/2)=-\sin u$ and $\cos(u-\pi/2)=\sin u$. Subtracting the two shifted probabilities and dividing by two gives $\sin(x+w)/2$, the derivative. For squared error multiply this by $2(f-y)$. Shifting the whole loss in the same way generally fails. Multiple appearances of one weight require contributions from each occurrence. See [Schuld and colleagues on analytic gradients](https://arxiv.org/abs/1811.11184).

Run 60 complete queues at two shot budgets. A binomial draw counts ones from independent identical shots without constructing thousands of circuits. Use the **same test days**. Report how many of the exact queue's members survive, along with the range of total hits. Sampling uncertainty conditional on these days differs from uncertainty about future customers.

```python
p = scores[chosen]
angles = 2*np.arcsin(np.sqrt(p))
assert np.allclose(np.sin(angles/2)**2, p)
exact = queue(p, test)
report = {}
for shots in (32, 512):
    retained, caught = [], []
    for repeat in range(60):
        sampled = rng.binomial(shots, p[test])/shots
        q = queue(sampled, slice(None))
        retained.append(sum(len(set(a) & set(b)) for a,b in zip(exact,q))/exact.size)
        caught.append(np.take_along_axis(y[test].reshape(-1,80), q, axis=1).sum())
    report[shots] = dict(mean_retained=float(np.mean(retained)),
                         hit_range=np.quantile(caught, [.05,.95]).tolist(),
                         shots_per_day=80*shots)
    print(shots, report[shots])
publish(3, dict(model=chosen, hits=int(hits(p,test).sum()), reviewed=int(exact.size),
                positives=int(y[test].sum()), sampling=report),
        "Keep the deterministic score as the benchmark. Require a prospective "
        "capacity test and independent outcomes before any operational change.")
```

At 32 shots, roughly four out of five places match the original queue on average. The 512-shot version keeps about 94% of them, at sixteen times the shot count. A lucky reshuffle can find more cases on these labels. Test any proposed randomisation prospectively.

**Investigation.** The top six scores all equal 0.6 and the seventh equals 0.6. Predict whether infinite precision resolves the priority dispute. Write a tie policy, then decide whether score uncertainty or monetary exposure deserves the next experiment.

<details><summary>Reasoned answer</summary>Exact values leave seven equal claims on six slots. Stable ordering is reproducible but can systematically favour earlier arrivals. Consider a logged lottery among eligible ties, or a documented second criterion such as expected preventable harm. Validate its effect on service and group outcomes. Finite measurement jitter is an uncontrolled substitute for a policy.</details>

You can now separate ranking, measured counts and treatment benefit. Carry the distinction between a state, its probabilities and a finite estimate into pricing. Save your justification for the chosen comparison, including what would count as evidence against it.
