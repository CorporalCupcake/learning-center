# How accurate must a quantum payoff estimate be to change a price?

The supplier now offers a pricing engine. Treasury wants a hedge that pays when emergency funding costs rise above an agreed level. The supplier promises fewer simulations. Your job is to check the price by hand, build the same contract in Qiskit and repair a quote when the market changes. All the circuits run on your laptop.

## Price a contract you can check exactly

Assume three possible funding charges at expiry. The hedge pays the excess above AED 1,000, with a maximum payout of AED 1,000. For a charge of AED 1,400 the excess is AED 400. For AED 2,300 the excess is AED 1,300 but the contract pays only AED 1,000.

Give the charges of AED 900, 1,400 and 2,300 pricing weights of 50%, 30% and 20% respectively in this fictional market. A payment at expiry is worth 98% of its amount today. Ignore fees and counterparty losses. The model price is the weighted mean payout times this discount factor. Predict the price before running the cell.

<details><summary>Build the price from ten weighted tickets</summary>
<p>Imagine five tickets pay zero, three pay AED 400 each and two pay AED 1,000 each. The ten pay 0 + 1,200 + 2,000 = AED 3,200. One ticket is worth an average AED 320 at expiry. Apply the supplied exchange between future and present money once, giving 320 × 0.98 = AED 313.60 today. These are weights for pricing the contract. You would need separate evidence to forecast how often each charge actually occurs.</p>
<p>The right to receive the excess is a call option. The threshold is its strike. Another way to make the cap is to buy the excess above 1,000 and give up the excess above 2,000. At 2,300 you receive 1,300 and give back 300. This pair is called a call spread.</p>
</details>

```python
from math import asin, ceil, degrees, isclose, sin, sqrt
from random import Random

charges = [900, 1400, 2300]
weights = [0.5, 0.3, 0.2]
cap = 1000
discount = 0.98

def payoff(charge):
    return min(cap, max(0, charge - 1000))

payouts = [payoff(c) for c in charges]
mean = sum(w * x for w, x in zip(weights, payouts))
price = discount * mean
print("Payouts", payouts, "mean", mean, "present value", price)
assert round(price, 2) == 313.60
```

The desk allows AED 10 of absolute pricing error. Reserve AED 4 for uncertainty in the inputs, AED 2 for numerical approximations and AED 4 for statistical estimation. These allocations add conservatively if all three errors point the same way. They are targets that need evidence. A statistical interval can still miss.

## Establish a classical sampling baseline

For three scenarios use the exact sum. For millions of paths a common approach is **Monte Carlo**. Draw independent scenarios according to their weights, calculate each payout and average. The standard error of the discounted average equals the standard deviation of one discounted payout divided by the square root of the sample count.

Here we can compute that spread exactly. Use roughly two standard errors as a planning allowance for large samples. Quadrupling the draw count should halve the allowance. A single run may behave differently.

<details><summary>How do three payouts lead to tens of thousands of draws?</summary>
<p>Subtract the AED 320 mean from each payout to get −320, 80 and 680. Squaring removes the signs. Weight the squares just like the payouts. The three contributions are 51,200 + 1,920 + 92,480 = 145,600 squared dirhams. The square root puts the spread back in dirhams. Discount it to get about AED 373.94 for a single draw.</p>
<p>With 100 independent draws the average fluctuates about a tenth as much, since the square root of 100 is 10. To fit two standard errors into AED 4, divide twice the single-draw spread by the square root of the number of draws. Require that result to be at most 4. Multiply both sides by the square root and divide by 4. The square root must be at least twice the spread divided by 4. Square both sides to get 34,958.56 draws using unrounded values, then round up to 34,959. Independence matters. Repeating one random draw 100 times would buy no precision.</p>
</details>

**Would you trust one lucky trial?** A colleague wants to stop after 1,000 draws if the quote is within AED 4. Before running the cell, predict whether a larger sample must always reduce the actual miss. The same seed keeps the first 1,000 draws inside each longer sample.

