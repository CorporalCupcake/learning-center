# What deserves the next research budget?

You have ten minutes with the investment committee. They want one recommendation, the strongest objection to it and a concrete decision they can make today. The operating teams need a different level of detail. Deliver a one-page brief and a technology watchlist they can use after the meeting.

Your task has two parts. Decide whether the euro funding policy qualifies for another trial. Then decide which research question deserves attention next. A rejected proposal can expose a valuable problem. A technically successful demonstration can be a poor investment.

## Trace the evidence

Recall how a small extra collateral call could break the funding plan in Workshop 04. Look for the equivalent weak point in each pilot. Retrieve the outputs recorded on this machine. Distinguish a calculation run locally from a decision you defended yourself. A worked example cannot demonstrate independent replication. Reopen any case whose inputs changed. A revised funding table after the first replay needs fresh evidence.

```python
from pilot import result, state, PORTFOLIO
import csv

records = {n: result(n) for n in (8, 12, 16, 17, 18, 19)}
for n, row in records.items():
    print(n, state(row))

example = dict(net_aed=130, lower_aed=-10.75, upper_aed=15, peak_lots=4,
               outage_gain_aed=-240, original_table=True, quiet_lots=0, warning_lots=5,
               missing_lots=3, rule_checked=False)
audit = records[19].get("metrics", example)
source = "Local replay" if records[19] else "Worked example"
keys = ("quiet_lots", "warning_lots", "missing_lots")
same = all(records[18].get("metrics", {}).get(k) == audit[k] for k in keys)
passes = audit["lower_aed"] > 0 and audit["peak_lots"] <= 2
independent = bool(records[19]) and same and audit["original_table"] and records[18]["metrics"]["learner_policy"]
print(source, "· matches current policy", same, "· numerical gates", passes)
print("Learner table matches first replay", independent)
```

If the table fails either requirement, keep it out of the live process. If it passes, ask whether your test measured the right thing. A positive result in a fictional replay cannot confirm available funding, source permissions, operating costs or performance at a different correspondent. Limit the next step to a monitored comparison with no influence on payment instructions.

## Translate a pilot into an investment decision

The revised quote from Workshop 18 charges AED 3,000 upfront plus AED 6 each day. The replay already charged 40 × 6 = AED 240. Subtracting that again would double-count the fee. Finance wants to know how many operating days of the observed mean savings it would take to recover that initial cost. Use the lower estimate too. A non-positive rate cannot repay the investment under that scenario.

<details><summary>Calculate the worked case by hand before running your table</summary>
<p>The score is AED 130 over 40 days, or 130 ÷ 40 = AED 3.25 per day. Divide 3,000 by 3.25 to get 923.08 operating days. At 923 days we have only AED 2,999.75. Round up to 924 full days. At 100 days the result would be 100 × 3.25 − 3,000 = −2,675. At the lower estimate we lose money each day, so there is no payback.</p>
<p>This arithmetic assumes all gaps could be funded at the simulated price. The worked policy exceeded emergency capacity. Even the 924-day figure is hypothetical. We have no observed cost for failing to pay a supplier.</p>
</details>

```python
from math import ceil

setup_aed = 3_000
daily = audit["net_aed"] / 40
def payback(saving):
    return ceil(setup_aed / saving) if saving > 0 else "No payback"

print("Days at observed mean", payback(daily))
print("Days at lower estimate", payback(audit["lower_aed"]))
print("Net over 100 days if repeated", 100*daily - setup_aed)
```

The first screen used a broad opportunity estimate. This calculation uses a measured difference on a new period. Explain why you would update your earlier opinion. Extrapolation here is a sensitivity test. It assumes the same volumes, costs and error distribution. If a single breach can interrupt settlement, a positive mean cannot cancel that breach.

## Build a technology watchlist

Track an opportunity by the evidence that would change your priority. For each row choose **monitor**, **investigate**, **trial** or **stop**. Replace at least one suggested trigger with your own test. A useful trigger specifies a measurable change and an owner. “The technology improves” is too vague.

```python
def observed(n, key, unit):
    if not records[n]:
        return f"Workshop {n} has no local result"
    return f"{records[n]['metrics'][key]} {unit} in the local simulation"

watch = [
    ["Payment ranking", "investigate", observed(8, "gain", "extra discoveries"),
     "Operations", "No segment burden increase above four percentage points on a fresh period"],
    ["Evidence agent", "investigate", observed(12, "slowest_minutes", "minutes at worst"),
     "AI engineering", "No unsupported conclusions and every reviewed case within 18 minutes"],
    ["Hybrid scheduler", "monitor", observed(16, "hybrid_passes", "valid days out of four"),
     "Research", "Replayable peak workload beating the qualifying classical baseline on full cost"],
    ["Euro funding", "trial" if passes and independent else "investigate",
     f"{source} · {audit['peak_lots']} lots short at worst",
     "Treasury", "Independent positive lower saving with at most two emergency lots"],
]
for item in watch:
    print(item[0], "·", item[1], "·", item[2])
```

