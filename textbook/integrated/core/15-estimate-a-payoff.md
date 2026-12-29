# How accurate must a quantum payoff estimate be to change a price?

The supplier now offers a pricing engine. Treasury wants a hedge that pays when emergency funding costs rise above an agreed level. The supplier promises fewer simulations. Before comparing algorithms, decide how much error the quote can tolerate and how to detect an incorrect payoff model.

## Price a contract you can check exactly

Assume three possible funding charges at expiry. The hedge pays the excess above AED 1,000, with a maximum payout of AED 1,000. For a charge of AED 1,400 the excess is AED 400. For AED 2,300 the excess is AED 1,300 but the contract pays only AED 1,000.

Give the charges of AED 900, 1,400 and 2,300 pricing weights of 50%, 30% and 20% respectively in this fictional market. A payment at expiry is worth 98% of its amount today. Ignore fees and counterparty losses. The model price is the weighted mean payout times this discount factor. Predict the price before running the cell.

<details><summary>Build the price from ten weighted tickets</summary>
<p>Imagine five tickets pay zero, three pay AED 400 each and two pay AED 1,000 each. The ten pay 0 + 1,200 + 2,000 = AED 3,200. One ticket is worth an average AED 320 at expiry. Apply the supplied exchange between future and present money once, giving 320 × 0.98 = AED 313.60 today. These are weights for pricing the contract. You would need separate evidence to forecast how often each charge actually occurs.</p>
<p>The right to receive the excess is a call option. The threshold is its strike. Another way to make the cap is to buy the excess above 1,000 and give up the excess above 2,000. At 2,300 you receive 1,300 and give back 300. This pair is called a call spread.</p>
</details>

```python
from math import asin, sin, sqrt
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

```python
from math import ceil

spread = discount * sqrt(sum(w * (x - mean)**2 for w, x in zip(weights, payouts)))
draws_needed = ceil((2 * spread / 4)**2)
print("Approximate draw requirement", draws_needed)

def simulate(draws):
    sample = Random(15).choices(payouts, weights, k=draws)
    estimate = discount * sum(sample) / draws
    print(draws, "price", round(estimate, 2), "absolute error",
          round(abs(price - estimate), 2), "allowance", round(2 * spread / sqrt(draws), 2))

for count in (1000, 4000, draws_needed):
    simulate(count)
```

## Encode an average as a probability

Imagine choosing one of the ten tickets and lighting a lamp. A zero payout never lights it. For an AED 400 payout it lights 40% of the time. For AED 1,000 it always lights. Predict how many lights you expect in 100 independent tries.

<pre>
Scenario weight     Chance of light within branch    Share of all tries
50%   AED   0    →               0%                 →   0%
30%   AED 400    →              40%                 →  12%
20%   AED 1,000  →             100%                 →  20%
                                               Total   32%
</pre>

Multiply along a branch, then add across distinct scenarios. Lighting means reading 1 on an extra **flag qubit**. For instance, give the three scenarios the two-bit labels 00, 01 and 10. Leave 11 with zero amplitude. The labels stay distinct, so the probabilities add here. Half the tickets pay something, but the lamp lights only 32% of the time because a partial payout can leave it dark. The amplitude of each scenario starts at the square root of its weight. Within it, turn the flag so its chance of 1 is the payout divided by the cap. Undo the scaling at the end. A 32% chance means 0.32 × 1,000 × 0.98 = AED 313.60.

Recall the Y rotation in Workshop 13. Starting at zero, the amplitude for one is the sine of half the turn. We want its square to be 0.40. Take the square root for the amplitude, undo the sine with `asin`, then double the angle. Python uses radians, so convert to degrees for display.

```python
from math import degrees, isclose

turn = 2 * asin(sqrt(400 / cap))
print("Middle ticket · turn in degrees", round(degrees(turn), 2))
flag_rate = sum(w * (x / cap) for w, x in zip(weights, payouts))
assert isclose(sin(turn / 2)**2, 0.4)
assert isclose(flag_rate * cap * discount, price)
```

## What does an extra trip through the circuit buy?

Simply counting flags is still sampling. Try a starting probability of 25%. Its amplitude is 0.5, the sine of 30°. Draw an arrow 30° above the flag-zero axis. Reversing the flag-one sign reflects it down to −30°. Reflecting about the original 30° direction takes it from 60° below that direction to 60° above it, landing at 90°. Now the flag is certain. Another pair takes it to 150°, whose squared sine is back to 25%.

This is the same two-reflection idea as the schedule search. Call the starting angle $\theta$ (theta) and the number of reflection pairs $k$. Each pair adds twice the original angle. Starting with one copy and adding two per pair gives $(2k+1)\theta$. Square the sine of the resulting angle for the new flag probability. Inferring the original probability from these experiments is **amplitude estimation**.

One amplified rate can correspond to several starting angles. At one pair, a starting angle of 10° produces 30° and a starting angle of 50° produces 150°. Both give 25% after amplification. Use several depths to resolve ambiguities. This small simulator draws counts at each depth and searches for a starting probability consistent with all of them. It uses the known answer to simulate observations only. The fitting function receives counts alone.

```python
def rate(probability, depth):
    angle = asin(sqrt(probability))
    return sin((2 * depth + 1) * angle)**2

