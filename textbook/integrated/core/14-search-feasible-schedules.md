# Can two qubits find a schedule that the desk can actually use?

A supplier offers a circuit that always returns a valid plan in one search step. You get to choose the test. First write the bank’s acceptance rule in ordinary Python. Then change just one contract term and see whether the guarantee survives.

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
from math import isclose, sqrt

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

## Why the code has four entries for two wires

One wire has two possible readouts. For each possible A there are two possible B values, so the pair has 2 × 2 = 4 joint readouts. We keep one amplitude per **joint** result in the order `00, 01, 10, 11`. This ordering is our convention. The state `(0, 0, 1, 0)` puts all the weight in the third position, `10`.

Look down the SWAP column. Only the middle two labels exchange places, so only their amplitudes move. CNOT exchanges the final two instead. Neither gate needs to read a bit. On a superposition it moves each amplitude according to the same table, preserving its sign and phase. The simulator’s `readout` lists predicted probabilities. One physical readout would give just one plan.

```python
def SWAP(state):
    a00, a01, a10, a11 = state
    return a00, a10, a01, a11

def CNOT(state):
    a00, a01, a10, a11 = state
    return a00, a01, a11, a10

def prepare(plan):
    return tuple(int(p == plan) for p in plans)

def readout(state):
    assert isclose(sum(abs(a)**2 for a in state), 1)
    return {p: round(abs(a)**2, 6) for p, a in zip(plans, state) if abs(a) > 1e-12}

print("Input   SWAP           CNOT")
for plan in plans:
    q = prepare(plan)
    print(plan, "   ", readout(SWAP(q)), "  ", readout(CNOT(q)))
```

**Your turn.** The device reports `10` in B, A order. Which gate restores the desk’s order for *every* input? Replace the trial gate below and rerun. Check how the choice affects the bank’s decision.

```python
reorder = CNOT
desk_plan, = readout(reorder(prepare("10")))  # One definite output for this input
wiring_ok = all(reorder(prepare(p)) == prepare(p[::-1]) for p in plans)
print("Desk sees", desk_plan, "passes cash and timing checks", eligible(desk_plan))
print("All four inputs decoded correctly", wiring_ok)
```

<details><summary>Check the wiring</summary>
<p>Use <code>reorder = SWAP</code>. The desk sees <code>01</code>, so A goes in the morning and B at noon. CNOT gives <code>11</code>, which misses A’s deadline. If the supplier has already measured the bits, simply reverse their order in software. A physical SWAP is useful when the circuit itself needs the wires exchanged before its next operation.</p>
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

The function `H_A` uses the sum and difference from Workshop 13 twice. Hold B fixed at 0 to combine entries `00` and `10`. Hold B fixed at 1 to combine `01` and `11`. The code names the four entries `a, b, c, d` in table order. Read `CNOT(H_A(start))` from the inside out.

Would two separately prepared fair qubits give the last row? Each would have a half chance of morning, so together they would give `01` a chance of ½ × ½ = ¼. Here that chance is zero. For this known pure state, no pair of independent qubit descriptions can reproduce the joint state. This is **entanglement**.

<details><summary>Why does the code multiply opposite corners?</summary>
<p>Suppose the two individual pairs were (u, v) for A and (x, y) for B. The joint entries would be ux, uy, vx and vy, where adjacent letters mean multiplication. The diagonal products (ux)(vy) and (uy)(vx) both use each factor once. They must match. In our last row the products are s × s = ½ and 0 × 0 = 0. This test works on the simulated pure-state amplitudes. The tiny tolerance <code>1e-12</code> allows for rounding.</p>
</details>

```python
def H_A(state):
    a, b, c, d = state
    return tuple(x / sqrt(2) for x in (a + c, b + d, a - c, b - d))

def entangled(state):
    a00, a01, a10, a11 = state
    return abs(a00 * a11 - a01 * a10) > 1e-12

start = prepare("00")
pair = CNOT(H_A(start))
print("H on A, then CNOT", readout(pair), "entangled", entangled(pair))
print("CNOT, then H on A", readout(H_A(CNOT(start))))
```

**Did CNOT copy the first qubit?** With a definite bit and a target at 0 it copies that bit. With the aligned state, two independent copies would give four equally likely pairs, including `01` and `10`. This circuit produces neither. It has made a correlation. Any gate that copied both basis states would have to act on their sum by adding their two outputs too, giving the same problem. This is the key obstacle to copying an arbitrary unknown state, called **no-cloning**.

After H, only `00` and `10` have nonzero amplitude. CNOT moves the second amplitude to `11`. The resulting entangled pair is an example of a **Bell state**. It gives two equally likely outcomes, both payments early or both late. Neither plan passes. Reversing the gates leaves B fixed at morning because CNOT acts first on `00`.

### Could a shared coin fake those counts?

Yes. Toss one coin and set both slots to its result. You get the same counts for `00` and `11`. Repeat the experiment with one extra CNOT followed by H on A **before measuring**. This undoes our two gates in reverse order. For the Bell preparation both outputs must return to `00`. What happens to the coin mixture?

```python
def undo(q):
    return H_A(CNOT(q))

print("Reverse the Bell circuit", readout(undo(pair)))
for label in ("00", "11"):
    print("Reverse a definite input", label, readout(undo(prepare(label))))
```

