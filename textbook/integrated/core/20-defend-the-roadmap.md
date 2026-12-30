# What deserves the next research budget?

The CTO can fund one experiment. You have one minute to ask for a decision. Your audience needs to know which problem it would solve, the result that changed your mind and the smallest next test worth funding. The committee also wants a written comparison of the alternatives and a clear stopping point.

## Check the evidence before using it

Workshop 04 showed why a good forecast score can miss the cost of a bad decision. Apply the same discipline here. Read the local results from each project. Check whether you can defend the difference from the baseline and whether the independent replay used the proposal you actually recorded. A rerun after changing the table is a sensitivity test on a seen period.

```python
from pilot import result, state, PORTFOLIO
import csv

records = {n: result(n) for n in (8, 12, 16, 17, 18, 19)}
for n, row in records.items():
    print(n, state(row))

example = dict(net_aed=130, lower_aed=-10.75, upper_aed=15, peak_lots=4,
               outage_gain_aed=-240, original_table=True, quiet_lots=0, warning_lots=5,
               missing_lots=3, rule_checked=False, freshness_checked=False,
               stale_gain_aed=-620, stale_breaches=4, start_day=101)
audit = records[19].get("metrics", example)
source = "Local replay" if records[19] else "Worked example"
keys = ("quiet_lots", "warning_lots", "missing_lots")
saved = records[18].get("metrics", {})
same = all(saved.get(k) == audit[k] for k in keys)
passes = audit["lower_aed"] > 0 and audit["peak_lots"] <= 2
independent = bool(records[19]) and same and audit["original_table"] and saved.get("learner_policy", False)
checks_done = audit["rule_checked"] and audit.get("freshness_checked", False)
print(source, "· matches current policy", same, "· numerical gates", passes)
print("Learner table matches first replay", independent, "· rule and freshness tested", checks_done)
```

If the table fails either requirement, keep it out of the live process. If it passes, ask whether your test measured the right thing. A positive result in a fictional replay cannot confirm available funding, source permissions, operating costs or performance at a different correspondent. Limit the next step to a monitored comparison with no influence on payment instructions.

## Translate a pilot into an investment decision

The revised quote from Workshop 18 charges AED 3,000 upfront plus AED 6 each day. The replay already charged 40 × 6 = AED 240. Subtracting that again would double-count the fee. Finance wants to know how many operating days of the observed mean savings it would take to recover that initial cost. Use the lower estimate too. A non-positive rate cannot repay the investment under that scenario.

Suppose the replay earns AED 130 in 40 days. That is 130 ÷ 40 = AED 3.25 per day. Even with a positive average, 100 days would recover only AED 325. Finance proposes a discount. What is the **largest setup price** that the measured mean could repay in 100 days? Is any positive price defensible at the lower estimate?

**Your turn.** Change the horizon and test a discounted setup price. Keep the original quote in the formal brief so the committee can tell quoted terms from a negotiation target.

```python
from math import ceil

setup_aed = 3_000
daily = audit["net_aed"] / 40
def payback(saving):
    return ceil(setup_aed / saving) if saving > 0 else "No payback"

horizon = 100
counteroffer = 1_500
for name, rate in [("Mean", daily), ("Lower estimate", audit["lower_aed"])]:
    print(name, "· payback days at quote", payback(rate),
          "· maximum recoverable setup AED", round(max(0, horizon * rate), 2),
          "· net at counteroffer AED", round(horizon * rate - counteroffer, 2))
```

This extrapolation assumes stable volumes, costs and errors. A payment gap exceeding emergency capacity makes the price calculation hypothetical. Even a large discount cannot provide missing euros. Compare your result with the opportunity screen in Workshop 17. Did the economics change, or did better evidence change your view?

## Build a technology watchlist

Track an opportunity by the evidence that would change your priority. For each row choose **monitor**, **investigate**, **trial** or **stop**. Replace at least one suggested trigger with your own test. A useful trigger specifies a measurable change and an owner. “The technology improves” is too vague.

```python
def observed(n, key, unit):
    measurement = records[n].get("metrics", {}).get(key)
    if measurement is None:
        return f"Workshop {n} has no local result for this measure"
    return f"{measurement} {unit} in the local simulation"

watch = [
    ["Payment ranking", "investigate", observed(8, "gain", "net additional issues found versus the old queue"),
     "Operations", "No segment burden increase above four percentage points on a fresh period"],
    ["Evidence agent", "investigate", observed(12, "slowest_minutes", "minutes at worst against an 18-minute limit"),
     "AI engineering", "No unsupported conclusions and every reviewed case within 18 minutes"],
    ["Hybrid scheduler", "monitor", observed(16, "hybrid_passes", "valid days out of four in the supplier replay"),
     "Research", "Replayable peak workload beating the qualifying classical baseline on full cost"],
    ["Euro funding", "trial" if passes and independent and checks_done else "investigate",
     f"{source} · {audit['peak_lots']} lots short at worst",
     "Treasury", "Independent positive lower saving with at most two emergency lots"],
]
for item in watch:
    print(item[0], "·", item[1], "·", item[2])
```

**Challenge your own pitch.** The model may find more issues without preventing a loss. The assistant may create a fast draft that still needs a long review. The quantum comparison may omit failed jobs, waiting time and verification. Pick the strongest competing proposal and name the measurement that could change your choice. Comparing counts, minutes and money as if they shared one scale would produce a meaningless ranking.