def observe(probability, shots=200):
    rng = Random(123)
    return {k: sum(rng.random() < rate(probability, k) for _ in range(shots)) / shots
            for k in (0, 1, 2, 4)}

def fit(rates):
    def loss(p):
        return sum((rate(p, k) - observed)**2 for k, observed in rates.items())
    return min((i / 1000 for i in range(1001)), key=loss)

rates = observe(mean / cap)
estimate = fit(rates) * cap * discount
print("Depth and flag rates", rates)
print("Fitted price", round(estimate, 2), "absolute error", round(abs(estimate - price), 2))
```

Check the two different angles. The 78.46° gate applies only to the middle ticket. The whole prepared state has a flag probability of 0.32, giving a starting angle of about 34.45°. One pair takes that to roughly 103.35°. The predicted flag rate is now about 94.67%. How close was the simulated rate at depth one?

The grid spacing of 0.001 corresponds to AED 0.98. Even when the true probability lies on the grid, noisy counts can select the wrong point. A single small error cannot establish a confidence guarantee.

The four depths use 800 shots in total. Each shot requires an initial preparation plus a preparation and its inverse for every pair of reflections. Counting those operations gives 200 × (1 + 3 + 5 + 9) = 3,600 calls. Include that work, payoff arithmetic, error control and classical fitting in any cost comparison. Compare against direct summation here and efficient classical sampling on a larger case.

## Can detector noise move the quote outside the limit?

Return to the simplest experiment, with **zero reflection pairs**. The true flag rate is 32%. Imagine 10,000 shots with the 8% detector error from Workshop 13. Of 3,200 expected ones, 3,200 × 0.92 = 2,944 survive. Of 6,800 expected zeros, 6,800 × 0.08 = 544 appear as ones. The desk sees 3,488 ones on average, or 34.88%. The two mistakes only cancel for an even split.

That gives 0.3488 × 1,000 × 0.98 ≈ AED 341.82. The error is AED 28.22 against a total budget of AED 10. Even unlimited shots would converge to the wrong quote.

Can we work backwards? For a true rate `p` the detector reports 0.08 + 0.84 × p on average. Subtract 0.08, then divide by 0.84 to recover the original rate. Using a measured error rate to reduce bias in a result is **error mitigation**. It corrects an average under a model. It cannot identify which individual readings were wrong.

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

## Find a risk that more samples cannot fix

A reviewer moves two percentage points of pricing weight from the lowest charge to the highest. Leave the middle scenario unchanged. Calculate the new exact price yourself. Enter your answer and decide whether even a perfect estimate under the old weights would meet the total tolerance under the revised assumptions.

```python
my_price = None
revised = discount * sum(w * x for w, x in zip([0.48, 0.30, 0.22], payouts))
if my_price is not None:
    assert abs(my_price - revised) < 0.005, "Apply the cap before discounting."
    print("Correct revised price")
metrics = dict(reference_price_aed=round(price, 2), fitted_price_aed=round(estimate, 2),
               input_shift_aed=round(revised - price, 2), planned_draws=draws_needed)
```

<details><summary>Check the revised quote</summary>
<p>The shift adds 2% of AED 1,000 at expiry, worth AED 19.60 today. The price becomes AED 333.20. The change exceeds the entire AED 10 tolerance. Challenge the input weights before purchasing more computing capacity.</p>
</details>

<details><summary>“The starting chance was 25% and the lamp always lit after one pair. Did the payout quadruple?”</summary>
<p>The circuit changed the chance you observe. The contract stayed fixed. Estimate the starting chance before converting it to dirhams. Multiplying the amplified rate directly by the cap would price a different quantity.</p>
</details>

**Move on when** you can turn an AED tolerance into a sampling target, explain why deeper circuits cost more per shot and distinguish sampling error, detector bias and an input error. Defer formal query complexity and market calibration.

**Decision note.** Would you buy the pricing service for this contract? Identify the baseline, the dominant risk in the revised case and evidence needed for a larger portfolio.

**Mental model.** A payoff can be encoded as a chance by scaling it into the range from zero to one. Extra circuit depth changes how you measure that chance, while pricing still depends on the contract and the scenario weights.
