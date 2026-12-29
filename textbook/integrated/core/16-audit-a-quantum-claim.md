# Should the bank pay for a hybrid quantum scheduler?

The supplier’s slide says the hybrid solver runs in two or three seconds and uses less cash than either classical alternative. Operations needs a verified schedule within ten seconds on every day, with zero missed payouts. You have four days of fictional results and a meeting with the investment committee. Decide what you can defend, then specify the next test.

## Set the acceptance rule before looking at winners

Two payments must go through one slot. Let each payment take a 1 if it uses the slot and 0 otherwise. Together their numbers must add up to at most 1. This is a **constraint**. Among schedules that respect all such rules, minimise the cash you have to borrow. That is the **objective**. A score that charges a small penalty for breaking the slot rule might select both payments. Keep an independent feasibility check even if the solver reports a great score.

The mixed-integer programme (MIP) represents discrete choices such as payment slots with variables and explicit constraints. The GPU alternative uses a graphics processor to run calculations in parallel. The supplier calls its service hybrid because it combines classical and quantum processing. These labels reveal little about implementation. Ask for solver versions, tuning budgets and the exact inputs each method received.

For this exercise, first reject a method if any day fails. Among eligible methods prefer the lowest average cash requirement. Keep operating cost separate. Cash tied up for settlement is a balance the bank needs to fund. It is not an expense of the same amount.

Read the file and inspect its coverage. Each day must have exactly one row per method. Duplicating an easy day could make the average look better. Dropping a difficult day could erase a failure.

```python
from pilot import case
from itertools import product
from statistics import mean

methods = ("MIP", "GPU", "hybrid")
rows = case("schedules.csv")
expected = set(product(methods, ("1", "2", "3", "4")))
assert len(rows) == len(expected)
assert {(r["method"], r["day"]) for r in rows} == expected
for r in rows:
    print(r["method"], r["day"], "run seconds", r["run_s"],
          "cash in AED millions", r["cash_millions"])
```

<details><summary>What might actually be running on the supplier’s machine?</summary>
<p>In a gate-based design a computer can propose angles, a circuit can favour cheaper plans and mix alternatives, and a computer can use the measured costs to choose new angles. Alternating those cost and mixing steps is the idea behind QAOA, the quantum approximate optimisation algorithm. No step guarantees the best plan.</p>
<p>On an analog neutral-atom device the supplier might place two atoms close enough that exciting one makes exciting the other difficult. That can represent competing payments. Laser pulses steer the system, and a final readout gives a candidate bit string. A physical interaction can be imperfect. Check every result against the original slot rule.</p>
<p>Ask for a device job record, the control limits and the actual inputs and outputs. For a gate machine ask how many sequential layers remained after translating the circuit to that hardware. This is the compiled depth. Moving information between distant wires can turn one logical operation into several physical gates. A simulator predicts readings in software. Hardware produces readings subject to noise. A classical loop around either can dominate the clock. A demonstration that prepares an answer already known to the operator tests preparation, leaving the search problem open.</p>
</details>

## Reconstruct the clock and challenge the headline

Start when the workload is ready for encoding. Include waiting for access, solver execution and checking the returned schedule. Count a result delivered at exactly ten seconds as on time. A fast answer with a missed payout still fails. The file reports misses but contains no payment instructions. Treat zero reported misses as a provisional check pending independent replay.

Before running the audit, pick one hybrid day and total its four timing fields manually. Keep the two failure reasons separate so an engineer can challenge the right assumption.

<details><summary>Check your timeline against hybrid days 1 and 2</summary>
<pre>                  Encode   Wait   Run   Verify   Delivered   Payouts
Day 1                2   +  3   +  2  +   1    =   8 s     one missed
Day 2                2   +  8   +  2  +   1    =  13 s     complete</pre>
<p>Both runs took two seconds. The first needs a correct plan. The second needs at least three seconds taken out of the full journey. Even an instant solver would still take 2 + 8 + 0 + 1 = 11 seconds on day 2.</p>
</details>

