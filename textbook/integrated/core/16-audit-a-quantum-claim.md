# Should the bank pay for a hybrid quantum scheduler?

The supplier’s slide says the hybrid solver runs in two or three seconds and uses less cash than either classical alternative. Operations needs a verified schedule within ten seconds on every day, with zero missed payouts. You have four days of fictional results and a meeting with the investment committee. Decide what you can defend, then specify the next test.

## Set the acceptance rule before looking at winners

Recall Workshop 14. The two bits give slots for A and B, in that order. Zero means morning and one means noon. Both in the morning (`00`) exceed the credit line. Either plan with A at noon (`10` or `11`) misses its deadline. Only `01` works.

The credit line and deadline are **constraints**. Among plans that meet them, we want the smallest cash requirement. That is the **objective**. A solver that merely charges a small penalty for a missed deadline can still prefer a late plan. Keep the bank’s checks independent of the solver.

The mixed-integer programme (MIP) represents discrete choices such as payment slots with variables and explicit constraints. The GPU alternative uses a graphics processor to run calculations in parallel. The supplier calls its service hybrid because it combines classical and quantum processing. These labels reveal little about implementation. Ask for solver versions, tuning budgets and the exact inputs each method received.

For this exercise, first reject a method if any day fails. Among eligible methods prefer the lowest average cash requirement. Keep operating cost separate. Cash tied up for settlement is a balance the bank needs to fund. It is not an expense of the same amount.

## Can an analog processor enforce the bank’s rule with two atoms?

Put two neutral atoms close together. A laser can lift either one from its ground state, recorded as 0, into a highly excited state, recorded as 1. When one is excited, their interaction changes the energy required to excite the other. The same laser is now poorly tuned to that second transition. This suppression of simultaneous excitation is called **Rydberg blockade**.

Here the operator sets the atom layout and the strength and duration of a shared laser pulse. The atoms evolve under those controls until measurement. That is an example of **analog quantum computing**. The result can still be an ordinary pair of bits.

<pre>Start at 00 → drive both atoms equally → measure
              ├─ 00   neither excited    → cash limit fails
              ├─ 01   only B excited     → usable
              ├─ 10   only A excited     → A misses its deadline
              └─ 11   both excited       → suppressed by blockade</pre>

Suppose we make the blockade perfect. Does that guarantee a usable schedule? The pulse treats A and B identically. If it puts exactly one atom into the excited state, we get `01` and `10` equally often. The physical interaction has removed one forbidden combination. It has no information about A’s earlier deadline.

### Predict what a longer pulse will do

Start at `00` every time. In this ideal model a steady, resonant pulse moves the pair between `00` and an equal superposition of `01` and `10`. We measure duration in units of the time to reach the first maximum of single excitation. This is a different calibration from the waiting time in Workshop 14.

- At duration 1 the pair makes a 180° turn. One atom is excited with certainty. Half the shots yield usable plans.
- At duration 0.5 the turn is 90°. Use the half-angle rule from Workshop 13. The squared sine of 45° is 0.5. Half of that goes to `01`, so only 25% pass.
- At duration 2 the pair has turned through 360°. Predict the plan before running the cell.

### Turn the supplier’s claim into a testable circuit

