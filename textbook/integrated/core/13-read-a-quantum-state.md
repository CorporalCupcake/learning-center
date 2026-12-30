# What can a supplier’s quantum measurements actually prove?

A supplier runs a device 100 times. The display says **morning** 50 times and **noon** 50 times. The supplier says this proves the device is ready for the scheduling algorithm.

Imagine I made that chart by tossing a coin. Would the chart look any different? Your job is to ask for a second experiment that could expose the difference. Nothing in this lab sends a payment.

## What is actually inside the box?

Imagine two energy levels of an atom. We can prepare the lower level, apply a carefully timed pulse and ask the detector which level it finds. Call the lower result `0` and the upper result `1`. The bank chose to translate 0 into morning and 1 into noon. We could swap those labels in software without touching the atom.

<pre>Prepare the atom  →  Apply a pulse  →  Read the detector  →  Decode the bit
physical system      physical change    one result, e.g. 1    noon</pre>

The controllable two-level quantum system is our **qubit**. The **state** is how quantum theory describes its preparation well enough to predict the statistics of any allowed measurement. A **gate** describes a controlled transformation of the state. A **measurement** gives a result and generally changes the state. A sequence of gates and measurements is a **circuit**. You’ll use **Qiskit**, a Python toolkit for building and running circuits, to write an acceptance test for a supplier. Keep the diagram, the counts and a failed control for your technical review. A laptop can test the design. Evidence about a physical device requires running on that device.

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

Hold on to that distinction. A vendor can give you the counts. You have to design the experiment that reveals what produced them.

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

## Audit two implementations that passed the same demo

Engineering has sent two proposed preparations. Both start at 0. Version A applies H. Version B applies H and then reverses the sign of the second amplitude. That sign change is a **Z gate**. Imagine shipping a new version that quietly adds Z. Can the supplier’s count test catch the change?

Start with a circuit containing one wire. `QuantumCircuit(1)` is an empty set of instructions for one qubit. Python counts from zero, so `.h(0)` appends H to that wire. Each call changes the circuit in place. Copy the original before editing it or you’ll quietly change both sides of the comparison.

```python
import qiskit
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qiskit.primitives import StatevectorSampler

print("Qiskit", qiskit.__version__)
version_a = QuantumCircuit(1)
version_a.h(0)
version_b = version_a.copy()
version_b.z(0)
print(version_b.draw("text"))
```

**First reproduce the supplier’s test.** A **shot** is one fresh preparation and readout. `measure_all()` appends instructions that store the results in ordinary bits in a register named `meas`. The local [StatevectorSampler](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.primitives.StatevectorSampler) simulates batches. The seed lets you reproduce a run while debugging. No account or device is needed.

```python
a = version_a.copy()
b = version_b.copy()
a.measure_all()
b.measure_all()
sampler = StatevectorSampler(seed=13)
job = sampler.run([a, b], shots=256)
results = job.result()
print("A", results[0].data.meas.get_counts())
print("B", results[1].data.meas.get_counts())
```

The list order decides which result belongs to which circuit. `get_counts()` returns a dictionary such as `{"0": 130, "1": 126}`. Each key is a recorded outcome and each value is its frequency. A fixed seed can produce identical sample counts for identical distributions. Small differences across independent runs can be sampling variation.

**Your first repair.** Change only the test, keeping both preparations untouched. You can apply X to exchange 0 and 1, Z to change a sign, or H to combine amplitudes. Pick a gate that makes A and B reliably distinguishable. The starter measures directly. Add one gate at the comment, predict which version will return 1, and rerun this cell.

```python
def read_version(preparation):
    test = preparation.copy()
    # Add one gate to test here, before measurement.
    test.measure_all()
    return test

checks = [read_version(version_a), read_version(version_b)]
results = sampler.run(checks, shots=256).result()
counts = [item.data.meas.get_counts() for item in results]
print(checks[1].draw("text"))
print("A and B", counts)
probe_ok = counts == [{"0": 256}, {"1": 256}]
if counts == [{"1": 256}, {"0": 256}]:
    print("The versions separate, but their labels are reversed. Trace the last gate.")
elif not probe_ok:
    print("Look at the two histograms. Did you combine the incoming arrows before measurement?")
```

