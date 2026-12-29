# Should the bank pay for a hybrid quantum scheduler?

The supplier’s slide says the hybrid solver runs in two or three seconds and uses less cash than either classical alternative. Operations needs a verified schedule within ten seconds on every day, with zero missed payouts. You have four days of fictional results and a meeting with the investment committee. Decide what you can defend, then specify the next test.

## Set the acceptance rule before looking at winners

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

## Reconstruct the clock and challenge the headline

Start when the workload is ready for encoding. Include waiting for access, solver execution and checking the returned schedule. Count a result delivered at exactly ten seconds as on time. A fast answer with a missed payout still fails. The file reports misses but contains no payment instructions. Treat zero reported misses as a provisional check pending independent replay.

Before running the audit, pick one hybrid day and total its four timing fields manually. Keep the two failure reasons separate so an engineer can challenge the right assumption.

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

**Move on when** you can reject an attractive but invalid average, implement a deadline test and specify what evidence would reverse your recommendation. Defer hardware selection until the supplier delivers replayable results.

**Decision note** Recommend purchase, a bounded trial or rejection. Name the fallback, its launch condition, a numerical reason for your choice and a result that would change it.
