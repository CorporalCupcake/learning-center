# Would you fund a quantum pricing pilot after this demo?

A supplier reports agreement with its own simulation to ten decimal places. Your CTO wants a five-minute demonstration using the TSLA quotes from Workshop 23. Show three comparisons. Does the circuit match the calculation it encodes? Does that calculation approximate the pricing model? Does the model agree with the market?

## Freeze the same contract and assumptions

Combine the right to buy at 240 with an obligation to sell at 245 if the other party exercises. At expiry, a stock price of 243 gives 3 on the first call and zero on the second. At 250 you receive 10 and give up 5. The most this **call spread** can pay is USD 5 per share. Ignore premiums when describing the final payout.

Use the 25 August 2023 [Cboe snapshot](https://datashop.cboe.com/option-eod-summary), 15 September expiry and Workshop 23’s assumptions. We keep the 240 midpoint fit even after discovering the 245 miss. Quietly refitting now would change the problem.

```python
from pilot import case, result
from math import exp, sqrt
import numpy as np
import pandas as pd
from scipy.stats import norm

quotes = pd.DataFrame(case("tsla-calls.csv")).astype(
    {"strike": float, "bid": float, "ask": float, "spot": float}).set_index("strike")
lower, upper = 240, 245
cap = upper - lower
spot = float(quotes.loc[lower, "spot"])
years, rate = 21 / 365, 0.05
discount = exp(-rate * years)
saved = result(23).get("metrics", {})
sigma = saved.get("annual_volatility", 0.440307300085647)
print("Workshop 23 fit" if "annual_volatility" in saved else "Worked fit", f"{sigma:.3%}")
```

**Set a benchmark before building the circuit.** The same expiry-only model gives each call a price. Subtract the upper call from the lower one to value the capped payout. For a market comparison, selling the spread means selling the lower call at its bid and buying back the upper call at its ask. Buying the spread reverses those sides. Predict where the model lands given that it overpriced the call we subtract.

```python
width = sigma * sqrt(years)
strikes = np.array([lower, upper])
d2 = np.log((spot / discount) / strikes) / width - width / 2
calls = spot * norm.cdf(d2 + width) - strikes * discount * norm.cdf(d2)
assert abs(calls[0] - quotes.loc[lower, ["bid", "ask"]].mean()) < 1e-6, "Recheck the frozen fit."
analytic = float(calls[0] - calls[1])
quote_low = float(quotes.loc[lower, "bid"] - quotes.loc[upper, "ask"])
quote_high = float(quotes.loc[lower, "ask"] - quotes.loc[upper, "bid"])
inside_market = quote_low <= analytic <= quote_high
print(f"Model USD {analytic:.4f} · indicative market {quote_low:.2f} to {quote_high:.2f}")
```

The model gives about 2.1185. The two quotes imply 9.55 − 7.40 = 2.15 on one side and 9.60 − 7.35 = 2.25 on the other. These are historical indications assembled from separate legs. Size, simultaneous fills, early exercise and costs remain untested.

## Replace a continuous market with a finite set of scenarios

Start with eight equally likely buckets under the model. The first covers the lowest 12.5% of model outcomes. Represent it by the midpoint of that probability range, 6.25%. Repeat for the other seven. **Predict** whether eight buckets can keep the pricing error under two cents per share, our illustrative numerical tolerance.

In the first bucket, the shock at 6.25% is about −1.53. At the fitted volatility the 21-day spread is about 0.106. A shock 1.53 spreads below the centre puts the share well below 240, so this row’s payout is zero. A row ending at 243 pays 3, and a row ending above 245 pays 5. That is why the code subtracts 240 and clips the result between 0 and 5.

The normal distribution’s inverse function, **norm.ppf**, turns each probability into a standardised shock. Scale it by the 21-day spread of returns. The exponential converts the resulting log change to a stock-price multiplier. Subtracting half the variance in the exponent makes the continuous model’s average expiry price equal its forward price. These are pricing scenarios under [Black–Scholes assumptions](https://www.columbia.edu/~mh2078/FoundationsFE/BlackScholes.pdf), separate from a forecast of TSLA returns.

```python
def payouts_for(bits):
    count = 2 ** bits
    shocks = norm.ppf((np.arange(count) + 0.5) / count)
    terminal = spot * np.exp(rate * years - width**2 / 2 + width * shocks)
    return np.clip(terminal - lower, 0, cap)

grid_prices = {}
for bits in (3, 4, 6):
    payouts = payouts_for(bits)
    price = float(discount * payouts.mean())
    grid_prices[bits] = price
    print(f"{len(payouts)} scenarios · USD {price:.5f} · miss {abs(price - analytic):.5f}")
```

Eight scenarios miss by about four cents. The 64-scenario average misses by about 0.0005. That is the **discretisation error** from representing whole ranges by individual prices. More measurements of the eight-scenario circuit leave its eight prices unchanged.

## Compile the flag circuit and count the work

Six scenario qubits give 64 labels. An H gate on each makes them equally likely. Add a seventh wire for the payout flag. As in Workshop 15, a payout of 3 lights the flag with probability 3 ÷ 5 = 60%. Choose a Y rotation that produces this probability.

[Qiskit’s UCRYGate](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.circuit.library.UCRYGate) applies one rotation per scenario label. Its wire list starts with the **target**, followed by the controls. Ask the compiler to translate this compact instruction into a fixed set of simpler gates. How much work hides behind one instruction when you double the grid?

```python
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import UCRYGate
from qiskit.quantum_info import Statevector

def build(bits):
    payouts = payouts_for(bits)
    angles = 2 * np.arcsin(np.sqrt(payouts / cap))
    qc = QuantumCircuit(bits + 1)
    qc.h(range(bits))
    qc.append(UCRYGate(angles.tolist()), [bits, *range(bits)])
    return transpile(qc, basis_gates=["rz", "sx", "x", "cx"],
                     optimization_level=1, seed_transpiler=24)

circuits = {bits: build(bits) for bits in (5, 6)}
for bits, qc in circuits.items():
    print(2 ** bits, "scenarios · depth", qc.depth(), "· CX", qc.count_ops().get("cx", 0))

compiled, grid_price = circuits[6], grid_prices[6]
flag = compiled.num_qubits - 1
p = float(Statevector.from_instruction(compiled).probabilities([flag])[1])
circuit_price = discount * cap * p
print(f"Ideal circuit {circuit_price:.8f} · direct average {grid_price:.8f}")
assert abs(circuit_price - grid_price) < 1e-9, "Inspect flag order and payout scaling."
```

**Depth** counts sequential layers. **CX** counts controlled flips. Both omit routing on a particular chip. We already calculated every payout to build the rotation list. The classical desk can average that same list directly.

## Repair a plausible but wrong measurement

A developer reads qubit 0. Roughly half the measurements are ones, which seems plausible. But qubit 0 identifies a scenario. Check two known inputs first. With every wire zero except the payout flag we should see only ones. With only the first scenario wire on we should see only zeros.

**Your turn.** Repair the measurement line using the incoming circuit’s width so it works for both a small test and the full job. Keep the destination at classical bit zero. Rerun the checks and the benchmark.

```python
from qiskit.primitives import StatevectorSampler

def sample_rate(circuit, shots, seed):
    measured = QuantumCircuit(circuit.num_qubits, 1)
    measured.compose(circuit, inplace=True)
    measured.measure(0, 0)  # Repair the payout measurement.
    job = StatevectorSampler(seed=seed).run([measured], shots=shots)
    return job.result()[0].data.c.get_counts().get("1", 0) / shots

def test_wires(size):
    lit = QuantumCircuit(size)
    lit.x(size - 1)
    dark = QuantumCircuit(size)
    dark.x(0)
    return sample_rate(lit, 32, 1) == 1 and sample_rate(dark, 32, 2) == 0

sampler_checked = all(test_wires(size) for size in (3, 7))
print("Wiring verified" if sampler_checked else "Find the last quantum wire. Indices start at zero.")
```

<details><summary>Why would a fixed wire number pass only one test?</summary>
<p>Use <code>measured.measure(circuit.num_qubits - 1, 0)</code>. Three wires end at index 2 and seven end at 6. The single classical output always uses index 0.</p>
</details>

## Would repeated runs meet the tolerance?

Test eight batches of 4,096 shots. Count misses against the continuous model. Then stress the detector independently. Suppose it reports one for 2% of true zeros while all true ones survive. The extra fraction is 2% of the zeros. This is an illustrative bias calculation, separate from the ideal Qiskit samples.

```python
shots, tolerance = 4096, 0.02
samples = [discount * cap * sample_rate(compiled, shots, seed) for seed in range(24, 32)]
passes = sum(abs(value - analytic) <= tolerance for value in samples)
noisy = discount * cap * (p + 0.02 * (1 - p))
print("Quoted USD", [round(x, 4) for x in samples])
print("Within tolerance", passes, "of", len(samples), "· wiring verified", sampler_checked)
print(f"Expected quote with detector bias USD {noisy:.4f}")
```

<details><summary>A noisy quote lands inside the market. Has the model improved?</summary>
<p>The detector pushes the expected result to about USD 2.175. This happens to move a low model price into the displayed range. The detector makes the numerical estimate worse. Compare each stage with its own reference before celebrating a market match.</p>
</details>

## Pitch the decision to the CTO

Show the market band, analytic price, direct average, compiled gate counts and repeated samples in that order. Start with the business claim. At what step does the evidence stop supporting it?

| Claim | Evidence to put on screen |
|---|---|
| The model reproduces the market | The model falls below the displayed two-leg range. |
| The circuit encodes the payout correctly | The ideal flag price matches the direct 64-scenario average. |
| The sampled quote is reliable | Report every batch after repairing the wire, including misses. |
| The quantum job is faster | We ran a local simulator. The classical formula already prices this spread directly. |

```python
metrics = dict(analytic_usd=round(analytic, 6), grid_usd=round(grid_price, 6),
               circuit_usd=round(circuit_price, 6), quote_low_usd=round(quote_low, 2),
               quote_high_usd=round(quote_high, 2), inside_market=inside_market,
               compiled_cx=compiled.count_ops().get("cx", 0), depth=compiled.depth(),
               sampler_checked=sampler_checked, passes=passes, batches=len(samples),
               shots_per_batch=shots, noisy_usd=round(noisy, 6))
```

**Decision note.** In three sentences, state what works, where the claim fails and what could change your recommendation. A credible next test would compare a harder contract against the best available classical method at equal error, including preparation, compilation, queueing, execution and verification.

<details><summary>Compare your pitch with one the CTO could challenge</summary>
<p>“I would decline a hardware pilot for this spread. The ideal circuit matches our direct average, but we had already calculated every payout and the underlying model missed the market by over three cents. Reopen the proposal if the team can encode a harder payoff without precomputing every outcome and beat our existing service at the same tolerance.”</p>
</details>

**Move on when** both wire checks pass and you can explain why matching the direct average proves neither market accuracy nor a speed advantage.

**Mental model.** Each comparison isolates a different error. Hold the contract and model fixed while changing the computation, then judge the complete service against the desk’s actual alternative.