<details><summary>Debug a result that still looks 50/50</summary>
<p>Insert <code>test.h(0)</code> before <code>test.measure_all()</code>. Version A now has two H gates and returns 0. Version B has H, Z, H and returns 1. A final X exchanges two equally likely outcomes. Another Z changes the phase while leaving the detector probabilities equal. Check the drawing for a measurement placed too early.</p>
<p>If the result is empty for one key, that outcome was never observed. <code>counts[0].get("1", 0)</code> safely counts ones even when none appear. Avoid indexing a missing key.</p>
</details>

### What can the simulator see that the device cannot report?

A colleague suggests sending raw amplitudes to a production dashboard. Check what the two versions look like **before** measurement. `Statevector.from_instruction` evolves the all-zero input through an unmeasured circuit. `.data` exposes the complex amplitudes in the simulator and `.probabilities()` gives the ideal distribution. Use these to locate the first disagreement when debugging. A physical shot only returns a measurement.

```python
for label, preparation in [("A", version_a), ("B", version_b)]:
    state = Statevector.from_instruction(preparation)
    print(label, state.data.round(3), "probabilities", state.probabilities().round(3))
```

### The diagnostic that breaks the algorithm

Someone adds logging between the H gates of version A. Would recording the intermediate bit be harmless even if the program discards it? Here we need a simulator that supports a measurement in the middle of the circuit. Use **Qiskit Aer**. `QuantumCircuit(1, 1)` allocates one qubit and one ordinary bit. `measure(0, 0)` writes qubit 0’s readout to bit 0. The last write replaces the intermediate result in the output.

```python
from qiskit_aer import AerSimulator

def instrumented(log_midway):
    qc = QuantumCircuit(1, 1)
    qc.h(0)
    if log_midway:
        qc.measure(0, 0)
    qc.h(0)
    qc.measure(0, 0)
    return qc

backend = AerSimulator()
for logging in (False, True):
    job = backend.run(instrumented(logging), shots=512, seed_simulator=13)
    print("Midway log", logging, job.result().get_counts())
```

Without logging the two H gates undo one another. With logging, the first measurement leaves a definite 0 or 1. The next H gives either input a 50% chance of noon. Debug with a separate run stopped at the point of interest. Keeping a probe in the live path can change the very answer you are checking.

**Pause here if you can explain the failure.** Draw the two H gates and show where adding a measurement changes a certain result into a 50/50 split. Keep that drawing beside you. The next task asks you to decide which tests would reveal a faulty gate even if it passes the obvious checks.

## Choose a test that catches a substituted gate

Suppose the supplier must exchange the slots. From `(0.6, 0.8)` we want `(0.8, 0.6)`, so the noon probability falls from 64% to 36%. That exchange is **X**, also called a bit flip. Applying it twice restores the original pair.

Suppose instead we want to turn the aligned arrows into opposite arrows without changing their lengths. Reverse only the second arrow. That operation is **Z**, a phase flip. In the sequence `[H, Z, H]` the first H makes the equal split, Z reverses one sign and the last H sends everything to noon.

Now combine those effects. Z followed by X gives `(−b, a)`. Turn both arrows by a common quarter turn and you get `(−1j * b, 1j * a)`. This is the conventional **Y** gate. The common turn has no observable effect here. X, Y and Z together are the **Pauli gates**.

| Input | X exchanges | Z changes a sign | Y exchanges and turns |
|---|---|---|---|
| Morning `(1, 0)` | `(0, 1)` | `(1, 0)` | `(0, 1j)` |
| Aligned `(s, s)` | `(s, s)` | `(s, −s)` | `(−1j * s, 1j * s)` |

A developer replaces X with Y. Both exchange morning and noon on definite inputs. Would a regression test starting from morning catch the change? Now put H on either side. Read the second row of the table. X leaves the aligned pair aligned, while Y makes the arrows point opposite ways. H exposes the difference. You can now explain why a test suite needs more than the two obvious inputs.