Each definite input now produces `00` or `10` with equal probability. Averaging these alternatives gives the same 50/50 split. The Bell preparation returns `00` every time in this ideal simulation. A single measurement setting can hide the distinction between shared randomness and a coherent pair. The second test distinguishes these particular preparations.

## Can a timed interaction reproduce CNOT?

Imagine a supplier can apply H to B alone and let two atoms interact for a chosen time. Can those controls reproduce CNOT? Use `10` as a hardware test, even though it misses A’s payment deadline.

<pre>A   1 ─────────┌───────────┐───────── read
               │ interact  │
B   0 ── H ────└───────────┘── H ──── read</pre>

1. The first H gives equal positive amplitudes to `10` and `11`. Only B varies.
2. Assume the interaction shifts the energy of `11` alone. That amplitude turns relative to `10` as time passes. Wait just long enough for a half turn. Now the two amplitudes have opposite signs.
3. H on B combines them. The sum cancels at `10` and the difference puts all the probability at `11`. B flipped. Starting at `00` instead, neither branch contains `11`. The two H gates undo each other.

Requesting a list of gates is **digital quantum computing**. Choosing a physical interaction and how long it acts is **analog control**. Using both in one coherent run, before measuring, is **digital-analog computing**. The mathematical description of the energies and interactions that govern this evolution is the **Hamiltonian**. Here the supplier must be able to isolate the extra energy of `11`.

Try stopping halfway through the intended wait, then doubling it. The code measures time in units of the wait needed for a sign change. A half turn is `pi` radians. `cos(angle) - 1j * sin(angle)` is a unit-length arrow turned clockwise by that angle. Only the last amplitude is multiplied by it.

```python
from math import cos, pi, sin

def H_B(state):
    a, b, c, d = state
    return tuple(x / sqrt(2) for x in (a + b, a - b, c + d, c - d))

def timed_flip(state, wait):
    a, b, c, d = H_B(state)
    angle = pi * wait
    phase = cos(angle) - 1j * sin(angle)
    return H_B((a, b, c, d * phase))

for wait in (0, 0.5, 1, 2):
    print("Wait", wait, "· input 10 →", readout(timed_flip(prepare("10"), wait)))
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

The `entangled` check compares the two diagonal products of a pure state’s amplitude grid. Separate qubit states give equal products. In the marked row they are ¼ and −¼. The qubits are **entangled** even though direct measurements still look like two independent fair coins.

```python
def search(rule):
    start = [0.5] * 4
    marked = [-a if rule(p) else a for p, a in zip(plans, start)]
    mean = sum(marked) / 4
    final = [2 * mean - a for a in marked]
    for state in (start, marked, final):
        assert isclose(sum(abs(a)**2 for a in state), 1)
    return marked, final

marked, final = search(eligible)
print("After marking", marked, "entangled", entangled(marked))
print("After reflection", final, "entangled", entangled(final))
assert entangled(marked) and not entangled(final)
```

The final state is a definite plan. Entanglement during a calculation does not establish a speed advantage. Our simulator evaluated the rule on all four plans. A device implementation would need to encode amounts, compute and compare balances coherently, change the sign and undo temporary calculations so their records do not spoil interference. Ask the supplier to cost those steps.

## Test the guarantee yourself

Raise the line to AED 6 million. Then restore the original line but cut the receipt to AED 2 million. For each case, predict the number of valid plans and the chance that one measurement after one iteration passes the bank’s rule. Enter both pairs as a list such as `[(1, 1.0), (1, 1.0)]`. Use the printed amplitudes to troubleshoot.

```python
def assess(line, receipt):
    def rule(plan):
        return eligible(plan, line, receipt)
    good = [p for p in plans if rule(p)]
    marked, final = search(rule)
    probabilities = dict(zip(plans, [a*a for a in final]))
    success = sum(probabilities[p] for p in good)
    print("Line", line, "receipt", receipt, "marked", marked, "final", final)
    return len(good), success

my_pairs = None
observed = [assess(6, 3), assess(3, 2)]
if my_pairs is not None:
    assert my_pairs == observed, "Recheck both morning and closing balances."
    print("Both predictions match")
metrics = dict(base_success=assess(3, 3)[1], higher_line_success=observed[0][1],
               smaller_receipt_success=observed[1][1])
```

<details><summary>Check your stress test</summary>
<p>With a line of 6, both 00 and 01 pass. The mean after marking is zero, so reflection flips every sign. The probabilities stay equal and success is 50%. With a receipt of 2 the closing deficit is 4. No plan passes and success is zero. The pairs are (2, 0.5) and (0, 0.0).</p>
</details>

A failed sample cannot by itself prove infeasibility. The closing deficit bound can. For each proposed plan, verify the original contract and cash constraints before releasing a payment. If the bound rules out every plan, escalate the funding gap.

<details><summary>The supplier shows only 00 and 11. Does that prove the wires are entangled?</summary>
<p>Those counts do show that the recorded slots match. A shared classical coin produces the same pattern. Ask for the reverse-circuit test on fresh preparations and compare its predictions for the two explanations.</p>
</details>

**Move on when** you can trace CNOT and SWAP, explain how a timed interaction can flip B and check the search guarantee against the bank’s rule. Defer circuit compilation and larger search algorithms.

**Decision note.** Which contract change would you put in the supplier acceptance test? Explain what the desk should do if no plan passes.

**Mental model.** Keep one amplitude for each joint plan. The gates change where those amplitudes go and how they combine, while the bank’s rule independently determines whether a measured plan is usable.
