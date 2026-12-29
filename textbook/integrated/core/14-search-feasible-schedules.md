# Can two qubits find a schedule that the desk can actually use?

A supplier offers a circuit that always returns a valid plan in one search step. You get to choose the test. First write the bank’s acceptance rule in ordinary Python. Then change just one contract term and see whether the guarantee survives.

## Make the cash constraint executable

The bank opens with AED 3 million. Payment A costs AED 5 million and must go in the morning. Payment B costs AED 4 million and may go in the morning or at noon. A receipt of AED 3 million settles between the slots. Both payments must settle by noon. The borrowing line is AED 3 million, available throughout. Assume incoming funds immediately reduce borrowing.

Write a plan with two bits, A on the left and B on the right. Zero means morning and one means noon. In `01`, paying A takes cash to −2 million. The receipt raises it to 1 million. Paying B takes it to −3 million. The line covers the largest deficit. In `00` the closing deficit is identical. Can this plan survive the morning?

```python
from itertools import product
from math import isclose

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

## Build one search step

Two qubits have four joint outcomes. Start with both bits zero and apply a Hadamard gate to each. Each resulting amplitude is the product of two factors of one over the square root of two, giving ½. Each plan has probability ¼.

**Marking** reverses the sign of each eligible amplitude. A reversible operation doing this is called a phase oracle. No probabilities change yet. **Reflection** takes each signed amplitude the same distance to the other side of the mean. These operations together form one iteration of Grover search.

| Operation | 00 | 01 | 10 | 11 |
|---|---:|---:|---:|---:|
| Prepare | ½ | ½ | ½ | ½ |
| Mark | ½ | −½ | ½ | ½ |
| Reflect about ¼ | 0 | 1 | 0 | 0 |

Inspect the marked row. If the qubits had separate pure states, their four joint amplitudes would factor into products. For example, the amplitude of `01` would equal A’s zero amplitude times B’s one amplitude. Multiplying opposite corners of the two-by-two amplitude grid would give the same result along either diagonal. Here one product is ¼ and the other −¼. This joint pure state cannot factor. It is **entangled**, even though a direct measurement still looks like two independent fair coins.

```python
def entangled(state):
    a00, a01, a10, a11 = state
    return abs(a00 * a11 - a01 * a10) > 1e-12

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

**Move on when** you can build a classical reference, trace the two signs that cause cancellation and give a counterexample to guaranteed success. Defer circuit compilation and larger search algorithms.

**Decision note** Which contract change would you put in the supplier acceptance test? Explain what the desk should do if no plan passes.