```python
spread = discount * sqrt(sum(w * (x - mean)**2 for w, x in zip(weights, payouts)))
draws_needed = ceil((2 * spread / 4)**2)
print("Approximate draw requirement", draws_needed)

def simulate(draws):
    sample = Random(10).choices(payouts, weights, k=draws)
    estimate = discount * sum(sample) / draws
    print(draws, "price", round(estimate, 2), "absolute error",
          round(abs(price - estimate), 2), "allowance", round(2 * spread / sqrt(draws), 2))

for count in (1000, 4000, draws_needed):
    simulate(count)
```

The first trial misses by AED 2.35. At 4,000 draws the miss grows to AED 6.37, even as the allowance halves. The allowance describes how much repeated estimates tend to vary. Apply that distinction to the supplier’s best run too.

## Encode an average as a probability

Imagine choosing one of the ten tickets and lighting a lamp. A zero payout never lights it. For an AED 400 payout it lights 40% of the time. For AED 1,000 it always lights. Predict how many lights you expect in 100 independent tries.

<pre>
Scenario weight     Chance of light within branch    Share of all tries
50%   AED   0    →               0%                 →   0%
30%   AED 400    →              40%                 →  12%
20%   AED 1,000  →             100%                 →  20%
                                               Total   32%
</pre>

Multiply along a branch, then add across distinct scenarios. Lighting means reading 1 on an extra **flag qubit**. Half the tickets pay something, but the lamp lights only 32% of the time because a partial payout can leave it dark. Within each scenario, turn the flag so its chance of 1 is the payout divided by the cap. Undo the scaling at the end. A 32% chance means 0.32 × 1,000 × 0.98 = AED 313.60.

Recall the Y rotation in Workshop 13. Starting at zero, the amplitude for one is the sine of half the turn. We want its square to be 0.40. Take the square root for the amplitude, undo the sine with `asin`, then double the angle. Keep radians for Qiskit and convert to degrees only for display.

## Build the three-qubit contract in Qiskit

Label the three scenarios 00, 01 and 10 in order of increasing charge. Suppose a shot gives `101`. Read it as **1 | 01**. The leftmost bit is the lit flag on qubit 2. The last two bits say the charge was AED 1,400. The same charge can also give `001`, with the flag dark. Which control should trigger that 40% rotation?

| Scenario, in qubit 1 then qubit 0 order | Payout | What happens to the flag, initially zero |
|---|---:|---|
| 00 | AED 0 | Both controls are off. Leave it dark. |
| 01 | AED 400 | Qubit 0 is on. Apply the Y rotation above. |
| 10 | AED 1,000 | Qubit 1 is on. Flip the flag to one. |
| 11 | Unused | Give this label zero weight. |

`prepare_state` takes **amplitudes** in the order 00, 01, 10, 11. Load the square roots so that squaring a length recovers the market weight. Then `cry(angle, control, target)` applies a controlled Y rotation in radians. The familiar `cx(control, target)` handles the full payout. Look for the two control dots on the diagram.

```python
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

flag = 2
turn = 2 * asin(sqrt(payouts[1] / cap))

def payoff_circuit(market_weights):
    if len(market_weights) != 3 or min(market_weights) < 0 or not isclose(sum(market_weights), 1):
        raise ValueError("Supply three nonnegative market weights that sum to one.")
    qc = QuantumCircuit(3)
    amplitudes = [sqrt(w) for w in market_weights] + [0.0]
    qc.prepare_state(amplitudes, [0, 1], label="market")
    qc.cry(turn, 0, flag)
    qc.cx(1, flag)
    return qc

base = payoff_circuit(weights)
print("Middle ticket · turn in degrees", round(degrees(turn), 2))
print(base.draw(output="text"))
```

