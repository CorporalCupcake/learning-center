# Can two qubits find a schedule that the desk can actually use?

A supplier offers a circuit that always returns a valid plan in one search step. You get to choose the test. Build an independent check of the contract, use Qiskit to catch a wiring error, then change a contract term and see whether the search still works.

## Make the cash constraint executable

The bank opens with AED 3 million. Payment A costs AED 5 million and must go in the morning. Payment B costs AED 4 million and may go in the morning or at noon. A receipt of AED 3 million settles between the slots. Both payments must settle by noon. The borrowing line is AED 3 million, available throughout. Assume incoming funds immediately reduce borrowing.

Write a plan with two bits, A on the left and B on the right. Zero means morning and one means noon. In `01`, paying A takes cash to −2 million. The receipt raises it to 1 million. Paying B takes it to −3 million. The line covers the largest deficit. In `00` the closing deficit is identical. Can this plan survive the morning?

Try paying both in the morning. Start with 3, subtract 5 and then 4. You reach −6 before the receipt arrives. The receipt brings you back to −3, but the line only covers 3. A plan can balance at noon and still fail at 10:00.

Read the first fork as A’s slot and the second as B’s. Each path gives one candidate schedule. Follow `01` with your finger.

<pre>Which slot for A?
├─ morning (0)
│  ├─ B morning (0) → 00   needs 6 million, fails the line
│  └─ B noon    (1) → 01   needs 3 million, passes
└─ noon (1)
   ├─ B morning (0) → 10   A misses its deadline
   └─ B noon    (1) → 11   A misses its deadline</pre>

This is a tree of choices we wrote down from the contract. In Workshop 06 the model learned the questions from examples. Here we already know the rule, so we can discard the whole bottom branch before trying a quantum algorithm.

```python
from itertools import product
from math import isclose, pi

plans = ["".join(bits) for bits in product("01", repeat=2)]

def peak(plan, receipt=3):
    morning = sum(value for value, bit in zip((5, 4), plan) if bit == "0")
    morning_balance = 3 - morning
    closing_balance = 3 + receipt - 9
    return max(0, -morning_balance, -closing_balance)

def eligible(plan, line=3, receipt=3):
    return plan[0] == "0" and peak(plan, receipt) <= line

for plan in plans:
    print(plan, "peak in AED millions", peak(plan), "passes", eligible(plan))
assert [p for p in plans if eligible(p)] == ["01"]
```

This classical enumeration gives an exact reference. The two plans starting with 1 fail the contract even if the desk has enough cash. A solver could discard them together. With many payments this ability to eliminate whole groups matters when choosing a baseline.

## Check which payment each wire controls

The supplier’s device returns plans in B, A order. The desk expects A, B. A test with both payments in the morning would hide this mismatch. Send a known input with different slots before trusting the search.

Use `10` as the test input. To change the wire order, put the old right entry on the left and the old left entry on the right. We need `01`. This exchange is called **SWAP**. A wire in a circuit diagram represents one qubit as time passes.

Now try a different instruction. Keep the left bit and flip the right bit only when the left bit is 1. From `10` this gives `11`. From `01` the left bit is 0, so the right bit stays 1. This is a **controlled NOT**, abbreviated **CNOT** or **CX**. NOT is the X gate from Workshop 13. We call the left wire the control and the right wire the target.

| Input | SWAP | CNOT | Why CNOT does that |
|---|---|---|---|
| 00 | 00 | 00 | Control 0 leaves 0 alone |
| 01 | 10 | 01 | Control 0 leaves 1 alone |
| 10 | 01 | 11 | Control 1 flips 0 to 1 |
| 11 | 11 | 10 | Control 1 flips 1 to 0 |

## Debug the supplier’s Qiskit adapter

