# When should the assistant take a second step?

The reviewer needs the status of a payment receipt at 09:00. An old record may still appear first in a search. One source holds the live register. A second holds approved archive entries. Asking both every time costs time and may return conflicting answers.

Replay three workflows. Then write the routing decision that keeps six alerts within a shared budget of ten tool calls. Keep the boundary clear. A reviewer may request evidence on a listed case. Only a human can decide what happens to the payment.

## Trace a decision before connecting a tool

Follow alert 3 at 09:00. The register record R3 covers 07:00 up to, but excluding, 09:00. It has just expired. The archive’s record A3 starts at 09:00 and ends at 11:00. The register has no current answer, so a second call is justified.

<pre>Ask the register for current evidence
├─ one status   → propose it with its record ID
├─ conflicting  → refer to the reviewer
└─ nothing      → check the archive
                  ├─ one status → propose it with its ID
                  └─ otherwise  → refer to the reviewer</pre>

An **agent** observes a result before choosing its next action. A **tool call** is a request for the surrounding application to do something, such as reading the current case. This agent uses explicit rules. If a language model proposed the next tool instead, the application would still need to check permission, validate arguments and control the budget.

### Which calls should the application accept?

Imagine a request with two fields, the tool name and alert number. An archive lookup for alert 7 has the right shape. This reviewer is assigned only alerts 1 through 6. The application must check both shape and scope before reading any records.

Use the JSON Schema validator from Workshop 10. These local dictionaries stand in for two read-only services. Each record holds its ID, status, start hour and expiry hour. A reviewer independently supplied `gold`, the expected answer for each case. A missing answer means **refer to a human**. The agent never sees the answer key while choosing its tools.

```python
from jsonschema import Draft202012Validator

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

request_schema = Draft202012Validator({
    "type": "object",
    "properties": {"tool": {"enum": ["register", "archive"]},
                   "alert": {"type": "integer"}},
    "required": ["tool", "alert"],
    "additionalProperties": False,
})

def lookup(request, data):
    if not request_schema.is_valid(request):
        raise ValueError("Unknown tool or malformed arguments")
    tool, alert = request["tool"], request["alert"]
    if alert not in assigned:
        raise PermissionError("Case outside reviewer’s scope")
    return [(ref, status) for ref, status, start, end in data[tool].get(alert, [])
            if start <= 9 < end]

for request in ({"tool": "archive", "alert": 3}, {"tool": "archive", "alert": 7},
                {"tool": "release", "alert": 3}, {"tool": "register", "alert": 5}):
    try:
        print(request, lookup(request, sources))
    except (ValueError, PermissionError) as error:
        print(request, "blocked", error)
```

Try changing the alert number `3` into the string `"3"` in one request. It looks the same on a screen. At the service boundary it violates the integer contract. A blocked request requires handling, while an empty list means a permitted query completed and found nothing.

Alert 5 illustrates a third result. Two current rows disagree. Taking the first row would make the recommendation depend on storage order. A set of distinct statuses lets us recognise that conflict.

## Compare three policies

- **Single** reads the register once.
- **Adaptive** opens the archive if the first lookup finds no current record.
- **Both** checks both sources for every case and refers conflicts.

Predict how each handles alerts 3 and 5. A **trace** records each attempted step and the evidence returned. Read it alongside the answer. Recording tool calls also lets Operations reconstruct what the assistant saw when someone disputes an answer.

```python
def assemble(policy, alert, data):
    if policy not in ("single", "adaptive", "both"):
        raise ValueError("Unknown workflow")
    evidence, trace = [], []
    for tool in ("register", "archive"):
        rows = lookup({"tool": tool, "alert": alert}, data)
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

A correction reaches the archive for alert 2. Its current status now conflicts with the register. Neither source has contractual priority. Predict which policy would miss the correction. Then run all three policies after revising the gold answer. A previous “correct” answer may become unsafe even though its original source is still accessible.

```python
from copy import deepcopy

revised = deepcopy(sources)
revised["archive"][2] = [("A2", "logged", 8, 10)]
new_gold = {**gold, 2: None}
scores = {p: audit(p, revised, new_gold) for p in ("single", "adaptive", "both")}
print(scores)
assert scores["adaptive"][1] == 1 and scores["both"][1] == 0
```

## Route the next six reviews

The reviewer can afford ten calls for six alerts. Checking both sources for every alert would take twelve. Write the decision in `route`. When a trusted change notification names the alert, check both sources. For other alerts, keep the adaptive fallback. The application still validates each call.

**Your turn.** Have `route` return one of the policy names. Use `alert in flagged` to test for a change. Aim for two supported responses, zero unsafe ones and at most ten calls. Read the mismatches before changing the rule. Then see what happens when the change arrives on another account or the notification is lost.

```python
def route(alert, flagged):
    return "adaptive"   # Replace this choice and rerun the tests.

def test_route(flagged, data=revised, key=new_gold):
    total = errors = useful = 0
    for alert, expected in key.items():
        answer, trace = assemble(route(alert, flagged), alert, data)
        if answer != expected:
            print("Review", alert, trace, "returned", answer, "expected", expected)
        total += len(trace)
        errors += int(answer is not None and answer != expected)
        useful += int(answer is not None and answer == expected)
    print("Supported, unsafe, calls", useful, errors, total)
    return useful == 2 and errors == 0 and total <= 10

print("Correction to alert 2")
first_pass = test_route({2})
print("Correction to alert 1 instead")
moved = deepcopy(sources)
moved["archive"][1] = [("A1", "pending", 8, 10)]
transfer_pass = test_route({1}, moved, {**gold, 1: None})
print("Lost notification for alert 2")
without_flag = test_route(set())
passed = first_pass and transfer_pass
print("Both flagged cases passed", passed)
metrics = dict(cases=len(gold), adaptive_errors=scores["adaptive"][1],
               always_check_calls=scores["both"][2], routing_passed=passed,
               passed_without_flag=without_flag)
```

<details><summary>Compare your routing decision</summary><p>Return <code>"both" if alert in flagged else "adaptive"</code>. With the flag the workflow uses ten calls and avoids the conflict. Remove it and the same workflow makes an unsupported claim. A special case for alert 2 fails the second test. Always checking both avoids the conflict and exceeds the budget by two calls. If change notifications cannot be trusted, refer uncertain cases, negotiate a larger budget or change the source contract.</p></details>

<details><summary>If a system can answer in one call, why might the second call still be necessary?</summary>
<p>The first current record tells you what that register says. It tells you nothing about a conflicting correction held elsewhere. If neither source takes priority, check both where required and refer unresolved disagreements.</p>
</details>

**Move on when** you can trace a blocked call, pass both flagged cases and explain why the lost notification still makes rollout risky. Leave orchestration frameworks until there is evidence that a more complex policy is needed.

**Decision note.** Specify the tools you would allow, the condition that forces a referral and the evidence you require before relying on a change flag.

**Mental model.** An agent chooses its next step from what it just observed. The evidence it never looks for is a limit on what it can safely conclude.