The shortcut works because the market never supplies `11`. With a fourth scenario, both controls would fire on that label. You would need to specify its payout and revisit the controls. This circuit also assumes the first payout is zero and the last is the cap.

### Check the circuit before spending shots

**Predict the branches.** If `101` has probability 30% × 40% = 12%, which other bit string should light the flag? How much weight will it add? In `probabilities([flag])[1]`, the list selects qubit 2 and the final index selects outcome one. Qiskit sums over both scenario wires for you.

```python
state = Statevector.from_instruction(base)
for bits, chance in state.probabilities_dict(decimals=8).items():
    print(f"Flag {bits[0]} · scenario {bits[1:]} · joint probability {chance:.0%}")

flag_rate = float(state.probabilities([flag])[1])
circuit_price = flag_rate * cap * discount
print(f"Flag on {flag_rate:.0%} · circuit AED {circuit_price:.2f} · reference AED {price:.2f}")
assert isclose(circuit_price, price), "Check which wire controls the partial payout."
```

The missing branch is `110`. It contributes the full 20% because every high-charge ticket lights the flag. The ideal simulation gives AED 313.60. A device returns measured bits, so now estimate the price from those bits alone.

## What does an extra trip through the circuit buy?

Simply counting flags is still sampling. Try a starting probability of 25%. Its amplitude is 0.5, the sine of 30°. Draw an arrow 30° above the flag-zero axis. Reversing the flag-one sign reflects it down to −30°. Reflecting about the original 30° direction takes it from 60° below that direction to 60° above it, landing at 90°. Now the flag is certain. Another pair takes it to 150°, whose squared sine is back to 25%.

This is the same two-reflection idea as the schedule search. Call the starting angle $\theta$ (theta) and the number of reflection pairs $k$. Each pair adds twice the original angle. Starting with one copy and adding two per pair gives $(2k+1)\theta$. Square the sine of the resulting angle for the new flag probability. Inferring the original probability from these experiments is **amplitude estimation**.

One amplified rate can correspond to several starting angles. At one pair, a starting angle of 10° produces 30° and a starting angle of 50° produces 150°. Both give 25% after amplification. Use several repetition counts to tell them apart.

In Workshop 14 we marked a valid schedule. Here `oracle.z(flag)` changes the sign of every branch with a lit flag. Pass the actual preparation to [Qiskit’s Grover operator](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.circuit.library.grover_operator) as `state_preparation=base` so it reflects around our weighted contract. The default would reflect around an equal superposition. Each call to `experiment` starts with a fresh copy so a previous trial cannot add extra steps. **Predict** whether a second pair of reflections will increase the flag count again.

```python
from qiskit.circuit.library import grover_operator
from qiskit.primitives import StatevectorSampler

oracle = QuantumCircuit(3)
oracle.z(flag)
step = grover_operator(oracle, state_preparation=base)

def experiment(k):
    qc = base.copy()
    for _ in range(k):
        qc.compose(step, inplace=True)
    return qc
```

We only want the lamp reading. Allocate three qubits and **one classical bit** with `QuantumCircuit(3, 1)`. Send qubit 2 into bit 0 with `measure`. The default classical register is named `c`, so its counts come from `data.c`. If you used `measure_all()` instead, you would have to collect every three-bit outcome starting with 1.

```python
def sample_flag(qc, shots, seed):
    measured = QuantumCircuit(3, 1)
    measured.compose(qc, inplace=True)
    measured.measure(flag, 0)
    job = StatevectorSampler(seed=seed).run([measured], shots=shots)
    return job.result()[0].data.c.get_counts()

shots = 200
rates = {}
for k in (0, 1, 2, 4):
    counts = sample_flag(experiment(k), shots, seed=15 + k)
    rates[k] = counts.get("1", 0) / shots
    print(f"{k} pairs · {counts} · flag on {rates[k]:.1%}")
```