## Turn a promising idea into a decision date

Suppose the CTO funds a test of an earlier warning file. Engineering needs ten days for access. Operations needs six days to agree on a late signal. Start both now. The independent replay takes four days and needs both prerequisites.

<pre>Access           10 days ─┐
                           ├─ matched replay 4 days → decision on day 14
Signal rules      6 days ─┘</pre>

Access plus replay determines the earliest finish. This is the **critical path**. A three-day delay to the rules still fits. The same delay to access moves the decision to day 17. Name who can stop the experiment while the existing desk process remains in charge.

A white paper can follow if another team needs to reproduce the work. Attach the source versions, comparison, exclusions, failed cases, limits and a dated recommendation. Lead with the decision.

## Write and export your brief

Write the first field as a one-minute CTO pitch. Aim for 80–120 words. Ask for one decision, cite a measured comparison and say which risk still needs testing. Use a local result from another project to explain why it can wait. A decision to stop is legitimate. Say where you would redirect the effort.

The next four fields cover the strongest objection and a 90-day roadmap. The export places your pitch first, attaches the local evidence and keeps the full watchlist in a separate spreadsheet-ready file. Missing results stay visibly missing. A committee copy means you completed the research exercise. It gives no approval to deploy anything.

```python
# Fill all five fields. The unedited notebook writes a rehearsal copy only.
advice = {
    "One-minute CTO pitch": "",
    "Strongest objection and response": "",
    "Day 30 · evidence and owner": "",
    "Day 60 · prototype and comparison": "",
    "Day 90 · decision, cost ceiling and stop condition": "",
}
authored = all(value.strip() for value in advice.values())
pitch_words = len(advice["One-minute CTO pitch"].split())
print("Pitch words", pitch_words, "· rehearse aloud to check timing")
ready = authored and independent and checks_done
label = "committee" if ready else "rehearsal"
evidence = (
    f"{source} on 40 days starting on day {audit.get('start_day', 'unknown')}. "
    f"Net saving AED {audit['net_aed']:,} under simulated prices. "
    f"Daily interval AED {audit['lower_aed']} to {audit['upper_aed']}. "
    f"Worst shortage {audit['peak_lots']} lots against a limit of two. "
    f"Feed outage gain AED {audit['outage_gain_aed']:,}. "
    f"Hypothetical payback in operating days · {payback(daily)}. "
    "The comparison prices every gap even if backup is unavailable. "
    f"Unfunded after backup EUR {max(0, audit['peak_lots'] - 2) * 10_000:,}."
)
if "stale_gain_aed" in audit:
    evidence += (f" Replaying yesterday’s signal gave a net AED {audit['stale_gain_aed']:,} "
                 f"and {audit['stale_breaches']} days beyond backup capacity.")
sections = [f"# Technology investment · {label}", "Fictional bank exercise"]
if not ready:
    sections.append("Rehearsal only. Check your policy, first replay, decision and freshness tests, and five written fields.")
sections += [f"## {heading}\n\n{body.strip()}" for heading, body in advice.items() if body.strip()]
sections.append("## Funding replay\n\n" + evidence)
alternatives = [f"- **{name}** · {result_text}. Next test for {owner} · {trigger}."
                for name, priority, result_text, owner, trigger in watch[:3]]
sections.append("## Alternative investments\n\n" + "\n".join(alternatives))
PORTFOLIO.mkdir(exist_ok=True, parents=True)
brief = PORTFOLIO / f"{label}-brief.md"
brief.write_text("\n\n".join(sections) + "\n", encoding="utf-8")
with (PORTFOLIO / f"{label}-watchlist.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Opportunity", "Priority", "Evidence", "Owner", "Revisit when"])
    writer.writerows(watch)
print("Saved", brief.name, "and", f"{label}-watchlist.csv")
metrics = dict(evidence_days=40, observed_net_aed=audit["net_aed"], gates_passed=passes,
               original_policy_match=independent, pitch_words=pitch_words,
               authored_brief=authored, committee_ready=ready)
```

<details><summary>Compare a pitch using the worked examples</summary>
<p>Decline the forecasting contract and fund a fourteen-day test of an earlier warning file. The prototype saved a simulated AED 130 across forty days, yet left EUR 20,000 unfunded after backup. Even the hypothetical mean takes 924 days to recover setup. The evidence assistant is another candidate, but its slowest case took 19 minutes against an 18-minute limit. Ask Engineering to verify file timestamps and Operations to replay the same dates against the current rule. Stop if either the cash limit fails or the lower saving estimate is zero or worse.</p>
<p>These are the worked results. Check your own exported figures before presenting. If your policy differs, replace the numbers and reconsider the recommendation.</p>
</details>

<details><summary>“If the pilot fails, have we wasted the month?”</summary>
<p>The replay can rule out a purchase and expose a dependency on warning quality. Name which spending decision changed and which uncertainty remains. A failed test with no credible comparison or influence on a decision is much harder to justify.</p>
</details>

**Move on when** a colleague can reproduce your figures, explain why you rejected an alternative and state exactly what evidence would change your decision. Put the report away for a week. Then repeat the argument for another currency with a different cutoff and a smaller emergency line.

**Decision note.** Record the hardest objection you received or anticipate and the smallest experiment that would settle it. Your final outputs are in `portfolio/workshops/`.

**Mental model.** A recommendation connects a measured result to a specific commitment. State what the evidence can support today, who owns the next test and what result would make you change course.
