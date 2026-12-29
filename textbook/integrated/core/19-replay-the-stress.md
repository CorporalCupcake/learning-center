# Does your result survive an unseen month?

The committee wants to book real money using the table you proposed. You have forty new operating days. Before looking at them, tell a colleague what would count as a convincing failure. A useful research result may be a decision to stop.

Use the same deal as before. A missing lot costs AED 50, excess costs AED 10 per lot, and the proposed service costs AED 6 per day. Treasury can cover no more than two emergency lots on any day. There is a difference between earning money on average and being able to settle every obligation.

## Confirm the test before opening the data

A positive lower end of the paired 95% interval and a maximum shortage of two lots or less are both necessary for another trial. Neither permits production. Evaluate the incumbent on the same days. If it also fails, report a separate operational problem.

```python
from pilot import result, first_replay
from nostro import ledger, compare
from alerts import interval
from statistics import mean

saved = result(18).get("metrics", {})
flags = ("quiet", "warning", "missing")
policy = {f: saved[f+"_lots"] for f in flags} if saved else dict(quiet=0, warning=5, missing=3)
print("Recorded policy" if saved else "Worked example", policy)
print("Development gain in AED", saved.get("validation_gain_aed", 980))
```

The next cell records the first replay locally. Stop here if you still want to choose a policy. The marker helps you keep a research log. It cannot blind someone who has already read the simulation or answer. If you have already tuned on days 101–140, freeze your revised table before using the next untouched window starting at 141. Declare earlier attempts and keep their outcomes. Do not search across windows for a pass.

## Reproduce the release decision

Write the rule in `recommend` before inspecting the result. Use the lower bound, the largest uncovered amount and the published limits. A pass should return `True`. Test the exact boundary and a superficially profitable failure.

```python
def recommend(lower, peak):
    return None  # Replace with your Boolean rule.

checks = [(0, 2, False), (0.01, 2, True), (500, 3, False), (-1, 0, False)]
tested = all(recommend(lo, gap) is answer for lo, gap, answer in checks)
print("Decision rule", "checked" if tested else "still to complete")
```

Now open the independent window. Observations are paired within a day. The bootstrap resamples whole days with replacement, preserving the pairing. A period with weekly dependence would need a different uncertainty estimate, such as resampling blocks of consecutive days.

```python
start_day = 101
first = first_replay(policy, start_day)
print("First table evaluated", first)
print("Original comparison" if policy == first else "Sensitivity on a seen period")

fresh = ledger(start_day, start_day + 39)
def audit(days, table):
    rows = compare(days, table)
    wins = [r["gain"] for r in rows]
    lower, upper = interval(wins)
    peak = max(r["short"] for r in rows)
    return dict(net_aed=sum(wins), daily_aed=round(mean(wins), 2),
                lower_aed=lower, upper_aed=upper, peak_lots=peak,
                breaches=sum(r["short"] > 2 for r in rows))

report = audit(fresh, policy)
base_gap = max(r["actual"] - r["scheduled"] - 3 for r in fresh)
print("Challenger", report, "· incumbent peak shortage", base_gap)
print("Your decision", recommend(report["lower_aed"], report["peak_lots"]))
```

## Explain the failure mechanism

A change in the mix of signals is different from a change in what a signal predicts. Count both. For example, a quiet day can become more dangerous even if the frequency of the word “quiet” barely moves.

```python
for period in (ledger(1, 60), ledger(61, 100), fresh):
    quiet = [r for r in period if r["signal"] == "quiet"]
    big = [r for r in quiet if r["actual"] - r["scheduled"] > 2]
    print("Quiet days", len(quiet), "of", len(period), "· large surprises", len(big))
    if big:
        print("First surprise", big[0])
```

Investigate a new warning definition, a delayed feed or a genuine shift in settlement behaviour. These data alone cannot tell you which happened. Ask for source timestamps and change records. Name the person who would revert to the existing instruction if the signal became unreliable.

## Break the fallback

Suppose the feed disappears for the entire window. Keep actual requirements unchanged. Compare the fallback first with the proposed service fee and then without it. Why would waiving the fee fail to make an identical booking rule better than the incumbent?

```python
outage = [dict(row, signal="missing") for row in fresh]
fallback = audit(outage, policy)
free_gain = sum(r["gain"] for r in compare(outage, policy, overhead=0))
print("Outage with fees", fallback, "· without fees", free_gain)
metrics = dict(report, start_day=start_day, outage_gain_aed=fallback["net_aed"], incumbent_peak_lots=base_gap,
               original_table=first == policy, rule_checked=tested, **{k+"_lots": v for k,v in policy.items()})
```

<details><summary>Check the worked policy after your own replay</summary><p>The example 0, 5, 3 saves AED 130 in total. Its daily interval spans −10.75 to 15 AED. Its worst shortfall is four lots. Both gates fail. With the feed missing it books the same amount as the incumbent, loses AED 240 to fees and breaks even without the fee. The rule is <code>lower &gt; 0 and peak &lt;= 2</code>. A custom table can give a different result. Use its actual numbers.</p></details>

**Move on when** you can reproduce the comparison, identify what moved, reject an invalid shortcut and specify a fallback. Leave alternative-model tuning until you have another unseen sample.

**Decision note.** State your vote, both numerical gates, what the stress showed and which observation would change your vote. Distinguish a new test from reuse of this window.