Compare zero pairs with one pair and then two. The 78.46° gate applies only to the middle ticket. The whole preparation starts at a flag probability of 0.32, giving an angle of about 34.45°. One pair triples the angle to about 103.35°, giving roughly 94.67% lit. A second pair takes it to about 172.25°, dropping the rate below 2%. Deeper circuits can overshoot.

### Recover the price from counts

Would you accept this run under the AED 4 statistical allowance? Try each starting probability from zero to one in steps of 0.001. For each guess, predict all four rates. A good guess makes the sum of squared differences small. This is the same idea as fitting a quote in Workshop 04. Only the observed rates enter the fit.

```python
def rate(probability, k):
    angle = asin(sqrt(probability))
    return sin((2 * k + 1) * angle)**2

def fit(rates):
    def loss(p):
        return sum((rate(p, k) - observed)**2 for k, observed in rates.items())
    return min((i / 1000 for i in range(1001)), key=loss)

estimate = fit(rates) * cap * discount
shots_used = shots * len(rates)
preparation_calls = shots * sum(2 * k + 1 for k in rates)
print(f"Fitted AED {estimate:.2f} · miss AED {abs(estimate - price):.2f}")
print("Shots", shots_used, "· calls to preparation or its inverse", preparation_calls)
```

The spacing of 0.001 corresponds to AED 0.98. Even when the true probability lies on the grid, noisy counts can select the wrong point. Change `seed=15 + k` to `seed=27 + k`, rerun the sampling and fitting cells, and compare the miss with the AED 4 statistical allowance.

<details><summary>Does the same circuit still meet the allowance?</summary>
<p>With the supplied setup, the first estimate misses by AED 3.92 and the second by AED 4.90. Only the simulated draws changed. Picking the best seed would hide how often the method misses. Ask the supplier to report the share of independent trials within tolerance on cases chosen in advance.</p>
</details>

The four depths use 800 shots in total. Each shot requires an initial preparation plus a preparation and its inverse for every pair of reflections. Counting those operations gives 200 × (1 + 3 + 5 + 9) = 3,600 calls. Include that work, payoff arithmetic, error control and classical fitting in any cost comparison. Compare against direct summation here and efficient classical sampling on a larger case.

## Can detector noise move the quote outside the limit?

Return to the simplest experiment, with **zero reflection pairs**. The true flag rate is 32%. Imagine 10,000 shots with the 8% detector error from Workshop 13. Of 3,200 expected ones, 3,200 × 0.92 = 2,944 survive. Of 6,800 expected zeros, 6,800 × 0.08 = 544 appear as ones. The desk sees 3,488 ones on average, or 34.88%. The two mistakes only cancel for an even split.

That gives 0.3488 × 1,000 × 0.98 ≈ AED 341.82. The error is AED 28.22 against a total budget of AED 10. Even unlimited shots would converge to the wrong quote.

Can we work backwards? For a true rate `p` the detector reports 0.08 + 0.84 × p on average. Subtract 0.08, then divide by 0.84 to recover the original rate. Using a measured error rate to reduce bias in a result is **error mitigation**. It corrects an average under a model. It cannot identify which individual readings were wrong.

**Test a stale calibration.** Yesterday the detector flipped 5% of readings. Today it flips 8%. If we apply yesterday’s correction, will the remaining error fit under AED 10? Keep the actual detector fixed while varying the assumed rate.

```python
def mitigate(observed, assumed_flip):
    if not 0 <= assumed_flip < 0.5:
        raise ValueError("Use a symmetric error rate below 50% for this calibration.")
    return (observed - assumed_flip) / (1 - 2 * assumed_flip)

reported = 0.92 * flag_rate + 0.08 * (1 - flag_rate)
for assumed in (0, 0.08, 0.05):
    corrected = mitigate(reported, assumed) * cap * discount
    print(f"Assumed flip {assumed:.0%} · AED {corrected:.2f} · error {abs(corrected - price):.2f}")
```

