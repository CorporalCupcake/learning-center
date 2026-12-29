# What can a supplier’s quantum measurements actually prove?

A supplier runs a device 100 times. The display says **morning** 50 times and **noon** 50 times. The supplier says this proves the device is ready for the scheduling algorithm.

Imagine I made that chart by tossing a coin. Would the chart look any different? Your job is to ask for a second experiment that could expose the difference. Nothing in this lab sends a payment.

## What is actually inside the box?

Imagine two energy levels of an atom. We can prepare the lower level, apply a carefully timed pulse and ask the detector which level it finds. Call the lower result `0` and the upper result `1`. The bank chose to translate 0 into morning and 1 into noon. We could swap those labels in software without touching the atom.

<pre>Prepare the atom  →  Apply a pulse  →  Read the detector  →  Decode the bit
physical system      physical change    one result, e.g. 1    noon</pre>

The controllable two-level quantum system is our **qubit**. The **state** is how quantum theory describes its preparation well enough to predict the statistics of any allowed measurement. A **gate** describes a controlled transformation of the state. A **measurement** gives a result and generally changes the state. A sequence of gates and measurements is a **circuit**. In this notebook Python calculates what an ideal circuit predicts.

## Why are there two numbers if I only get one answer?

Start with a preparation that always gives morning on this detector. Write it as `(1, 0)`. A preparation that always gives noon is `(0, 1)`. Keep that order throughout. The pair describes the state **before** reading the detector. A single readout still gives just one bit.

Now try `(0.6, 0.8)`. For each entry take its length and multiply that length by itself. Morning has chance 0.6 × 0.6 = 0.36. Noon has chance 0.8 × 0.8 = 0.64. They add to 1 because these are all the possible results. In 100 fresh runs expect about 64 noons. One run could give either answer.

Each entry is an **amplitude**. The rule that converts lengths to probabilities by squaring them is the **Born rule**. It is a physical prediction rule of quantum theory. The entries can also carry a direction, which we will need in a moment.

| If you see | Read it as | What it tells you |
|---|---|---|
| `(a, b)` | morning amplitude, then noon amplitude | A description of one ideal pure state in our chosen readout basis |
| `abs(b)` | length of the noon amplitude | 0.8 for both 0.8 and −0.8 |
| `abs(b)**2` | square that length | Probability of getting 1 when measured here |

A **basis** specifies which alternatives the detector distinguishes. You may see these two basis states written `|0⟩` and `|1⟩`, read “ket zero” and “ket one”. Writing `a|0⟩ + b|1⟩` puts the same pair of amplitudes next to their labels. When both contribute, the pure state is a **superposition** in this basis. A pure state is the kind we can describe by one such pair. A random mixture of different preparations may require a richer description.

**Predict first.** For equal chances, would `(0.5, 0.5)` be a valid pair? The squares would add to 0.25 + 0.25 = 0.50. We need each square to be 0.50, so each length must be the square root of 0.50, about 0.7071. We call that length `s`. Equivalently `s = 1 / sqrt(2)` and `s × s = 0.5`.

```python
from math import isclose, sqrt
from random import Random

def chance_one(state):
    assert len(state) == 2
    assert isclose(sum(abs(a)**2 for a in state), 1), "Square the lengths. Do they sum to one?"
    return abs(state[1])**2

s = 1 / sqrt(2)
for state in [(1, 0), (0, 1), (0.6, 0.8), (s, s), (s, -s)]:
    print(tuple(round(x, 3) for x in state), f"noon {chance_one(state):.0%}")
```

## How can a minus sign matter if it disappears when squared?

Draw each amplitude as an arrow. Its length determines the direct counts. Its direction is called **phase**. Compare the arrows within each row. The turn from the first arrow to the second is the **relative phase**.

| Preparation | Morning arrow | Noon arrow | Direct noon chance |
|---|---|---|---|
| Aligned | → | → | 50% |
| Opposite | → | ← | 50% |
| Quarter turn | → | ↑ | 50% |

These arrows live in our calculation. They are not the directions an atom travels. The left arrow represents `−s`. The upward arrow represents `1j * s`. Python writes the imaginary unit as `1j`. Multiplying an amplitude by it turns its arrow a quarter turn anticlockwise. Two such turns give a minus sign. Turning **both** arrows by the same angle changes no measurement prediction for this isolated state. That shared turn is called a **global phase**. Only the difference in direction can matter here.

## Turn an invisible difference into a visible one

Ask the supplier to run a pulse with this effect. The morning output combines the incoming arrows by **adding** them. The noon output combines them by **subtracting** the second from the first. Divide both results by the square root of two.

Try the aligned pair by hand. Each contribution to a given output has length `s × s = 0.5`. Follow the two routes into each detector result and add their signed contributions **before** squaring.

