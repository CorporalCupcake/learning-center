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

A **gate** changes a state before readout. The Hadamard gate, written `H`, mixes the two incoming amplitudes. Its first output is their sum divided by the square root of two. Its second is their difference divided by the same number. Contributions pointing together reinforce, and opposing ones cancel. This is **interference**.

For the aligned preparation, the first output is twice 0.707 divided by 1.414, close to one. The second vanishes. Reverse the sign of the second input and the outputs trade places. Predict the quarter-turn result. Apply the gate to fresh copies, since reading the bit first would destroy the relative phase needed for this test.

```python
def H(state):
    a, b = state
    return ((a + b) * s, (a - b) * s)

for name, state in states.items():
    print(name, "after mixing", round(chance_one(H(state)), 3))

assert isclose(chance_one(H(states["opposite"])), 1)
assert isclose(chance_one(H(states["quarter"])), 0.5)
```

## Catch a gate that passes the wrong test

The supplier says its **X** gate switches morning to noon and vice versa. Starting from morning, every test returns noon. Could the supplier have used **Y** instead? These three operations are called the **Pauli gates**.

| Gate | Effect on the amplitudes `(a, b)` | What to remember |
|---|---|---|
| X | `(b, a)` | Exchange the two slots. |
| Y | `(-1j * b, 1j * a)` | Exchange the slots and change their relative phase. |
| Z | `(a, -b)` | Reverse the sign of the noon amplitude. Direct counts stay the same. |

Read a circuit from left to right. In `[H, X, H]` the first H prepares the aligned state, X exchanges its equal amplitudes, and the last H sends everything back to morning. Predict the result if the middle gate is Y.

```python
def X(state):
    a, b = state
    return b, a

def Y(state):
    a, b = state
    return -1j * b, 1j * a

def Z(state):
    a, b = state
    return a, -b

def circuit(state, gates):
    for gate in gates:
        state = gate(state)
    return state

morning = (1, 0)
print("Gate   Noon directly   Noon with H on both sides")
for gate in (X, Y, Z):
    direct = chance_one(circuit(morning, [gate]))
    probe = chance_one(circuit(morning, [H, gate, H]))
    print(f"{gate.__name__}      {direct:>8.0%}             {probe:>8.0%}")
```

Both X and Y pass the direct test. Between two H gates, Y makes the two amplitudes point in opposite directions. The final H then gives noon every time. That second test catches the substitution.

## Build a phase test with rotation gates

A rotation lets you choose how far to turn around the X, Y or Z axis. We use degrees, so a quarter turn is 90°. A 180° turn has the same measurement effects as its corresponding Pauli gate on this single qubit.

| Gate | Try it in the simulator | What to look for |
|---|---|---|
| Rx | `rotation(X, 90)` | Starting from morning, the slots split evenly and the noon amplitude carries a negative quarter turn. |
| Ry | `rotation(Y, 90)` | The same split, with aligned amplitudes. Change the angle to tune the noon probability. |
| Rz | `rotation(Z, 90)` | Adds a quarter turn to the relative phase. Direct probabilities stay the same. |

The simulator below does the arithmetic. Try 90° and 180°. Look at what a final H reveals about the two equal splits.

```python
from math import cos, radians, sin

def rotation(axis, degrees):
    angle = radians(degrees) / 2
    def turn(state):
        return tuple(cos(angle) * a - 1j * sin(angle) * b
                     for a, b in zip(state, axis(state)))
    return turn

degrees = 90
for axis in (X, Y, Z):
    output = circuit(morning, [rotation(axis, degrees)])
    name = "R" + axis.__name__.lower()
    print(name, f"noon {chance_one(output):.0%}, after H {chance_one(H(output)):.0%}")
```

**Your turn.** The supplier may have reversed a quarter turn. The two possible states differ only in the sign of the imaginary amplitude. H alone gives 50% noon for both. Edit `test_gates` to put one rotation before H so one preparation always gives morning and the other always gives noon.

```python
test_gates = [H]
preparations = [states["quarter"], (s, -1j * s)]
rates = [chance_one(circuit(q, test_gates)) for q in preparations]
print("Noon for +90° and −90°", [f"{p:.0%}" for p in rates])
separated = isclose(abs(rates[0] - rates[1]), 1)
print("The test separates them." if separated else "Try changing the relative phase before H.")
```

<details><summary>Check your circuit</summary>
<p>Try <code>[rotation(Z, -90), H]</code>. The first gate removes a quarter turn from both preparations. The positive turn becomes aligned and the negative turn becomes opposite. H now gives 0% and 100% noon. Reversing the angle reverses the answers.</p>
</details>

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
        ones, expected, se = sample(H(state), shots, 0.08, 13 + index)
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
    return 0.08 + 0.84 * chance_one(H(state))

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

**Move on when** you can build a short circuit that distinguishes preparations with identical direct counts and explain why more shots cannot repair a biased detector. You can leave the rotation formula inside the simulator.

**Decision note** Would you accept the original demonstration? Specify the control, the comparison you expect and one uncertainty that remains.