## Build a phase test with rotation gates

So far the exchange was all or nothing. Suppose you want a 25% chance of noon. You need a noon amplitude of length 0.5 because 0.5 × 0.5 = 0.25. The morning length must be the square root of 0.75, about 0.866. You can reach both lengths by adjusting one pulse.

The circuit’s **rotation gates** let you choose the turn. Qiskit takes angles in radians. Half a circle is π radians, so 90° is π ÷ 2. A Y rotation from 0 gives amplitudes equal to the cosine and sine of **half** the requested angle. For a 60° turn the noon amplitude is the sine of 30°, or 0.5. Squaring gives 25%. This half-angle rule is why a quarter-turn of the qubit gives equal probabilities.

| Goal | Qiskit on wire 0 | What can go wrong |
|---|---|---|
| Swap, or swap with a phase | `qc.x(0)` or `qc.y(0)` | Definite inputs hide the phase difference |
| Equal split | `qc.rx(pi / 2, 0)` or `qc.ry(pi / 2, 0)` | The first leaves a negative quarter turn on the second entry, the second gives aligned arrows |
| Shift the relative phase | `qc.rz(pi / 2, 0)` | Direct counts cannot reveal the change |
| Reverse a phase shift | `qc.rz(-pi / 2, 0)` | Gate order matters when combining with H |

A supplier supplies **degrees** for a risk input. The code below runs without an exception, but the pricing team’s 25% scenario comes out wrong. Fix the conversion once in the function. The other test uses a different angle to catch a hard-coded answer.

```python
from math import isclose, pi, radians

def encode_risk(degrees):
    qc = QuantumCircuit(1)
    qc.ry(degrees, 0)  # Repair the unit mismatch.
    return qc

def noon(qc):
    return float(Statevector.from_instruction(qc).probabilities()[1])

print("60°", noon(encode_risk(60)), "120°", noon(encode_risk(120)))
angle_ok = all(isclose(noon(encode_risk(d)), p, abs_tol=1e-10)
               for d, p in [(0, 0), (60, .25), (120, .75)])
print("Input contract passes", angle_ok)
```

<details><summary>Why is a valid circuit returning a bad number?</summary>
<p>Use <code>qc.ry(radians(degrees), 0)</code>. A bare 60 means 60 radians, several full turns. Testing only zero would have missed the bug because zero is the same in both units. Workshop 15 will convert money into a rotation.</p>
</details>

<details><summary>What do S and T mean on a circuit diagram?</summary>
<p>Start with the aligned pair. S leaves the first amplitude alone and turns the second through 90°, giving the quarter-turn state. T turns the second through 45°. Two T gates give S, and two S gates give Z. Try the same relative turns with <code>qc.rz(pi / 4, 0)</code> and <code>qc.rz(pi / 2, 0)</code>. The rotations differ from T and S by an overall phase, invisible in these single-qubit tests.</p>
<p>Every ideal gate here preserves the total squared length of the state and can be undone. The mathematical name for this property is unitarity. Undo a rotation by negating its angle. The readout between the two H gates lost the original relation between amplitudes. Reversing the pulses alone cannot recover it.</p>
</details>

## Write a release test without the worked circuit

Two software versions now use `.s(0)` and its inverse `.sdg(0)` after H. One turns the second arrow by +90°, the other by −90°. The earlier H probe gives 50% for either. Build a new test that maps +90° to 0 and −90° to 1. Return an unmeasured circuit so the same test can be inspected and sampled.

First sketch what turn would make the positive case aligned. Start from `preparation.copy()`, apply that turn and finish with the gate that compares signs. The two supplied inputs stand in for the supplier’s builds.

