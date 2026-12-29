# Would a quantum search help the settlement desk?

**30 minutes · Simulate a search by hand, then audit a supplier’s benchmark.**

Two payments must settle by noon. Payment A requires 5 million and payment B requires 4 million. Opening cash is 3 million and a receipt of 3 million settles between the morning and noon slots. The desk must process at least one payment in the morning. Can it keep borrowing within a 3 million line?

A supplier proposes a hybrid quantum scheduler. Separate two questions. Can quantum interference concentrate probability on a feasible schedule? Can the proposed service deliver a better verified answer before the bank’s deadline?

## 1. Give the ordinary solver a fair chance

Write a two-bit schedule. The left digit is A, the right is B. Zero means morning and one means noon. For `01` the bank pays A first. It borrows 2 million in the morning, receives 3 million, pays B and finishes needing 3 million. Reversing the order uses 1 million initially and 3 million at noon. Both pass the borrowing limit.

Now add the contract condition that **A must settle in the morning**. Predict the only solution.

```python
from itertools import product

plans = list(product((0, 1), repeat=2))

def peak(plan):
    morning = sum(value for value, slot in zip((5, 4), plan) if slot == 0)
    return max(0, morning - 3, 5 + 4 - 3 - 3)

def passes(plan, line=3):
    return plan[0] == 0 and peak(plan) <= line

for plan in plans:
    print(plan, "peak", peak(plan), "eligible", passes(plan))
assert [p for p in plans if passes(p)] == [(0, 1)]
```

Enumeration settles this instance in four checks. With two slots for each of $n$ payments there are $2^n$ possible assignments. That count alone says little about real solver speed. A classical optimiser can often reject whole families of schedules using constraints.

## 2. See how interference works

A **qubit** is a physical system with two chosen measurement outcomes. Two qubits have four joint outcomes. A simulator tracks one amplitude per outcome. Amplitudes can have phase and can cancel. The probability of observing an outcome is the squared magnitude of its amplitude. Measuring once gives one schedule.

Start in `00`. The Hadamard operation takes zero to an equal positive combination of zero and one. Applying it to both qubits gives four amplitudes of $1/2$. Each has probability $1/4$. The next two steps form one iteration of Grover search.

1. **Mark** feasible schedules by reversing their amplitude’s sign. This is called a phase oracle. It changes no measurement probability by itself.
2. **Reflect** each amplitude about their mean. If the mean is $m$, the new value is $2m-a$. Different paths can now cancel or reinforce each other.

| State after each step | 00 | 01 | 10 | 11 |
|---|---:|---:|---:|---:|
| Uniform preparation | ½ | ½ | ½ | ½ |
| Mark the eligible schedule | ½ | −½ | ½ | ½ |
| Reflect about ¼ | 0 | 1 | 0 | 0 |

The sign is a relative phase of π. After marking, group amplitudes by A’s bit. The pair (½, −½) for A in the morning is no longer proportional to (½, ½) for A at noon. The state cannot be written as two independent qubit states. This is **entanglement**. After reflection the result is a single basis state again.

```python
from math import isclose, sqrt

def search(line):
    initial = [1 / sqrt(len(plans))] * len(plans)
    marked = [-a if passes(p, line) else a for p, a in zip(plans, initial)]
    mean = sum(marked) / len(marked)
    final = [2 * mean - a for a in marked]
    for amplitudes in (initial, marked, final):
        assert isclose(sum(abs(a)**2 for a in amplitudes), 1)
    return [abs(a)**2 for a in final]

assert search(3) == [0, 1, 0, 0]
print("Outcome probabilities", search(3))
```

**Break the shortcut.** Raise the borrowing line to 6 million. Which second schedule now passes? Estimate your chance of measuring a valid plan.

```python
for line in (3, 6, 2):
    probabilities = search(line)
    success = sum(p for plan, p in zip(plans, probabilities) if passes(plan, line))
    print("Line", line, "probabilities", probabilities, "success", success)
```

With two solutions, `00` and `01`, the marked amplitudes average zero. Reflection reverses every sign and leaves all four probabilities equal. With no solution, every sample fails. Always recheck the chosen schedule classically.

For $M$ known solutions among $N$ unstructured candidates, ideal search can use on the order of $\sqrt{N/M}$ oracle calls when $0 < M \ll N$. This counts coherent queries. Our Python loop checked every plan to simulate a single query. A device would need reversible arithmetic, data loading, cleanup of temporary bits, repeated runs and error control. The example establishes a mechanism. It gives no speed measurement.

## 3. Audit a separate four-day claim

The supplier sends a fictional timing file for a larger workload. Its internal algorithm is unspecified. Compare its hybrid service against a mixed-integer optimiser (MIP) and a GPU method. Require **zero missed payouts and at most ten seconds** from encoding to verification on every day. Among methods that meet that requirement, prefer lower average cash use. Count failures before comparing cash.

```python
from pilot import case, record

runs = case("schedules.csv")
def audit(method, deadline=10, include_queue=True):
    batch = [r for r in runs if r["method"] == method]
    assert sorted(r["day"] for r in batch) == ["1", "2", "3", "4"]
    valid = 0
    for r in batch:
        seconds = sum(int(r[k]) for k in ("encoding_s", "run_s", "check_s"))
        if include_queue:
            seconds += int(r["queue_s"])
        passed = seconds <= deadline and int(r["missed_payouts"]) == 0
        valid += passed
        print(method, r["day"], seconds, "seconds", "valid" if passed else "failed")
    cash = sum(float(r["cash_millions"]) for r in batch) / len(batch)
    return valid, cash if valid == len(batch) else None

scores = {method: audit(method) for method in ("MIP", "GPU", "hybrid")}
print("Valid days and eligible mean cash in millions", scores)
assert scores["hybrid"] == (2, None)
```

**Challenge the sales slide.** The hybrid solver runs in two or three seconds. Day 1 still misses a payout. On day 2 the queue alone takes eight seconds, bringing the total to thirteen. Change `include_queue` to `False` and rerun the hybrid audit. Only the timeout disappears. A fast invalid schedule still fails.

## 4. Tell the sponsor what would change your mind

The GPU and MIP methods each use 10.25 million on average over these four days. Keep a working fallback. Ask for an independently replayable benchmark on held-out peak days, the same constraints, total cost per valid result and enough repetitions to measure deadline failures. A supplier slide can justify an investigation. It cannot establish advantage.

```python
record(4, dict(benchmark_days=4, hybrid_passes=scores["hybrid"][0],
               classical_passes=scores["MIP"][0], gpu_passes=scores["GPU"][0]), note="")
```

**Only if needed** · [Qubits and measurement](library/studies/03-payment-review/23-quantum-states-and-measurement.ipynb) · [From search to amplitude estimation](library/studies/04-hedge-pricing/36-encoding-payoffs-for-amplitude-estimation.ipynb) · [Full solver and resource comparison](library/projects/05-collateral-allocation.ipynb)