<details><summary>Could an out-of-date calibration still fail the desk’s test?</summary>
<p>With a 5% calibration, subtract 0.05 from 0.3488 and divide by 0.90. The estimate is 0.332, giving AED 325.36. The AED 11.76 error still breaches the limit. Test both known inputs near the time of the job. A 50% symmetric flip would erase all information about the original rate, which is why the denominator would become zero. The calculation here uses expected counts. Finite samples add uncertainty, and this adjustment cannot reverse errors inside the circuit.</p>
</details>

## Repair the quote after a market update

A reviewer moves two percentage points of pricing weight from the lowest charge to the highest. Leave the middle scenario unchanged. Should the price rise or fall? Check the revision with the ideal simulator so that sampling noise cannot disguise a wiring mistake.

**Your turn.** The supplier’s function below contains two mistakes. First fix the wire in `probabilities` and rerun. If the old quote now matches, why does the revised quote still fail? Fix the input to `payoff_circuit` so that the same function works for a new market without editing any global variables. The last check puts all the weight on the middle ticket.

```python
def reprice(market_weights):
    candidate = payoff_circuit(weights)
    candidate_state = Statevector.from_instruction(candidate)
    lit = candidate_state.probabilities([0])[1]
    return float(lit * cap * discount)

updated = [0.48, 0.30, 0.22]
revised = discount * sum(w * x for w, x in zip(updated, payouts))
checks = []
for label, market, expected in [("Original", weights, price), ("Revised", updated, revised),
                                ("Middle only", [0, 1, 0], 400 * discount)]:
    quote = reprice(market)
    checks.append(abs(quote - expected) < 0.005)
    print(f"{label} · circuit AED {quote:.2f} · reference AED {expected:.2f}")

repricing_checked = all(checks)
if not checks[0]:
    print("Which wire records the payout? Reading the middle ticket alone gives 30% instead of 32%.")
elif not repricing_checked:
    print("The initial quote works. Does the preparation use the weights passed into the function?")
else:
    print("All three quotes agree to the nearest AED 0.01.")
```

<details><summary>Check the repair and the price change</summary>
<p>Use <code>candidate_state.probabilities([flag])[1]</code>. Wire 0 identifies the middle ticket in this market. Reading it prices 30% of the cap at AED 294. The flag includes the partial and full payouts, recovering AED 313.60 for the original weights.</p>
<p>Use <code>candidate = payoff_circuit(market_weights)</code> to rebuild the state for each market. The shift adds 2% of AED 1,000 at expiry, worth AED 19.60 today. The revised price is AED 333.20. The change exceeds the entire AED 10 tolerance. Even a perfect estimate using the older inputs fails.</p>
</details>

```python
metrics = dict(reference_price_aed=round(price, 2), fitted_price_aed=round(estimate, 2),
               circuit_price_aed=round(circuit_price, 2), revised_price_aed=round(reprice(updated), 2),
               repricing_checked=repricing_checked, shots_used=shots_used, preparation_calls=preparation_calls,
               input_shift_aed=round(revised - price, 2), planned_draws=draws_needed)
```

<details><summary>“The starting chance was 25% and the lamp always lit after one pair. Did the payout quadruple?”</summary>
<p>The circuit changed the chance you observe. The contract stayed fixed. Estimate the starting chance before converting it to dirhams. Multiplying the amplified rate directly by the cap would price a different quantity.</p>
</details>

**Move on when** your circuit passes all three quote checks and you can explain why more shots cannot fix a wrong wire, a biased detector or stale market weights. Count the work inside each shot before comparing costs.

**Decision note.** Would you buy the pricing service for this contract? Identify the baseline, the dominant risk in the revised case and evidence needed for a larger portfolio.

**Mental model.** A payoff can be encoded as a chance by scaling it into the range from zero to one. Extra circuit depth changes how you measure that chance, while pricing still depends on the contract and the scenario weights.