<pre>Aligned input        contribution to 0     contribution to 1
├─ first entry  +s         +0.5                  +0.5
└─ second entry +s         +0.5                  −0.5
   combine                  1                     0
   square the length       100%                   0%</pre>

Reverse only the second input arrow. Its two contributions both change sign. Morning becomes 0.5 − 0.5 = 0. Noon becomes 0.5 + 0.5 = 1. The two preparations that looked identical now give opposite results.

This reinforcement and cancellation is **interference**. The particular operation is the **Hadamard gate**, usually called H. The tree above tracks contributions to one calculation. Measuring which route was taken in the middle would change the experiment.

<details><summary>Why divide by the square root of two?</summary>
<p>Apply the unscaled sum and difference to (1, 0). You would get (1, 1), whose squared lengths add to 2. Dividing each output by √2 halves each square. For any input the cross terms in the squared sum and squared difference cancel, leaving twice the original total before scaling. After H the probabilities of all possible results must still sum to one.</p>
</details>

```python
def H(state):
    a, b = state
    return ((a + b) * s, (a - b) * s)

states = {"aligned": (s, s), "opposite": (s, -s), "quarter": (s, 1j * s)}
for name, state in states.items():
    print(name, f"direct {chance_one(state):.0%}, after H {chance_one(H(state)):.0%}")

assert isclose(chance_one(H(states["opposite"])), 1)
assert isclose(chance_one(H(states["quarter"])), 0.5)
```

For the quarter turn the noon arrow has a horizontal component of 0.5 and a vertical component of −0.5. Its squared length is 0.25 + 0.25 = 0.50 by the right-triangle rule. Nothing cancelled completely.

**Try measuring halfway through.** Start in morning. One H produces `(s, s)`. A second H returns to morning with certainty. What if a detector reads the bit between the two pulses? Each possible reading leaves a definite basis state. H gives a 50% noon chance from either one. Averaging over those readings leaves 50%.

```python
first = H((1, 0))
uninterrupted = chance_one(H(first))
# Average over the two equally likely results of an intervening measurement.
interrupted = 0.5 * chance_one(H((1, 0))) + 0.5 * chance_one(H((0, 1)))
print(f"Two pulses {uninterrupted:.0%} noon, with a readout between them {interrupted:.0%} noon")
```

If you expected two coin tosses, you correctly predicted the first readout. The extra assumption was that a definite but hidden choice already existed after the first pulse. A 50/50 mixture of definite basis states gives 50% after H. The aligned preparation instead gives 0%. That is why the supplier’s chart alone cannot settle the question.

## Catch a gate that passes the wrong test

Suppose the supplier must exchange the slots. From `(0.6, 0.8)` we want `(0.8, 0.6)`, so the noon probability falls from 64% to 36%. That exchange is **X**, also called a bit flip. Applying it twice restores the original pair.

Suppose instead we want to turn the aligned arrows into opposite arrows without changing their lengths. Reverse only the second arrow. That operation is **Z**, a phase flip. In the sequence `[H, Z, H]` the first H makes the equal split, Z reverses one sign and the last H sends everything to noon.

Now combine those effects. Z followed by X gives `(−b, a)`. Turn both arrows by a common quarter turn and you get `(−1j * b, 1j * a)`. This is the conventional **Y** gate. The common turn has no observable effect here. X, Y and Z together are the **Pauli gates**.

| Input | X exchanges | Z changes a sign | Y exchanges and turns |
|---|---|---|---|
| Morning `(1, 0)` | `(0, 1)` | `(1, 0)` | `(0, 1j)` |
| Aligned `(s, s)` | `(s, s)` | `(s, −s)` | `(−1j * s, 1j * s)` |

Read each gate list in time order, left to right. Starting from morning, X and Y both give noon. **Predict** which one still gives noon when we put an H on each side. Trace the second row before running the test.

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

So far the exchange was all or nothing. Suppose you want a 25% chance of noon. You need a noon amplitude of length 0.5 because 0.5 × 0.5 = 0.25. The morning length must be the square root of 0.75, about 0.866. You can reach both lengths by adjusting one pulse.

A rotation lets you choose how far to turn around the X, Y or Z axis. We use degrees, so a quarter turn is 90°. A 180° turn has the same measurement effects as its corresponding Pauli gate on this single qubit.

| Gate | Try it in the simulator | What to look for |
|---|---|---|
| Rx | `rotation(X, 90)` | Starting from morning, the slots split evenly and the noon amplitude carries a negative quarter turn. |
| Ry | `rotation(Y, 90)` | The same split, with aligned amplitudes. Change the angle to tune the noon probability. |
| Rz | `rotation(Z, 90)` | Adds a quarter turn to the relative phase. Direct probabilities stay the same. |

