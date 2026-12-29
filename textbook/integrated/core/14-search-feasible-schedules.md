# Can two qubits find a schedule that the desk can actually use?

A supplier offers a circuit that always returns a valid plan in one search step. You get to choose the test. First write the bank’s acceptance rule in ordinary Python. Then change just one contract term and see whether the guarantee survives.

## Make the cash constraint executable

The bank opens with AED 3 million. Payment A costs AED 5 million and must go in the morning. Payment B costs AED 4 million and may go in the morning or at noon. A receipt of AED 3 million settles between the slots. Both payments must settle by noon. The borrowing line is AED 3 million, available throughout. Assume incoming funds immediately reduce borrowing.

Write a plan with two bits, A on the left and B on the right. Zero means morning and one means noon. In `01`, paying A takes cash to −2 million. The receipt raises it to 1 million. Paying B takes it to −3 million. The line covers the largest deficit. In `00` the closing deficit is identical. Can this plan survive the morning?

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

**SWAP** exchanges the states on the two wires. **CNOT** means controlled X. Here the left wire controls the right one. If the left bit is 1, flip the right bit. If the left bit is 0, leave the right bit alone. Neither gate measures the wires.

A two-qubit state lists amplitudes in the order `00`, `01`, `10`, `11`. For example, `(0, 0, 1, 0)` gives plan `10` with certainty. Predict where each gate sends that amplitude, then check all four inputs.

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

After H, only `00` and `10` have nonzero amplitude. CNOT moves the second amplitude to `11`. This **Bell state** is entangled, meaning the pair cannot be described as two separate pure states. It gives two equally likely outcomes, both payments early or both late. Neither plan passes. Reversing the gates leaves B fixed at morning because CNOT acts first on `00`.

## Build one search step

Two qubits have four joint outcomes. Start with both bits zero and apply a Hadamard gate to each. Each resulting amplitude is the product of two factors of one over the square root of two, giving ½. Each plan has probability ¼.

**Marking** reverses the sign of each eligible amplitude. A reversible operation doing this is called a phase oracle. No probabilities change yet. **Reflection** takes each signed amplitude the same distance to the other side of the mean. These operations together form one iteration of Grover search.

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

**Move on when** you can trace CNOT and SWAP on a plan, check the search against the classical reference and give a counterexample to guaranteed success. Defer circuit compilation and larger search algorithms.

**Decision note** Which contract change would you put in the supplier acceptance test? Explain what the desk should do if no plan passes.