```python
positive = version_a.copy()
positive.s(0)
negative = version_a.copy()
negative.sdg(0)

def phase_test(preparation):
    return None  # Write your Qiskit circuit here.

def check_phase(build):
    originals = [positive, negative]
    inputs = [qc.copy() for qc in originals]
    probes = [build(qc) for qc in inputs]
    if inputs != originals:
        print("The test edited a supplier circuit. Start from preparation.copy() to keep it intact.")
        return False
    if not all(isinstance(qc, QuantumCircuit) for qc in probes):
        print("Return a circuit for both versions. Keep the readout separate.")
        return False
    if any(qc.num_clbits for qc in probes):
        print("Leave measurement to the test harness.")
        return False
    rates = [noon(qc) for qc in probes]
    print("Noon after your test", rates)
    if rates[0] > .99 and rates[1] < .01:
        print("You distinguished them but reversed the labels. Check the sign.")
    elif abs(rates[0] - rates[1]) < .01:
        print("The two branches still look identical. Which operation should come last?")
    return rates[0] < 1e-10 and rates[1] > 1 - 1e-10

phase_ok = check_phase(phase_test)
```

<details><summary>Compare your implementation after trying both inputs</summary>
<pre>def phase_test(preparation):
    qc = preparation.copy()
    qc.sdg(0)
    qc.h(0)
    return qc</pre>
<p>The inverse S removes one quarter turn. The positive case is aligned and the negative case has a half turn. A final H distinguishes them. A negative quarter-turn around Z works here too. Call your function twice on the same circuit. A result that changes on the second call suggests that you modified the original.</p>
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
<p>Morning plus noon is 100%. Morning minus noon is 80%. Subtract the second statement from the first. Twice the noon share is 20%, so noon is 10%. This is why we divide the missing contrast by two.</p>
</details>

You can distinguish the causes by requesting controls. These are expected noon shares after one wait under three separate assumptions.

| Fault | H, wait, H | Prepare 1, wait | Prepare 0, wait |
|---|---:|---:|---:|
| Detector flips 10% | 10% | 90% | 10% |
| Phase flip in 10% of runs | 10% | 100% | 0% |
| 64% of upper states survive | 10% | 64% | 0% |

If the supplier sends only the first column, all three explanations fit. With two equal waits survival becomes 0.64 × 0.64. Under independent sign flips the contrast for each wait is 0.90 − 0.10 = 0.80, so two waits also leave 0.80 × 0.80 of the original contrast.

<details><summary>After two waits the first test gives 18% noon. Is that enough to identify the fault?</summary>
<p>Both dephasing and relaxation predict 18%. Prepare noon directly. Pure dephasing leaves all noons in place. With relaxation, 64% × 64% ≈ 41% survive. If a known zero already produces errors with no wait, check preparation and readout first. Real devices can combine faults. A miscalibrated pulse can also spoil cancellation, so compare a zero-wait gate sequence with direct readout.</p>
</details>

If a hardware report gives **T1** and **T2**, ask which of these tests it ran. In a simple exponential decay model, T1 is the time for excess excitation to fall to about 37% of its initial value. T2 is the time for coherence, the ability to maintain a phase relationship, to fall to about 37% after accounting for predictable rotation. Energy loss also reduces coherence. A longer T1 alone cannot rule out phase noise.

## Separate shot variation from a persistent error

A replacement detector flips 8% of bits in either direction. For every 100 actual ones we expect 92 recorded ones. For 100 zeros we expect eight recorded ones. An even split would still look about right. Which test would you show a CTO who asks whether buying 100 times as many shots fixes the detector?

In [Aer’s readout model](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.noise.ReadoutError.html), each row gives the chances of reporting 0 and 1 for one true value. The first row describes a true 0. Add this fault to a simulated backend. Compare two known controls with the original demo. Keep the **same circuits** when you change the shot budget.

```python
from qiskit_aer.noise import NoiseModel, ReadoutError

noise = NoiseModel()
noise.add_all_qubit_readout_error(ReadoutError([[.92, .08], [.08, .92]]))
detector = AerSimulator(noise_model=noise)
zero = QuantumCircuit(1)
one = QuantumCircuit(1)
one.x(0)

def observed_noon(preparation, shots, seed):
    experiment = preparation.copy()
    experiment.measure_all()
    outcome = detector.run(experiment, shots=shots, seed_simulator=seed).result()
    return outcome.get_counts().get("1", 0) / shots

for label, qc in [("Known 0", zero), ("Demo", version_a), ("Known 1", one)]:
    for shots in (100, 10_000):
        trials = [observed_noon(qc, shots, seed) for seed in range(5)]
        print(label, shots, "range over five batches", f"{min(trials):.1%} to {max(trials):.1%}")
```