For a turn about Y starting from morning, the two amplitudes are the cosine and sine of **half** the requested angle. Picture the horizontal and vertical sides of a right triangle with a longest side of one. A 60° gate uses a 30° triangle. Its sides are 0.866 and 0.5, exactly the combination we wanted. A 90° gate uses 45°, producing equal lengths. At 180° the noon amplitude reaches one.

<details><summary>Why does the simulator use half the angle and a complex number?</summary>
<p>The rotation angle describes the direction of the qubit on a sphere where morning and noon are opposite poles. Their amplitude pairs (1, 0) and (0, 1) are a quarter circle apart in the real two-coordinate picture. That is how a 180° physical-state rotation here corresponds to 90° in those coordinates.</p>
<p>In the code, <code>radians</code> changes the angle unit for Python. For each entry, <code>a</code> is the input and <code>b</code> is the corresponding entry after applying the chosen Pauli gate. The simulator combines the original contribution weighted by cosine and the transformed contribution weighted by sine and turned clockwise a quarter turn by <code>-1j</code>. For Y on morning, the transformed noon entry is <code>1j</code>. Multiplying by <code>-1j</code> gives 1, leaving the sine as the noon amplitude.</p>
</details>

Try `degrees = 60`, then 90 and 180. Watch how a final H separates the equal splits from Rx and Ry.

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

<details><summary>What do S and T mean on a circuit diagram?</summary>
<p>Start with the aligned pair. S leaves the first amplitude alone and turns the second through 90°, giving the quarter-turn state. T turns the second through 45°. Two T gates give S, and two S gates give Z. Try the same relative turns with <code>rotation(Z, 45)</code> and <code>rotation(Z, 90)</code>. The rotations differ from T and S by an overall phase, invisible in these single-qubit tests.</p>
<p>Every ideal gate here preserves the total squared length of the state and can be undone. The mathematical name for this property is unitarity. Undo a rotation by negating its angle. The readout between the two H gates lost the original relation between amplitudes. Reversing the pulses alone cannot recover it.</p>
</details>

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

<details><summary>How does this relate to the sphere in a quantum computing demo?</summary>
<p>Give a morning outcome +1 and a noon outcome −1. For 75 mornings and 25 noons the average is (75 − 25) ÷ 100 = 0.5. Record three such averages from fresh preparations. Measure directly for Z, after H for X, and after a −90° Z rotation followed by H for Y. These are the coordinates of the state on or inside the <b>Bloch sphere</b>. Here X, Y and Z label measurement directions. Earlier we used those names for gates.</p>
<p>The aligned state has coordinates (1, 0, 0). An even mixture of definite morning and noon gives (0, 0, 0). Both have zero Z average. These coordinates summarise separate tests on identically prepared qubits. One shot never hands you all three.</p>
</details>

## Diagnose quantum noise with three tests

Start in morning. Apply H, wait, then apply H again. With ideal gates and nothing disturbing the qubit, you always get morning. Now the supplier reports noon about ten times in a hundred. Would you replace the detector, shorten the wait or adjust a gate?

<pre>Prepare 0 → H → wait → H → read     Can the two paths still cancel?
Prepare 1     → wait     → read     Does the upper level survive?
Prepare 0     → wait     → read     Does a known zero ever appear as one?</pre>

Run each line on a fresh preparation. Here are three possible explanations for the first result. We deliberately choose numbers that make the explanations hard to tell apart.

- **Readout error.** The qubit returns to morning, but the detector flips the recorded bit 10% of the time. Even with no wait it misreports some known zeros and ones.
- **Dephasing.** In 10% of runs a disturbance during the wait acts like Z. It changes the aligned pair into the opposite pair. The last H sends exactly those runs to noon. A sign flip leaves a definite morning or noon reading unchanged.
- **Relaxation.** The upper level can lose energy to its surroundings. Imagine only 64 of 100 prepared noons survive one wait. In this simple model the remaining interference shrinks by the square root of 0.64, or 0.8. That also produces 10% noon after the two H gates.

<details><summary>How does 64% survival turn into 10% noon?</summary>
<p>Compare the two output shares by subtracting noon from morning. With perfect cancellation the difference is 100% − 0% = 100%. We call the difference the interference contrast in this test. In a model with only energy loss into a cold environment, the part of the excited amplitude that can still interfere is multiplied by √0.64 = 0.8. The contrast falls to 80%.</p>
<p>Morning plus noon is 100%. Morning minus noon is 80%. Subtract the second statement from the first. Twice the noon share is 20%, so noon is 10%. This is why the code divides the missing contrast by two.</p>
</details>

**Predict before running.** Which fault could leave both direct tests perfect? The code prints expected noon rates for three simplified models, each with one fault. For two equal waiting intervals, multiply the survival or contrast factor by itself. For zero intervals the factor is one. Readout happens once at the end.

