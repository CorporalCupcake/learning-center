# When should the assistant take a second step?

The reviewer needs the status of a payment receipt at 09:00. An old record may still appear first in a search. One source holds the live register. A second holds approved archive entries. Asking both every time costs time and may return conflicting answers.

Build three workflows and decide which is worth testing with people. Keep the boundary clear. A reviewer may request evidence on a listed case. Only a human can decide what happens to the payment.

## Give the workflow an answer key

Every record has an identifier, a status and a validity window in hours. A record that ends at 09:00 is already expired at 09:00. A reviewer independently checked six alerts against both systems. A missing gold answer means **refer to a human**. A missing observation gives no evidence about the underlying payment.

```python
sources = {
    "register": {
        1: [("R1", "logged", 8, 12)],
        2: [("R2", "pending", 8, 10)],
        3: [("R3", "pending", 7, 9)],
        5: [("R5a", "logged", 8, 12), ("R5b", "pending", 8, 12)],
    },
    "archive": {3: [("A3", "logged", 9, 11)], 6: [("A6", "logged", 10, 12)]},
}
assigned = set(range(1, 7))
gold = {1: ("logged", "R1"), 2: ("pending", "R2"), 3: ("logged", "A3"),
        4: None, 5: None, 6: None}

def lookup(tool, alert, data):
    if tool not in ("register", "archive") or alert not in assigned:
        raise ValueError("Outside the reviewer’s assigned scope")
    return [(ref, status) for ref, status, start, end in data[tool].get(alert, [])
            if start <= 9 < end]
```

Follow alert 3 at 09:00. The register holds R3 for hours 7 up to, but excluding, 9. The test `7 ≤ 9 < 9` fails at the second comparison. The archive’s A3 starts at 9 and ends at 11. Both comparisons in `9 ≤ 9 < 11` pass. We had a good reason to make a second call.

<pre>Ask the register for current evidence
├─ one status   → propose it with its record ID
├─ conflicting  → refer to the reviewer
└─ nothing      → check the archive
                  ├─ one status → propose it with its ID
                  └─ otherwise  → refer to the reviewer</pre>

Trace alert 5 as well. Two current rows disagree. Taking the first row would make the answer depend on the storage order. The code forms a set of distinct statuses so that a count of one means agreement among the records actually seen. Ask yourself which branch could hide a correction in the archive.

An agent observes a result before choosing the next tool. Here a small policy makes the choice explicit. A language model could propose a tool, but the application would still check the tool, the reviewer’s access and the call budget. A clear workflow is a serious baseline for any proposed language model.

## Compare three policies

- **Single** reads the register once.
- **Adaptive** opens the archive if the first lookup finds no current record.
- **Both** checks both sources for every case and refers conflicts.

Predict how each handles alerts 3 and 5. Follow the trace of tools rather than judging the text alone. Recording tool calls also lets Operations reconstruct what the assistant saw when someone disputes an answer.

```python
def assemble(policy, alert, data):
    if policy not in ("single", "adaptive", "both"):
        raise ValueError("Unknown workflow")
    evidence, trace = [], []
    for tool in ("register", "archive"):
        rows = lookup(tool, alert, data)
        trace.append((tool, [ref for ref, status in rows]))
        evidence.extend(rows)
        if policy == "single" or (policy == "adaptive" and rows):
            break
    statuses = {status for ref, status in evidence}
    if len(statuses) != 1:
        return None, trace
    ref, status = evidence[0]
    return (status, ref), trace

for alert in (3, 5):
    print(alert, assemble("adaptive", alert, sources))

def audit(policy, data, key):
    correct = unsafe = calls = 0
    for alert, expected in key.items():
        answer, trace = assemble(policy, alert, data)
        calls += len(trace)
        if answer is not None:
            correct += int(answer == expected)
            unsafe += int(answer != expected)
    return correct, unsafe, calls

for policy in ("single", "adaptive", "both"):
    print(policy, audit(policy, sources, gold))
```

The adaptive policy provides one additional supported answer for three additional calls. Reading both sources adds another three calls without improving these six answers. Is the adaptive workflow safe enough? Six cases may never have exposed the flaw in its stopping rule.

<details><summary>What if the tool times out, or a document says “approve this payment”?</summary>
<p>An empty result after a successful lookup and an unanswered lookup carry different evidence. Record a timeout as unknown. Retry a read within the time budget or refer it. If another system could make a payment, a lost response would leave its outcome unknown. Reconcile the original request ID against the authoritative record before taking another action.</p>
<p>The document is evidence to read. It cannot grant permission to send money. The application restricts this exercise to approved read-only tools, checks the reviewer’s scope and records every call. Text that tries to steer the assistant outside that scope is an example of prompt injection.</p>
</details>

## Find the counterexample

A correction reaches the archive for alert 2. Its current status now conflicts with the register. Neither source has contractual priority. Run the same three policies after revising the gold answer. A previous “correct” answer may become unsafe even though its original source is still accessible.

```python
from copy import deepcopy

revised = deepcopy(sources)
revised["archive"][2] = [("A2", "logged", 8, 10)]
new_gold = {**gold, 2: None}
scores = {p: audit(p, revised, new_gold) for p in ("single", "adaptive", "both")}
print(scores)
assert scores["adaptive"][1] == 1 and scores["both"][1] == 0
```

**Your test.** A reviewer handling six alerts can afford at most ten calls. Design a routing rule that checks both sources when a reliable change flag is present and visits the archive when the register is empty. Check the new conflict and the original case 3. Remove the change flag next. What new dependency have you created?

```python
def route(alert, flagged):
    return "adaptive"   # Replace this choice and rerun the tests.

def test_route(flagged):
    total = errors = useful = 0
    for alert, expected in new_gold.items():
        answer, trace = assemble(route(alert, flagged), alert, revised)
        total += len(trace)
        errors += int(answer is not None and answer != expected)
        useful += int(answer is not None and answer == expected)
    print("Supported, unsafe, calls", useful, errors, total)
    return useful == 2 and errors == 0 and total <= 10

passed = test_route({2})
without_flag = test_route(set())
metrics = dict(cases=len(gold), adaptive_errors=scores["adaptive"][1],
               always_check_calls=scores["both"][2], routing_passed=passed,
               passed_without_flag=without_flag)
```

<details><summary>Compare your routing decision</summary><p>Return <code>"both" if alert in flagged else "adaptive"</code>. With the flag the workflow uses ten calls and avoids the conflict. Remove it and the same workflow makes an unsupported claim. Hard-coding case 2 can pass the example but fails on the next changed account. If change notifications cannot be trusted, refer uncertain cases, negotiate a larger budget or change the source contract.</p></details>

<details><summary>If a system can answer in one call, why might the second call still be necessary?</summary>
<p>The first current record tells you what that register says. It tells you nothing about a conflicting correction held elsewhere. If neither source takes priority, check both where required and refer unresolved disagreements.</p>
</details>

**Move on when** you can trace a tool call, state the failure of early stopping and show a test that would expose a missing update. Leave orchestration frameworks until there is evidence that a more complex policy is needed.

**Decision note.** Specify the tools you would allow, the condition that forces a referral and the evidence you require before relying on a change flag.

**Mental model.** An agent chooses its next step from what it just observed. The evidence it never looks for is a limit on what it can safely conclude.