Read across batches. The variation from sampling a finite number of shots is **shot noise**. The consistent shift away from the known control is **bias**. With 1,000 shots and a reported probability of 0.92, the typical fluctuation in a proportion, its **standard error**, is √(0.92 × 0.08 ÷ 1,000) ≈ 0.0086. Multiplying the shot count by 100 shrinks that error by ten under independent sampling. The faulty detector still loses about eight ones in every hundred.

**Change the fault.** Set only the first row to `[.98, .02]`. Before rerunning, decide which known control must stay the same and why the demo should move. Restore the original symmetric detector for the audit below.

<details><summary>What if all three controls move?</summary>
<p>The second row has not changed, so the known 1 should still give about 92% ones. The new demo averages (2% + 92%) ÷ 2 = 47%. Check the row order and rerun the cell that creates the backend. An old notebook object can retain the previous noise model.</p>
</details>

<details><summary>Would more qubits fix these errors?</summary>
<p>Extra physical qubits can be used to encode one protected <b>logical qubit</b>. For a toy example, if three bits should agree, 010 suggests the middle one flipped. The same pattern could also result from both outside bits flipping. The first diagnosis relies on an assumption about which errors are likelier.</p>
<p>Quantum error correction measures checks such as agreement between neighbours while protecting the encoded information. The three-bit illustration handles a particular flip error only. Phase errors require other checks. Ask a supplier how many logical qubits are available, for how many operations and at what measured error rate.</p>
</details>

## Identify a hidden preparation

A second supplier sends 502 ones from 1,000 direct shots and **907** ones from 1,000 shots after H. The detector has the original symmetric 8% error. Is the first preparation, the sign-reversed preparation or the quarter turn most consistent with both logs? Use your own simulated results as reference fingerprints. Then change 907 to 490. Would you certify the implementation from the closest match?

```python
mixed_ones = 907
candidates = {"aligned": version_a, "opposite": version_b, "quarter": positive}
predicted = {}
for name, original in candidates.items():
    qc = original.copy()
    qc.h(0)
    predicted[name] = .92 * noon(qc) + .08 * (1 - noon(qc))
nearest = min(predicted, key=lambda name: abs(predicted[name] - mixed_ones / 1000))
print("Expected counts after H", {k: round(1000*v) for k, v in predicted.items()})
print("Closest among these three", nearest)
metrics = dict(direct_ones=502, mixed_ones=mixed_ones, nearest_preparation=nearest,
               predicted_mixed_rate=round(predicted[nearest], 3),
               readout_checked=probe_ok, angle_checked=angle_ok, phase_checked=phase_ok,
               circuit_checks=probe_ok and angle_ok and phase_ok)
```

<details><summary>Check the decision</summary>
<p>At 907 the opposite preparation wins. Its prediction is 920 ones with a typical fluctuation of about 8.6 counts. At 490 the quarter turn is closest. A random mixture of aligned and opposite preparations in equal proportions also predicts 500. The conclusion depends on the candidates allowed.</p>
</details>

<details><summary>Does a 50/50 result prove the qubit was in an equal superposition?</summary>
<p>It establishes the observed split in this basis. A random mixture of definite morning and noon states can match the split. Prepare fresh copies and apply H before reading them. The aligned state gives all morning in the ideal test, while the mixture stays evenly split. This one comparison still cannot identify every possible state.</p>
</details>

**Move on when** you can build and sample a one-qubit test without the worked code, explain how a measurement can break it, and choose a control that separates a detector fault from a preparation error.

**Decision note.** Give a 30-second technical briefing. Show one circuit change, name the error it caught, and explain what evidence you still need from real hardware.

**Mental model.** Gates change how amplitudes combine, and the squared lengths predict measurement probabilities. When the counts look wrong, change the preparation or the wait to tell which part of the experiment could be responsible.