```python
def evaluate(row, deadline=10, queue_free=False):
    elapsed = sum(int(row[k]) for k in ("encoding_s", "run_s", "check_s"))
    if not queue_free:
        elapsed += int(row["queue_s"])
    reasons = []
    if elapsed > deadline:
        reasons.append("late")
    if int(row["missed_payouts"]) != 0:
        reasons.append("missed payout")
    return elapsed, reasons

def audit(method, deadline=10, queue_free=False):
    batch = [r for r in rows if r["method"] == method]
    passed = 0
    for row in batch:
        seconds, failures = evaluate(row, deadline, queue_free)
        passed += int(not failures)
        print(method, row["day"], seconds, failures or "pass")
    cash = mean(float(r["cash_millions"]) * 1_000_000 for r in batch)
    return passed, cash if passed == len(batch) else None

scores = {method: audit(method) for method in methods}
print("Valid days and eligible average cash in AED", scores)
```

The hybrid headline averages AED 9 million over four days. That average includes a day when the service missed a payout. A schedule that omits an obligation can look cheap. The two eligible methods tie at AED 10.25 million. The GPU method has more room before the deadline in this sample. Neither four-day record establishes reliability on unseen peak days.

## Price a proposed fix

The supplier offers a dedicated queue. Give it the most favourable assumption of zero waiting. Predict which failure disappears. For a procurement illustration assume each submitted attempt costs AED 8 for MIP, AED 14 for GPU and AED 18 for hybrid, including failed attempts. Keep these invented fees separate from the measured timing file. No dedicated access fee has been quoted.

```python
no_queue, _ = audit("hybrid", queue_free=True)
fees = {"MIP": 8, "GPU": 14, "hybrid": 18}

def cost_per_valid(method):
    valid, _ = scores[method]
    attempts = sum(r["method"] == method for r in rows)
    return fees[method] * attempts / valid if valid else None

for method in methods:
    print(method, "AED per valid delivery", cost_per_valid(method))
```

The hybrid base service spends AED 72 for two usable results. That is AED 36 per valid delivery before fallback costs. Removing queue time cannot restore a missing payment. The assumed MIP fee wins a cost tie-break, but one MIP run uses the entire deadline. If fallback takes several seconds, launching it only after ten seconds is already too late.

## Would retrying rescue a probabilistic solver?

Suppose a separate laboratory test finds a usable plan on half the attempts. Two independent tries fail together with probability 0.5 × 0.5 = 0.25. The chance of at least one success is the remaining 75%. Three tries raise it to 87.5%. If each complete attempt takes four seconds, only two fit sequentially in ten seconds. That leaves a one-in-four risk of needing the fallback, even with two attempts.

This calculation assumes fresh independent attempts with the same success rate. A bad encoding can spoil every attempt. The four different business days above cannot establish a retry probability for one fixed workload.

## Run an independent acceptance test

Operations brings a new condition. On peak days the desk reserves two seconds for downstream release, leaving eight seconds for the verified schedule. A revised hybrid trial reports the following three runs. All have the same encoding, execution and verification durations. The queue and payout checks differ.

| Trial | Encoding | Queue | Run | Check | Misses |
|---|---:|---:|---:|---:|---:|
| A | 2 | 3 | 2 | 1 | 0 |
| B | 2 | 4 | 2 | 1 | 0 |
| C | 2 | 0 | 2 | 1 | 1 |

Write your own rule in `my_accept` using the five arguments. Return a Boolean. Run it against the new cases. Then rerun the original four days with the shorter deadline and decide which baseline the supplier must beat. The extra trials exercise the rule separately from the comparison.

```python
def my_accept(encoding, queue, run, check, misses):
    return None  # Replace with your acceptance rule.

trials = [(2, 3, 2, 1, 0), (2, 4, 2, 1, 0), (2, 0, 2, 1, 1)]
answers = [my_accept(*t) for t in trials]
if None not in answers:
    assert answers == [True, False, False], "Check the deadline boundary and the misses."
    assert my_accept(1, 0, 6, 2, 0) is False, "Include verification time."
    assert my_accept(1, 0, 2, 1, 0) is True, "Accept valid early deliveries too."
    print("Acceptance tests passed")
else:
    print("Complete my_accept and rerun for an independent check.")

peak_scores = {m: audit(m, deadline=8)[0] for m in methods}
metrics = dict(benchmark_days=4, classical_passes=scores["MIP"][0],
               gpu_passes=scores["GPU"][0], hybrid_passes=scores["hybrid"][0],
               hybrid_no_queue_passes=no_queue, hybrid_cost_per_valid_aed=cost_per_valid("hybrid"),
               peak_gpu_passes=peak_scores["GPU"], peak_mip_passes=peak_scores["MIP"],
               acceptance_checked=answers == [True, False, False])
```

