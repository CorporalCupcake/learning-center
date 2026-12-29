# How accurate must a quantum payoff estimate be to change a price?

The supplier now offers a pricing engine. Treasury wants a hedge that pays when emergency funding costs rise above an agreed level. The supplier promises fewer simulations. Before comparing algorithms, decide how much error the quote can tolerate and how to detect an incorrect payoff model.

## Price a contract you can check exactly

Assume three possible funding charges at expiry. The hedge pays the excess above AED 1,000, with a maximum payout of AED 1,000. For a charge of AED 1,400 the excess is AED 400. For AED 2,300 the excess is AED 1,300 but the contract pays only AED 1,000.

Use the supplied pricing weights as assumptions for this fictional market. A payment at expiry is worth 98% of its amount today. Ignore fees and counterparty losses. The model price is the weighted mean payout times this discount factor. Predict the price before running the cell.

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

Prepare a quantum state with one branch per scenario. Each branch starts with amplitude equal to the square root of its weight. Add a flag qubit and rotate it so its probability of one equals the branch payout divided by the cap. In the middle branch the joint probability of that scenario and flag one is 0.3 times 0.4, or 0.12. Add the last branch’s 0.20 to get 0.32. Multiplying by the cap and discount recovers today’s price.

Simply counting flags is still sampling. **Amplitude estimation** uses interference to learn the probability. Write it as the squared sine of an angle. Repeated pairs of reflections rotate the state in the plane spanned by the flag-zero and flag-one components. After $k$ pairs the angle becomes $(2k+1)\theta$. A small change in the initial angle can now produce a larger change in the flag rate.

One amplified rate can correspond to several starting angles. Use several depths to resolve ambiguities. This small simulator draws counts at each depth and searches for a starting probability consistent with all of them. It uses the known answer to simulate observations only. The fitting function receives counts alone.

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

The grid spacing of 0.001 corresponds to AED 0.98. Even when the true probability lies on the grid, noisy counts can select the wrong point. A single small error cannot establish a confidence guarantee.

The four depths use 800 shots in total. Each shot requires an initial preparation plus a preparation and its inverse for every pair of reflections. Counting those operations gives 200 × (1 + 3 + 5 + 9) = 3,600 calls. Include that work, payoff arithmetic, error control and classical fitting in any cost comparison. Compare against direct summation here and efficient classical sampling on a larger case.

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

**Move on when** you can turn an AED tolerance into a sampling target, explain why deeper circuits cost more per shot and isolate an input error. Defer formal query complexity and market calibration.

**Decision note** Would you buy the pricing service for this contract? Identify the baseline, the dominant risk in the revised case and evidence needed for a larger portfolio.