**Challenge the committee.** A sponsor says “the model finds more issues, therefore it saves money.” Explain the missing causal step. A second sponsor wants to buy a quantum service because a circuit used fewer queries. Which costs did that comparison omit? Finally, identify an opportunity the bank could pursue without a new model at all.

## Turn a promising idea into a decision date

Suppose the committee funds an earlier warning file. Engineering needs ten days to obtain timestamped data. Treasury needs six days to agree what counts as a late signal. They can start together. A four-day independent replay needs **both**.

<pre>Data access       10 days ─┐
                            ├─ matched replay 4 days → decision on day 14
Rule agreement     6 days ─┘</pre>

The slower prerequisite sets the start of the replay. The ten days plus four days form the **critical path**. A three-day delay to the rule still fits. A three-day delay to data access moves the decision to day 17. If someone adds another currency, ask which input, approval or benchmark changes before committing to the same date.

Agree who can do what. The sponsor can fund the test. Engineering verifies the feed, Treasury keeps the existing booking rule in force and an independent reviewer checks the new comparison. Name the person who can halt a trial. A live booking change needs its own approval.

A one-page decision brief can become a white paper if another team needs to scrutinise the work. Keep the recommendation at the front. Attach the exact comparison, source versions, exclusions, failures, scope of the claim and a route to reproduce it. Date the recommendation and say which observation should trigger a revision.

## Write and export your brief

Choose a single investment. For a recommendation to stop, specify where the unused effort goes. Write the recommendation in your own words below. Put the technical detail in your project reports. Use the roadmap to assign a decision to each date, with a named function responsible for stopping.

```python
# Fill all five fields. The unedited notebook writes a rehearsal copy only.
advice = {
    "Recommendation": "",
    "Strongest objection and response": "",
    "Day 30 · evidence and owner": "",
    "Day 60 · prototype and comparison": "",
    "Day 90 · decision, cost ceiling and stop condition": "",
}
authored = all(value.strip() for value in advice.values())
ready = authored and independent and audit["rule_checked"]
label = "committee" if ready else "rehearsal"
evidence = (
    f"{source} on 40 days. Net saving AED {audit['net_aed']:,} under simulated prices. "
    f"Daily interval AED {audit['lower_aed']} to {audit['upper_aed']}. "
    f"Worst shortage {audit['peak_lots']} lots against a limit of two. "
    f"Feed outage gain AED {audit['outage_gain_aed']:,}. "
    f"Hypothetical payback in operating days · {payback(daily)}. "
    "The comparison prices every gap even if backup is unavailable. "
    f"Unfunded after backup EUR {max(0, audit['peak_lots'] - 2) * 10_000:,}."
)
sections = [f"# Funding research · {label}", "Fictional bank exercise", evidence]
if not ready:
    sections.append("Rehearsal only. Check your policy, independent replay, rule and written decisions.")
sections += [f"## {heading}\n\n{body.strip()}" for heading, body in advice.items() if body.strip()]
PORTFOLIO.mkdir(exist_ok=True, parents=True)
brief = PORTFOLIO / f"{label}-brief.md"
brief.write_text("\n\n".join(sections) + "\n", encoding="utf-8")
with (PORTFOLIO / f"{label}-watchlist.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Opportunity", "Priority", "Evidence", "Owner", "Revisit when"])
    writer.writerows(watch)
print("Saved", brief.name, "and", f"{label}-watchlist.csv")
metrics = dict(evidence_days=40, observed_net_aed=audit["net_aed"], gates_passed=passes,
               original_policy_match=independent, authored_brief=authored, committee_ready=ready)
```

<details><summary>Challenge your brief against a worked recommendation</summary><p>With the worked table, I would decline the service contract. The simulated gain of AED 130 over forty days assumes every shortage can be funded. Four missing lots against two of emergency cover leave EUR 20,000 unfunded. Even the hypothetical mean takes 924 operating days to repay setup. My first month would fund a timestamp audit with the correspondent. By day 60 I would compare an earlier status file against the frozen buffer on the same dates. By day 90 I would stop if either emergency cover or the lower saving bound fails. The strongest objection is that a better forecast could rescue the economics. Test it on fresh days only after establishing that its signal arrives in time.</p></details>

<details><summary>“If the pilot fails, have we wasted the month?”</summary>
<p>The replay can rule out a purchase and expose a dependency on warning quality. Name which spending decision changed and which uncertainty remains. A failed test with no credible comparison or influence on a decision is much harder to justify.</p>
</details>

**Move on when** a colleague can reproduce your figures, explain why you rejected an alternative and state exactly what evidence would change your decision. Put the report away for a week. Then repeat the argument for another currency with a different cutoff and a smaller emergency line.

**Decision note.** Record the hardest objection you received or anticipate and the smallest experiment that would settle it. Your final outputs are in `portfolio/workshops/`.

**Mental model.** A recommendation connects a measured result to a specific commitment. State what the evidence can support today, who owns the next test and what result would make you change course.