```python
def noise_tests(waits):
    survival = 0.64 ** waits
    # A 10% random Z leaves 90% aligned minus 10% opposite per interval.
    phase_contrast = (0.90 - 0.10) ** waits
    return {  # H then H, direct from 1, direct from 0
        "Readout":    (0.10, 0.90, 0.10),
        "Dephasing":  ((1 - phase_contrast) / 2, 1.0, 0.0),
        "Relaxation": ((1 - sqrt(survival)) / 2, survival, 0.0),
    }

waits = 1  # Try 0, then 2.
print("Expected noon rates     H → H     From 1     From 0")
for fault, (pulse_pair, one, zero) in noise_tests(waits).items():
    print(f"{fault:<21}{pulse_pair:>8.1%}{one:>11.1%}{zero:>11.1%}")
```

<details><summary>After two waits the first test gives 18% noon. Is that enough to identify the fault?</summary>
<p>Both dephasing and relaxation predict 18%. Prepare noon directly. Pure dephasing leaves all noons in place. With relaxation, 64% × 64% ≈ 41% survive. If a known zero already produces errors with no wait, check preparation and readout first. Real devices can combine faults. A miscalibrated pulse can also spoil cancellation, so compare a zero-wait gate sequence with direct readout.</p>
</details>

If a hardware report gives **T1** and **T2**, ask which of these tests it ran. In a simple exponential decay model, T1 is the time for excess excitation to fall to about 37% of its initial value. T2 is the time for coherence, the ability to maintain a phase relationship, to fall to about 37% after accounting for predictable rotation. Energy loss also reduces coherence. A longer T1 alone cannot rule out phase noise.

## Separate shot variation from a persistent error

One fresh preparation followed by a measurement is a **shot**. Even a perfectly stable device can give varying counts across small batches. This sampling variation is called **shot noise**. Switch to a detector with an 8% error rate for the rest of the workshop. Suppose the circuit sends every shot to noon. You expect 92 reports of noon. If the input really is half noon, about 46 of the 50 noon results survive and about 4 of the 50 morning results flip. The detector still reports 50 noons on average.

Assume the detector flips bits independently in either direction. Even this faulty detector passes the supplier’s original 50/50 test in expectation.

The code simulates ideal measurement followed by the detector. The seed lets another engineer reproduce the draw. The **standard error** below measures the typical fluctuation of a sample proportion across independent repeats under the assumed model.

Let `p` be the true noon probability. Keep 92% of the true noons, then add 8% of the mornings. That gives `0.92 × p + 0.08 × (1 − p)`. Collect the two terms containing `p` to get `0.08 + 0.84 × p`. The code uses `flip` for the error rate and `expected` for the resulting reported noon probability.

At 1,000 shots and a reported probability of 0.92, multiply 0.92 by the remaining 0.08, divide by 1,000 and take the square root. That gives about 0.0086, or 0.86 percentage points of typical variation. Independence between shots is what lets the variance of the average shrink with the shot count.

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

<details><summary>Would more qubits fix these errors?</summary>
<p>Extra physical qubits can be used to encode one protected <b>logical qubit</b>. For a toy example, if three bits should agree, 010 suggests the middle one flipped. The same pattern could also result from both outside bits flipping. The first diagnosis relies on an assumption about which errors are likelier.</p>
<p>Quantum error correction measures checks such as agreement between neighbours while protecting the encoded information. The three-bit illustration handles a particular flip error only. Phase errors require other checks. Ask a supplier how many logical qubits are available, for how many operations and at what measured error rate.</p>
</details>

## Identify a hidden preparation

A second supplier sends 502 ones from 1,000 direct shots and 907 ones from 1,000 shots measured after H. We call the latter “mixed” because H mixes the two amplitudes before the readout. Assume the same detector model and restrict the possibilities to the three named preparations. Choose the closest predicted mixed proportion. Replace `None` with your choice and rerun the cell. Then change the mixed count to 490 and explain the limits of your answer.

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

<details><summary>Does a 50/50 result prove the qubit was in an equal superposition?</summary>
<p>It establishes the observed split in this basis. A random mixture of definite morning and noon states can match the split. Prepare fresh copies and apply H before reading them. The aligned state gives all morning in the ideal test, while the mixture stays evenly split. This one comparison still cannot identify every possible state.</p>
</details>

**Move on when** you can separate preparations with identical counts, pick a control that distinguishes phase noise from energy loss and explain why more shots cannot repair a biased detector. You can leave the rotation formula inside the simulator.

**Decision note.** Would you accept the original demonstration? Specify the control, the comparison you expect and one uncertainty that remains.

**Mental model.** Gates change how amplitudes combine, and the squared lengths predict measurement probabilities. When the counts look wrong, change the preparation or the wait to tell which part of the experiment could be responsible.