A wire number, a position in a printed string and a payment name are three different things. Drawings usually put wire 0 at the top. With `measure_all()` here, Qiskit prints **wire 1 on the left, wire 0 on the right**. Assign `A = 1` and `B = 0` so the output reads AB. For example, `qc.x(B)` should produce `01`. The [Qiskit bit ordering guide](https://quantum.cloud.ibm.com/docs/en/guides/bit-ordering) is worth keeping open when debugging.

Each circuit starts at `00`. For a CNOT, tell Qiskit which wire controls the operation and which one to flip. The target flips only when the control is 1. `qc.cx(A, B)` reads “if A, flip B”. `qc.swap(A, B)` exchanges the states. Neither gate measures the wires.

The developer tested `00` and shipped. Try `10`. Predict which lines in the table will expose a reversal of control and target. Repair the single bad call.

```python
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, Operator
from qiskit.primitives import StatevectorSampler

A, B = 1, 0

def prepare(plan):
    qc = QuantumCircuit(2)
    if plan[0] == "1":
        qc.x(A)
    if plan[1] == "1":
        qc.x(B)
    return qc

def supplier_link(plan):
    qc = prepare(plan)
    qc.cx(B, A)  # The supplier interprets the top wire as A.
    return qc

def readout(qc):
    probabilities = Statevector.from_instruction(qc).probabilities_dict(decimals=8)
    return {str(p): float(v) for p, v in probabilities.items()}

expected = {"00": "00", "01": "01", "10": "11", "11": "10"}
failures = [p for p in plans if readout(supplier_link(p)) != {expected[p]: 1.0}]
print(supplier_link("10").draw("text"))
print("Inputs that fail the contract", failures)
```

<details><summary>How can the drawing look right while the wrong payment moves?</summary>
<p>Use <code>qc.cx(A, B)</code>. The solid dot should be on wire 1 and the circled plus on wire 0. The starter leaves 10 unchanged and incorrectly changes 01 to 11. A drawing’s top line is a poor substitute for a named wire map.</p>
</details>

**Now fix the import.** A separate feed encodes BA. It sends `10` for a valid plan. You need the qubits in desk order **before** another operation. Add the correct gate yourself and test all four inputs. If the supplier had already measured, you could simply reverse the string in software.

```python
def to_desk(plan_ba):
    qc = prepare(plan_ba)
    # Exchange the states before the rest of the circuit.
    return qc

desk_plan, = readout(to_desk("10"))
wiring_ok = all(readout(to_desk(p)) == {p[::-1]: 1.0} for p in plans)
print("Desk reads", desk_plan, "· eligible", eligible(desk_plan), "· all inputs pass", wiring_ok)
```

<details><summary>Check the import independently of the search</summary>
<p>Use <code>qc.swap(A, B)</code>. The expected plan 01 makes A early and B late. CX would fail to exchange the two states on every input. The comma in <code>desk_plan,</code> asks Python to unpack exactly one key. Multiple keys would expose a mistaken superposition in this deterministic import.</p>
</details>

## Read a two-wire circuit

Back in the desk’s A, B order, read the circuit from left to right. H puts A in an equal superposition. The dot marks the control of CNOT and the circled plus marks its target. Predict whether the two payments can end up in different slots.

<pre>A   0 ── H ── ● ──
              │
B   0 ─────── ⊕ ──</pre>

Start at `00`. H acts on A while B stays at 0. From Workshop 13 the morning state becomes two equal amplitudes of length `s`, where `s` is about 0.707. The two occupied positions must therefore be `00` and `10`. CNOT leaves `00` alone and carries the amplitude at `10` to `11`.

| After | 00 | 01 | 10 | 11 |
|---|---:|---:|---:|---:|
| Preparation | 1 | 0 | 0 | 0 |
| H on A | s | 0 | s | 0 |
| CNOT from A to B | s | 0 | 0 | s |

The state description stores one amplitude for every joint readout, ordered `00, 01, 10, 11`. With two separately prepared fair qubits the `01` outcome would appear ½ × ½ = ¼ of the time. The pair in the last row gives zero chance to both mixed slots. For this known pure state, the pair cannot be represented by two separate qubit states. That is **entanglement**.

### Did the supplier actually prepare that state?

The supplier shows a histogram containing only `00` and `11`. Tossing one coin and copying its value to both slots would give the same pattern. Ask for a second experiment. Before measuring, undo the whole preparation. If the supplier prepared the intended coherent pair, the inverse must get back to `00`. What would happen to a mixture of definite inputs?

Use `.inverse()` to reverse the operation and `.compose()` to put circuits in sequence. By default `compose` returns a new circuit, leaving the original unchanged.

```python
bell = QuantumCircuit(2)
bell.h(A)
bell.cx(A, B)
print(bell.draw("text"))
undo = bell.inverse()
for source, qc in [("Circuit", bell), ("Coin heads", prepare("00")), ("Coin tails", prepare("11"))]:
    print(source, "before", readout(qc), "after inverse", readout(qc.compose(undo)))
```

The two definite inputs each give `00` or `10` with equal probability after the inverse. Their mixture still gives that split. The coherent pair returns `00` with certainty in this ideal model. You have a test that separates these two explanations. On a device, compare against a known input to estimate the errors added by the inverse itself.

**Did CNOT copy the first qubit?** With a definite bit and a target at 0 it copies that bit. With the aligned state, two independent copies would give four equally likely pairs, including `01` and `10`. This circuit produces neither. It has made a correlation. Any gate that copied both basis states would have to act on their sum by adding their two outputs too, giving the same problem. This is the key obstacle to copying an arbitrary unknown state, called **no-cloning**.

The coherent pair is called a **Bell state**. Neither of its measured plans meets our contract. A supplier can demonstrate an interesting physical state and still miss the scheduling objective.

## Can a timed interaction reproduce CNOT?

Imagine a supplier can apply H to B alone and let two atoms interact for a chosen time. Can those controls reproduce CNOT? Use `10` as a hardware test, even though it misses A’s payment deadline.

<pre>A   1 ─────────┌───────────┐───────── read
               │ interact  │
B   0 ── H ────└───────────┘── H ──── read</pre>

1. The first H gives equal positive amplitudes to `10` and `11`. Only B varies.
2. Assume the interaction shifts the energy of `11` alone. That amplitude turns relative to `10` as time passes. Wait just long enough for a half turn. Now the two amplitudes have opposite signs.
3. H on B combines them. The sum cancels at `10` and the difference puts all the probability at `11`. B flipped. Starting at `00` instead, neither branch contains `11`. The two H gates undo each other.

Requesting a list of gates is **digital quantum computing**. Choosing a physical interaction and how long it acts is **analog control**. Using both in one coherent run, before measuring, is **digital-analog computing**. The mathematical description of the energies and interactions that govern this evolution is the **Hamiltonian**. Here the supplier must be able to isolate the extra energy of `11`.

The supplier describes a tunable interaction. Model its effect with Qiskit’s controlled phase gate, `cp`. The angle `−π × wait` means a clockwise half turn at one unit of time. This circuit predicts the ideal phase effect. It sends no laser pulse.

**Could a shorter wait replace CX?** Check the complete transformation with `Operator.equiv`. It compares the operations on the whole input space, allowing a physically irrelevant overall phase. One input that happens to work is weak evidence.

```python
def timed_link(wait):
    qc = QuantumCircuit(2)
    qc.h(B)
    qc.cp(-pi * wait, A, B)
    qc.h(B)
    return qc

reference = QuantumCircuit(2)
reference.cx(A, B)
for wait in (.5, 1, 2):
    candidate = timed_link(wait)
    print(wait, "plans from 10", readout(prepare("10").compose(candidate)),
          "full match", Operator(candidate).equiv(Operator(reference)))
```

<details><summary>Why does twice the wait undo the flip?</summary>
<p>Half the intended wait gives the second arrow a quarter turn. The final H splits the chances evenly. One full wait gives a minus sign and flips B. Two waits give a whole turn, so the arrows line up again. A repeatable timing error can spoil the result even on a device with no random noise. Workshop 16 will use a computer to choose the next pulse <b>after</b> reading a batch. That is a separate kind of hybrid operation.</p>
</details>

## Build one search step

Two qubits have four joint outcomes. Start with both bits zero and apply a Hadamard gate to each. Each resulting amplitude is the product of two factors of one over the square root of two, giving ½. Each plan has probability ¼.

How can we make the valid plan more likely? First change its amplitude from +½ to −½. Its probability stays at ¼ because squaring removes the sign. This step is called **marking**. A circuit that applies the sign change according to the eligibility rule is a **phase oracle**.

Now add the four signed entries to get ½ − ½ + ½ + ½ = 1. Divide by four to get their mean of ¼. Mirror each entry across that mean.

- A rejected plan sits at +½, which is ¼ above the mean. Move it ¼ below the mean to zero.
- The accepted plan sits at −½, which is ¾ below the mean. Move it ¾ above the mean to one.

That second step is a **reflection**. Starting from the mean, subtract the old offset. For an entry `a` this gives `mean − (a − mean)`, which simplifies to `2 × mean − a`. Marking followed by reflection makes one iteration of **Grover search**. If you skip marking, every entry already equals its mean so nothing moves.

| Operation | 00 | 01 | 10 | 11 |
|---|---:|---:|---:|---:|
| Prepare | ½ | ½ | ½ | ½ |
| Mark | ½ | −½ | ½ | ½ |
| Reflect about ¼ | 0 | 1 | 0 | 0 |

## Build a working search and audit every returned plan

You know which plan should be marked from your independent test. Qiskit’s `cz` changes the sign of `11`. To mark `01` instead, temporarily flip A. Only `01` now occupies `11`. Apply CZ, then restore A. Forgetting the last X changes the plan itself.

Qiskit’s [grover_operator](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.circuit.library.grover_operator) accepts your marking circuit and supplies the reflection. We still need to prepare the equal split. Draw the complete job and check its **measured** answers against `eligible`.

```python
from qiskit.circuit.library import grover_operator

mark_one = QuantumCircuit(2)
mark_one.x(A)
mark_one.cz(A, B)
mark_one.x(A)

def search(oracle):
    qc = QuantumCircuit(2)
    qc.h([A, B])
    return qc.compose(grover_operator(oracle))

def audit_search(oracle, line, receipt, shots=256):
    qc = search(oracle)
    qc.measure_all()
    job = StatevectorSampler(seed=14).run([qc], shots=shots)
    counts = job.result()[0].data.meas.get_counts()
    good = sum(n for p, n in counts.items() if eligible(p, line, receipt))
    print("Line", line, "receipt", receipt, counts, "accepted", good, "of", shots)
    return good / shots

print(search(mark_one).draw("text", fold=75))
base_success = audit_search(mark_one, 3, 3)
```

Here the circuit encodes a rule we already solved. This exercises the wiring and tests a guarantee. For a larger case ask who turns the constraints into a circuit, how much extra workspace that takes and how the supplier uncomputes temporary results. Include classical preprocessing and the cost of checking answers before claiming a speedup.

## The contract changes while the circuit stays cached

Raise the line to six million. Both `00` and `01` now qualify because A still has to go early. A stale circuit that returns only `01` could report a perfect success rate while ignoring a valid alternative. Test the **marking** independently of the final counts.

**Build it.** Write a new two-wire marking circuit for “A is zero”. Use the X trick above and a single-wire Z. Leave B untouched. The check compares the action on every input up to an overall phase. Then reduce the receipt to two million at the original line. The closing deficit is four, so no plan qualifies. Use an empty marking circuit for that case.

```python
def relaxed_oracle():
    qc = QuantumCircuit(2)
    # Add gates that mark both plans with A in the morning.
    return qc

from qiskit.circuit.library import DiagonalGate

def matches_contract(oracle, line, receipt):
    signs = [-1 if eligible(p, line, receipt) else 1 for p in plans]
    return Operator(oracle).equiv(Operator(DiagonalGate(signs)))

relaxed = relaxed_oracle()
no_match = QuantumCircuit(2)
oracle_ok = matches_contract(relaxed, 6, 3)
print("Cached rule still matches?", matches_contract(mark_one, 6, 3))
print("New rule matches?", oracle_ok)
audit_search(mark_one, 6, 3)
higher = audit_search(relaxed, 6, 3)
smaller = audit_search(no_match, 3, 2)
metrics = dict(base_success=base_success, higher_line_success=higher,
               smaller_receipt_success=smaller, control_checked=not failures,
               swap_checked=wiring_ok, oracle_checked=oracle_ok,
               circuit_checks=not failures and wiring_ok and oracle_ok)
```

<details><summary>Why might a corrected search have a worse success rate?</summary>
<p>Insert <code>qc.x(A)</code>, <code>qc.z(A)</code>, <code>qc.x(A)</code>. Using Z alone marks the complementary half, which differs only by an overall sign in this particular test. The equivalence check accepts either. A stale one-answer rule can return an eligible plan every time. Its marking still fails the revised contract.</p>
<p>With two valid plans the marked amplitudes average zero. Reflection reverses signs and leaves every probability at ¼. Expect roughly 50% accepted. Even the empty starter oracle can produce that same success rate. The operator test is what tells you whether the phase rule is correct. With no valid plan the success rate is exactly zero.</p>
</details>

A failed sample cannot by itself prove infeasibility. The closing deficit bound can. For each proposed plan, verify the original contract and cash constraints before releasing a payment. If the bound rules out every plan, escalate the funding gap.

<details><summary>The supplier shows only 00 and 11. Does that prove the wires are entangled?</summary>
<p>Those counts do show that the recorded slots match. A shared classical coin produces the same pattern. Ask for the reverse-circuit test on fresh preparations and compare its predictions for the two explanations.</p>
</details>

**Move on when** you can debug a wire map, build the marking circuit and show how a stale rule can pass an output-only test. Workshop 16 measures the cost of translating gates for a device.

**Decision note.** Show the cached and revised results side by side. Explain why the higher success rate alone could lead a CTO to approve the wrong implementation.

**Mental model.** Keep one amplitude for each joint plan. The gates change where those amplitudes go and how they combine, while the bank’s rule independently determines whether a measured plan is usable.
