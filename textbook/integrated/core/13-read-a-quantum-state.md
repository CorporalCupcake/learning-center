# What can a supplier’s quantum measurements actually prove?

A supplier wants to schedule payments on a quantum processor. Their first demonstration offers a chart with half the answers labelled morning and half noon. They claim it proves their circuit has prepared exactly the state their search needs. Before discussing a contract, design a test that a faulty preparation could fail.

## Read a state and predict the counts

A **qubit** is a system with two chosen readout outcomes, here 0 for morning and 1 for noon. A simulator describes a pure state by two numbers called **amplitudes**, in that order. Their squared magnitudes are probabilities and must add to one. For example, amplitudes 0.6 and 0.8 give probabilities 36% and 64%. One measurement returns a single bit. You cannot inspect the amplitudes of an unknown qubit like a Python list.

An amplitude can point in a direction called its **phase**. Think of an arrow on a plane. A minus sign turns the arrow halfway around without changing its length. Python’s `1j` represents a quarter turn from the positive real axis. **Relative phase** describes the turn between the two arrows. Two preparations can have identical lengths but different relative phases.

Predict how many ones to expect from 100 fresh preparations of each state. Each preparation followed by a measurement is called a shot.

```python
from math import isclose, sqrt
from random import Random

def chance_one(state):
    assert len(state) == 2
    assert isclose(sum(abs(a)**2 for a in state), 1)
    return abs(state[1])**2

s = 1 / sqrt(2)
states = {
    "aligned": (s, s),
    "opposite": (s, -s),
    "quarter": (s, 1j * s),
}
for name, state in states.items():
    print(name, "expected ones", round(100 * chance_one(state)))
```

All three predict 50 ones on average. A classical coin could also produce that histogram. Repeating the same measurement more often makes the estimate more precise while leaving the three preparations indistinguishable.

## Turn a phase into a measurable difference

A **gate** changes a state before readout. The Hadamard gate mixes the two incoming amplitudes. Its first output is their sum divided by the square root of two. Its second is their difference divided by the same number. Contributions pointing together reinforce, and opposing ones cancel. This is **interference**.

For the aligned preparation, the first output is twice 0.707 divided by 1.414, close to one. The second vanishes. Reverse the sign of the second input and the outputs trade places. Predict the quarter-turn result. Apply the gate to fresh copies, since reading the bit first would destroy the relative phase needed for this test.

```python
def mix(state):
    a, b = state
    return ((a + b) * s, (a - b) * s)

for name, state in states.items():
    print(name, "after mixing", round(chance_one(mix(state)), 3))

assert isclose(chance_one(mix(states["opposite"])), 1)
assert isclose(chance_one(mix(states["quarter"])), 0.5)
```

A quarter turn in either direction gives the same result here. These two tests cannot identify every state. To distinguish the two directions, rotate the second amplitude by a known quarter turn before mixing. One preparation will become aligned and the other opposite.

## Separate shot variation from a persistent error

Model a detector that independently flips a measured bit 8% of the time. An ideal probability of one becomes 92%. With a fair input the two directions of error balance exactly in expectation. Even this faulty detector passes the supplier’s original test.

The code simulates ideal measurement followed by the detector. The seed lets another engineer reproduce the draw. The **standard error** below measures the typical fluctuation of a sample proportion across independent repeats under the assumed model.

```python
def sample(state, shots, flip, seed):
    rng = Random(seed)
    p = chance_one(state)
    ones = 0
    for _ in range(shots):
        ideal = rng.random() < p
        reported = ideal != (rng.random() < flip)
        ones += int(reported)
    expected = p * (1 - flip) + (1 - p) * flip
    se = sqrt(expected * (1 - expected) / shots)
    return ones, expected, se

for shots in (100, 10_000):
    for index, (name, state) in enumerate(states.items()):
        ones, expected, se = sample(mix(state), shots, 0.08, 13 + index)
        print(name, shots, f"observed {ones/shots:.2%}",
              f"model {expected:.2%}", f"standard error {se:.2%}")
```

Multiplying the shot count by 100 divides the standard error by ten. It leaves the detector bias in place. In a real investigation the preparation or gate might also be faulty. Use known zero and one inputs to check the detector before attributing the discrepancy.

## Identify a hidden preparation

A second supplier sends 502 ones from 1,000 direct shots and 907 ones from 1,000 mixed shots. Assume the same detector model and restrict the possibilities to the three named preparations. Choose the closest predicted mixed proportion. Replace `None` with your choice and rerun the cell. Then change the mixed count to 490 and explain the limits of your answer.

```python
mixed_ones = 907
my_choice = None

def predicted_rate(state):
    return 0.08 + 0.84 * chance_one(mix(state))

nearest = min(states, key=lambda k: abs(predicted_rate(states[k]) - mixed_ones / 1000))
if my_choice is not None:
    assert my_choice == nearest, "Compare the mixed count with each noisy prediction."
    print("Closest among the three candidates")
metrics = dict(direct_ones=502, mixed_ones=mixed_ones, nearest_preparation=nearest,
               predicted_mixed_rate=round(predicted_rate(states[nearest]), 3))
```

<details><summary>Check the decision</summary>
<p>At 907 the opposite preparation wins. Its prediction is 920 ones with a typical fluctuation of about 8.6 counts. At 490 the quarter turn is closest. A random mixture of aligned and opposite preparations in equal proportions also predicts 500. The conclusion depends on the candidates allowed.</p>
</details>

**Move on when** you can propose a measurement that separates two identical direct histograms and explain why more shots cannot repair a biased detector. Defer full state reconstruction.

**Decision note** Would you accept the original demonstration? Specify the control, the comparison you expect and one uncertainty that remains.