<details><summary>Check your independent rule and baseline</summary>
<p>Use <code>return encoding + queue + run + check &lt;= 8 and misses == 0</code>. A finishes exactly on time, B is late and C misses a payout. At eight seconds MIP passes two days because days 2 and 4 require nine and ten seconds. GPU passes four and hybrid passes two. Use GPU as the qualifying peak-day reference.</p>
</details>

## Specify a replay another team could reproduce

Freeze the constraints, deadline, cost assumptions and test data before inviting bids. Give each team equal access to tuning examples. Keep peak days and delayed receipts unseen until evaluation. Run each method repeatedly on the same workloads in random order, retaining timeouts and retries. Save input versions, settings, random seeds, queue timestamps, invoices and returned plans.

Have a separate checker rebuild cash balances and verify every obligation against the original inputs. Report failures by cause, slowest deliveries, cash on matched valid days and total fees including backups. Test a classical version of the supplier’s pipeline with its quantum step replaced to isolate the contribution of that step.

## Transfer the test to a quantum AI pitch

A supplier now wants to rank the alerts from Workshop 06. It converts the amount to a Y rotation at 30° per AED 1,000, then learns a further turn from labelled alerts. Before training, try AED 12,000 and 24,000 with both flags fixed. What information survives?

The first turn is 360° for one alert and 720° for the other. The readings repeat every full turn. Those preparations differ only by a global phase. A shared extra turn cannot separate them. This is a failure of the **encoding**, the rule that turns the data into a state.

Use the same rule as Workshop 13. Halve the total Y turn, take its sine and square it to get the chance of reading one. Start with zero learned adjustment. Then the loop at the end tries two further adjustments to see whether the collision survives.

```python
from math import radians, sin, isclose

def quantum_score(amount, learned_turn, per_thousand):
    turn = amount / 1000 * per_thousand + learned_turn
    return sin(radians(turn / 2))**2

for scale in (30, 5):
    scores = [quantum_score(a, 0, scale) for a in (12_000, 24_000)]
    print("Degrees per thousand", scale, "· ideal chances", [round(x, 3) for x in scores])
for adjustment in (0, 45, 90):
    assert isclose(quantum_score(12_000, adjustment, 30),
                   quantum_score(24_000, adjustment, 30), abs_tol=1e-12)
```

At 5° per thousand the turns are 60° and 120°. The two ideal outputs are 25% and 75%. We can distinguish those amounts now. We still have no evidence that the more expensive alert has greater risk. Check other pairs and compare against the tree on the same six-slot mornings.

A **variational quantum classifier** can use a classical computer to adjust circuit angles to reduce prediction errors. This example computes exact probabilities in Python and fits no angles. On hardware, even one pass over 2,400 alerts at two circuit settings and 100 shots per setting would take 2,400 × 2 × 100 = 480,000 shots. Ask what the full training and prediction budget buys over the classical baseline.

<details><summary>“If a hybrid pilot beats the old desk, does that prove the quantum part helped?”</summary>
<p>It supports a claim about the tested service as a whole. A better classical scheduler or new preprocessing might explain the gain. Hold those improvements fixed and replace only the quantum step. This comparison is called an ablation.</p>
</details>

**Move on when** you can reject an attractive but invalid average, implement a deadline test and specify what evidence would reverse your recommendation. Defer hardware selection until the supplier delivers replayable results.

**Decision note.** Recommend purchase, a bounded trial or rejection. Name the fallback, its launch condition, a numerical reason for your choice and a result that would change it.

**Mental model.** A useful schedule meets every obligation before the deadline. Compare full delivery costs first, then change one component at a time to find the source of any advantage.
