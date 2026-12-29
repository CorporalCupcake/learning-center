# Test a read-only agent

**20 minutes · Can reviewers assemble a trustworthy evidence note faster?**

Our fictional bank can investigate six payment alerts per day. For each alert a reviewer needs one fact. At 09:00, what status did the evidence show for the receipt? A draft must cite a current record or flag the question for a person. The reviewer keeps every decision.

A language model can draft fluent text even when the evidence is missing. Test the evidence policy first. A fixed lookup reads one source. An agent observes the result before choosing its next tool. We will implement that choice with explicit rules so each step can be inspected.

## Set the answer key first · 4 minutes

These six synthetic alerts represent one morning. Each record has a source ID, a status and a validity window in hours. The start counts and the end is excluded. Both sources are approved for this exercise. An answer of `None` means the reviewer needs to investigate.

```python
expected = {1: "logged", 2: "pending", 3: "logged", 4: None, 5: None, 6: None}
sources = {
    "register": {
        1: [("R1", "logged", 8, 12)],
        2: [("R2", "pending", 8, 10)],
        3: [("R3", "pending", 7, 9)],
        5: [("R5a", "logged", 8, 12), ("R5b", "pending", 8, 12)],
    },
    "archive": {
        3: [("A3", "logged", 9, 11)],
        6: [("A6", "logged", 10, 12)],
    },
}
```

## Let evidence determine the next lookup · 6 minutes

Fixed retrieval always reads the register once. The agent has a two-call limit per alert and chooses whether to consult the archive after seeing the register. Conflicting current entries go straight to a human. The agent can only read these two local tables for a listed alert. It has no payment controls.

```python
def lookup(tool, alert):
    if tool not in ("register", "archive") or alert not in expected:
        raise ValueError("Lookup outside scope")
    return [(ref, status) for ref, status, start, end in sources[tool].get(alert, [])
            if start <= 9 < end]

def draft(alert, limit):
    if limit not in (1, 2):
        raise ValueError("Choose a budget of one or two calls")
    tool = "register"
    for calls in range(1, limit + 1):
        rows = lookup(tool, alert)
        statuses = {status for ref, status in rows}
        if len(statuses) == 1:
            ref, status = rows[0]
            return status, f"{tool}/{ref}", calls
        if rows:
            return None, "Human review — conflicting records", calls
        if tool == "archive":
            break
        tool = "archive"
    return None, "Human review — no current evidence found", calls
```

## Compare notes on the same alerts · 5 minutes

Count an answer as supported only when both status and citation match the independently specified key. Every other substantive answer counts as unsafe. Inspect the referrals too. A system that always abstains could score zero unsafe answers.

```python
citations = {1: "register/R1", 2: "register/R2", 3: "archive/A3"}

def evaluate(limit):
    supported = unsafe = total = 0
    for alert, truth in expected.items():
        status, evidence, calls = draft(alert, limit)
        total += calls
        print(alert, status or "Refer", evidence, calls)
        if status is not None:
            if status == truth and evidence == citations.get(alert):
                supported += 1
            else:
                unsafe += 1
    return dict(supported=supported, unsafe=unsafe, calls=total)

baseline = evaluate(1)
agent = evaluate(2)
print("Fixed", baseline)
print("Agent", agent)
```

## Try a tighter budget · 3 minutes

Predict which draft changes if the agent gets one call per alert. Change the limit below to 1 and rerun this cell.

```python
trial_limit = 2
print(evaluate(trial_limit))
```

**Worked check.** One call gives two supported drafts, zero unsafe answers and six calls. Alert 3 loses its citation because R3 expires at 09:00. With two calls allowed, the agent finds A3. It spends three extra calls across the queue for that one additional draft.

## Decide whether to fund a timed test · 2 minutes

These deterministic rules establish neither speed nor real language model reliability. They also skip the archive when the register already has a current answer. A conflict across sources could go unseen.

Type your decision into `note`. Would you test again? Specify a stop condition. For a follow-up, alternate manual and assisted review across matched alerts, time reviewers through citation checks and referrals, and have a second reviewer audit errors. Count all six cases, including unfinished work.

```python
from pilot import record

metrics = dict(cases=len(expected), baseline_supported=baseline["supported"],
               agent_supported=agent["supported"], unsafe=agent["unsafe"], calls=agent["calls"])
record(3, metrics, note="")
```

**Only if needed** · [Attention and context](library/studies/06-credit-document-review/49-attention-and-context-windows.ipynb) · [Agent authority and approvals](library/studies/06-credit-document-review/52-agent-authority-and-payment-approvals.ipynb) · [Full retrieval and abstention audit](library/projects/06-credit-document-review.ipynb)