You have no access to the laser. Build a **digital simulation** of the promised ideal output from `00`, then test the feedback logic against that. The simulator cannot certify an atom layout or a hardware runtime. [Gaëtan and colleagues’ experiment](https://arxiv.org/abs/0810.2960) describes the physical effect.

Keep the AB convention from Workshop 14. The first rotation on B controls how much probability leaves `00`. A controlled Hadamard (`ch`) then splits the `01` branch equally into `01` and `11`. One CX moves `11` to `10`. Which wire should control it so that `01` stays put?

A [Qiskit Parameter](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.circuit.Parameter) is a named slot in a circuit. Bind it to a number with `assign_parameters`. This lets the laptop test many settings with the same gate sequence. Here π times the duration is the turn in radians.

```python
from math import pi, isclose
from qiskit import QuantumCircuit, transpile
from qiskit.circuit import Parameter
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector

A, B = 1, 0
turn = Parameter("turn")
template = QuantumCircuit(2)
template.rx(turn, B)
template.ch(B, A)
template.cx(A, B)
print(template.draw("text"))

def bind(duration):
    return template.assign_parameters({turn: pi * duration})
```

**An independent check before tuning.** The supplier claims the middle setting eliminates simultaneous excitation and favours `01` over `10`. Test both parts. Write the body below using `bind(duration)` and `Statevector.from_instruction`. Return the probabilities as a four-entry array in `00, 01, 10, 11` order. Predict whether more tuning can fix the deadline problem.

```python
def plan_probabilities(duration):
    return None  # Return the four ideal probabilities.

def validate_model(predict):
    for duration, usable in [(0, 0), (.5, .25), (1, .5), (2, 0)]:
        p = predict(duration)
        if p is None:
            print("Bind the circuit, simulate, and use .probabilities().")
            return False
        print(duration, "·", [round(float(v), 3) for v in p])
        if len(p) != 4 or not all(isclose(x, y, abs_tol=1e-9)
                                  for x, y in zip(p, [1 - 2*usable, usable, usable, 0])):
            print("Check the angle, the order AB and which wire controls the last CX.")
            return False
    return True

model_checked = validate_model(plan_probabilities)
```

<details><summary>Compare the result with the supplier’s promise</summary>
<p>Use <code>return Statevector.from_instruction(bind(duration)).probabilities()</code>. At duration 1 the 11 probability is zero, yet both 01 and 10 have probability ½. At every duration the split is symmetric. Adjusting the duration cannot favour one customer. You would need a different control or classical rule.</p>
</details>

## Who chooses the next pulse in a hybrid workflow?

Suppose the supplier sends back 100 measured plans. The laptop counts how many satisfy the bank’s rule. It can now adjust the next pulse, run another batch and compare the counts. This feedback between a computer and a quantum processor is a **classical–quantum hybrid workflow**. Here Python simulates both sides.

<pre>Laptop chooses duration → processor prepares, drives and measures fresh pairs
           ↑                                    ↓
           └──── laptop checks the plans and chooses the next trial</pre>

Try 0.50 and 0.75 first. If the longer pulse produces more usable plans, try 1.00 next. Otherwise try 0.25. Freeze the best of the three settings and test it on 400 fresh shots. This small search rule is deliberately simple. It sees only the measured counts, even though you know the ideal probabilities.

```python
def measure_batch(duration, shots, seed):
    job = bind(duration)
    job.measure_all()
    result = StatevectorSampler(seed=seed).run([job], shots=shots).result()
    return result[0].data.meas.get_counts()

def tune_pulse(shots=100, seed=16):
    scores = {}
    def trial(duration):
        counts = measure_batch(duration, shots, seed + len(scores))
        scores[duration] = counts.get("01", 0)
        print("Duration", duration, "· accepted", scores[duration], "of", shots)
    trial(.50)
    trial(.75)
    trial(1.0 if scores[.75] > scores[.50] else .25)
    return max(scores, key=scores.get)

batch_size = 100
chosen = tune_pulse(batch_size)
fresh_counts = measure_batch(chosen, 400, seed=101)
print("Frozen setting", chosen, "· fresh results", fresh_counts)
print("Total shots with tuning", 3 * batch_size + 400)
```

**Why did a shorter pulse win?** In the supplied run, 0.75 wins on 54 usable plans out of 100. On fresh shots it gives 176 out of 400, or 44%. Its ideal probability is about 42.7%, below the 50% at duration 1. When we choose the best of several noisy estimates, we tend to pick one that got lucky. The fresh batch tells us what the chosen setting delivers without the benefit of that selection.

**Stress the tuning budget.** Try `tune_pulse(shots=5, seed=3)`. Watch the third setting, then vary the seed. The algorithm can skip the best setting after just two unlucky batches. The 400 fresh shots are for reporting performance at the frozen choice. Picking a new winner using those shots would turn the test into more training.

<details><summary>Can a device yielding roughly half usable samples still meet a service deadline?</summary>
<p>One usable candidate may suffice for one job. Count all tuning and evaluation shots and the time spent checking the answers. The sample fraction and the fraction of jobs completed by the deadline answer different questions. Here a classical check already tells us which single plan works.</p>
</details>

### Why does the supplier’s circuit look cheaper than ours?

The diagram has a controlled H. A target machine might only support certain rotations, a square root of X, X and CX. [Transpilation](https://quantum.cloud.ibm.com/docs/en/api/qiskit/compiler) translates the job into available instructions. **Depth** counts sequential layers of operations. **Gate count** counts every operation, including ones that can run together.

**Challenge the cost claim.** Compile the same bound circuit at two optimisation levels. Which number would you quote if the dealer charged for each two-qubit gate? Confirm the ideal output survived the translation. This illustrative gate set has no real device timing or connectivity constraints.

```python
original = bind(chosen)
print("Before", original.depth(), dict(original.count_ops()))
for level in (0, 3):
    compiled = transpile(original, basis_gates=["rz", "sx", "x", "cx"],
                         optimization_level=level, seed_transpiler=16)
    print("Level", level, "depth", compiled.depth(), "gates", dict(compiled.count_ops()))
    assert Statevector.from_instruction(compiled).equiv(Statevector.from_instruction(original))
```

That check covers the input `00` used in this job. To claim the operation works on arbitrary inputs, use the operator check from Workshop 14. For a hardware estimate also request the actual target, connectivity, error rates and queue time. A shallow diagram alone cannot establish elapsed time.

### Two meanings of hybrid

| What to check | Control inside one run | Feedback between runs |
|---|---|---|
| Which operations are combined? | Digital gates and a period of analog interaction | Classical decisions and quantum measurements |
| When does the combination happen? | Before readout, while amplitudes can interfere | After readout, using recorded bits to plan a fresh batch |
| Example | Workshop 14 uses H, an interaction and H again | The laptop chooses a new pulse from valid plan counts |

A supplier can use either approach or both. Ask them to draw where measurement happens and what changes because of the result.

<details><summary>What if the supplier sends gates instead of a pulse?</summary>
<p>A gate circuit can change phases according to plan costs and then mix amplitudes across plans. Repeating those two operations with adjustable angles is the idea behind QAOA, the quantum approximate optimisation algorithm. A classical optimiser can tune the angles using measured costs between batches. The circuit is digital and the overall workflow is hybrid.</p>
<p>Ask for the actual device job, control limits and the number of sequential gate layers after translating the circuit to the hardware. This is the compiled depth. A longer sequence leaves more opportunities for noise. An implementation that merely prepares a known answer tests preparation alone.</p>
</details>

## Inspect the supplier’s four days

The file contains a separate fictional service benchmark. Its “hybrid” label leaves the hardware and controls unspecified. The pulse simulation above cannot tell us what produced these rows. Each day must have exactly one record per method. Dropping a difficult day could hide a failure.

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
metrics = dict(pulse_duration=chosen, tuning_shots=3 * batch_size,
               usable_on_400_fresh_shots=fresh_counts.get("01", 0),
               model_checked=model_checked, compiled_depth=compiled.depth(),
               benchmark_days=4, classical_passes=scores["MIP"][0],
               gpu_passes=scores["GPU"][0], hybrid_passes=scores["hybrid"][0],
               hybrid_no_queue_passes=no_queue, hybrid_cost_per_valid_aed=cost_per_valid("hybrid"),
               peak_gpu_passes=peak_scores["GPU"], peak_mip_passes=peak_scores["MIP"],
               acceptance_checked=model_checked and answers == [True, False, False])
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

**Investigate the collision before paying for training.** Use Qiskit’s [StatevectorEstimator](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.primitives.StatevectorEstimator) to inspect an average directly. Unlike a sampler, this estimator takes an unmeasured circuit and an observable, a quantity to average. Choose Z, which scores a 0 as +1 and a 1 as −1. If 75% give 0 and 25% give 1, the average is 0.75 − 0.25 = 0.5. So the chance of 1 is (1 − 0.5) ÷ 2 = 0.25. Each move from +1 to −1 changes the score by two.

Let `encoded` represent the amount and `adjustment` the learned turn. Both are angles in radians. Change the scale to see which information the circuit could use. `.data.evs` holds the expected value returned for each experiment.

```python
from math import radians
from qiskit.primitives import StatevectorEstimator
from qiskit.quantum_info import SparsePauliOp

encoded, adjustment = Parameter("amount"), Parameter("adjustment")
classifier = QuantumCircuit(1)
classifier.ry(encoded, 0)
classifier.ry(adjustment, 0)
observable = SparsePauliOp("Z")
estimator = StatevectorEstimator()

def risk_pair(scale, learned):
    jobs = []
    for amount in (12_000, 24_000):
        angles = {encoded: radians(amount / 1000 * scale), adjustment: radians(learned)}
        jobs.append((classifier.assign_parameters(angles), observable))
    return [(1 - float(item.data.evs)) / 2 for item in estimator.run(jobs).result()]

for scale in (30, 5):
    for learned in (0, 45, 90):
        print("Scale", scale, "adjustment", learned, [round(p, 3) for p in risk_pair(scale, learned)])
```

At 5° per thousand and zero adjustment the turns are 60° and 120°. The two ideal outputs are 25% and 75%. We can distinguish those amounts now. We still have no evidence that the more expensive alert has greater risk. At 90° adjustment, even that improved scale gives matching probabilities for this readout. A matching readout at one setting can hide different states, as in Workshop 13. Check other pairs and compare against the tree on the same six-slot mornings.

A **variational quantum classifier** can use a classical computer to adjust circuit angles to reduce prediction errors. This diagnostic sweeps three proposed adjustments without training a classifier. On hardware, even one pass over 2,400 alerts at two circuit settings and 100 shots per setting would take 2,400 × 2 × 100 = 480,000 shots. Ask what the full training and prediction budget buys over the classical baseline.

<details><summary>“If a hybrid pilot beats the old desk, does that prove the quantum part helped?”</summary>
<p>It supports a claim about the tested service as a whole. A better classical scheduler or new preprocessing might explain the gain. Hold those improvements fixed and replace only the quantum step. This comparison is called an ablation.</p>
</details>

**Move on when** you can bind and compile a circuit, explain the 50% limit, locate the feedback step and show the cost of one failed delivery. Defer hardware selection until the supplier delivers replayable results.

**Decision note.** Recommend purchase, a bounded trial or rejection. Name the fallback, its launch condition, a numerical reason for your choice and a result that would change it.

**Mental model.** The controls determine which plans the device can favour, and the classical loop decides what to try next. Judge the combined service by verified schedules delivered before the deadline at full cost.
