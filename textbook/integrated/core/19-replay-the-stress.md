# Can you defend the result when the data feed breaks?

A supplier wants the desk to use its prototype. Operations asks what happens when a warning arrives late. First evaluate the frozen policy on forty new operating days. Then change only the feed and see how much of the result depends on timely data.

Use the same deal as before. A missing lot costs AED 50, excess costs AED 10 per lot, and the proposed service costs AED 6 per day. Treasury can cover no more than two emergency lots on any day. There is a difference between earning money on average and being able to settle every obligation.

## Confirm the test before opening the data

A positive lower end of the paired 95% interval and a maximum shortage of two lots or less are both necessary for another trial. Neither permits production. Evaluate the incumbent on the same days. If it also fails, report a separate operational problem.

Imagine that, after accounting for uncertainty, the lower estimate of daily savings is AED 5. On one day the policy is short three lots. Two emergency lots cover EUR 20,000 and the last EUR 10,000 has no identified source. Reverse the example. Every payment fits, but the lower estimate is exactly zero. You have shown feasibility on those days without establishing positive savings. Both cases must stop.

<pre>Can every gap be covered by at most two emergency lots?
├─ No   → Stop. Identify which obligation lacks funding.
└─ Yes  → Is the lower estimate of average daily saving above zero?
          ├─ No   → Stop. The value case is still open.
          └─ Yes  → Consider a monitored trial with the desk still in charge.</pre>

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

The cell beginning with `start_day` records the first replay locally. Stop here if you still want to choose a policy. The marker helps you keep a research log. It cannot blind someone who has already read the simulation or answer. If you have already tuned on days 101–140, freeze your revised table before using the next untouched window starting at 141. Declare earlier attempts and keep their outcomes. Do not search across windows for a pass.

## Reproduce the release decision

Write the rule in `recommend` before inspecting the result. Use the lower bound, the largest uncovered amount and the published limits. A pass should return `True`. Test the exact boundary and a superficially profitable failure.

```python
def recommend(lower, peak):
    return None  # Replace with your Boolean rule.

checks = [(0, 2, False), (0.01, 2, True), (500, 3, False), (-1, 0, False)]
tested = all(recommend(lo, gap) is answer for lo, gap, answer in checks)
for lo, gap, expected in checks:
    if recommend(lo, gap) is not expected:
        print("Revisit daily lower bound", lo, "and gap", gap, "· expected", expected)
```

Use a matched comparison as in Workshop 12. If the desk pays AED 50 and the challenger pays AED 16 on the same day, the paired saving is AED 34. Resample whole days together. The shared helper takes 1,000 resamples to estimate a 95% interval for average daily savings. This interval cannot tell us the worst loss on one day or how an outage changes outcomes.

Now open the independent window. These simulated days are independent within each period. A period with weekly dependence would need a different uncertainty estimate, such as resampling blocks of consecutive days.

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
base_gap = max(0, max(r["actual"] - r["scheduled"] - 3 for r in fresh))
print("Challenger", report, "· incumbent peak shortage", base_gap)
print("Your decision", recommend(report["lower_aed"], report["peak_lots"]))
```

## Investigate what changed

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

## Reconstruct the worst obligation

Start from the day, then read across both bookings. How much cash would still be missing after using the entire emergency line? Change the policy only after recording this result.

```python
worst = max(compare(fresh, policy), key=lambda r: r["short"])
event = next(r for r in fresh if r["day"] == worst["day"])
uncovered = 10_000 * max(0, worst["short"] - 2)
print(event)
print("Desk booked", event["scheduled"] + 3, "· proposal booked", worst["booked"])
print("EUR still unfunded", uncovered, "· simulated gain AED", worst["gain"])
```

<details><summary>Trace the worked table on day 137 after your replay</summary>
<p>The signal said quiet. Five lots were scheduled and nine were needed. The desk booked eight and could borrow the missing one. The challenger booked five, needed four more and could borrow only two. That leaves EUR 20,000 unfunded. Its hypothetical cost is 4 × 50 + 6 = AED 206 against the desk’s 50. The day scores 50 − 206 = −156. The actual cost of failing to settle is unknown.</p>
</details>

## Compare a missing signal with a stale one

Suppose the feed disappears for the entire window. Keep actual requirements unchanged. Compare the fallback first with the proposed service fee and then without it. Why would waiving the fee fail to make an identical booking rule better than the incumbent?

```python
outage = [dict(row, signal="missing") for row in fresh]
fallback = audit(outage, policy)
free_gain = sum(r["gain"] for r in compare(outage, policy, overhead=0))
print("Outage with fees", fallback, "· without fees", free_gain)
```

Now the feed looks healthy. The job finished successfully, but a cache returned yesterday’s file. A visible warning from yesterday can be more dangerous than a clearly missing value because the model acts on it. For this test we have no prior file on the first day, so mark it missing. After that, pass the previous day’s signal while holding today’s scheduled and actual amounts fixed.

```python
stale_days = [dict(row, signal=fresh[i-1]["signal"] if i else "missing")
              for i, row in enumerate(fresh)]
stale = audit(stale_days, policy)
for label, result_row in [("Original", report), ("Outage", fallback), ("Yesterday", stale)]:
    print(label, "· AED", result_row["net_aed"], "· gaps over capacity", result_row["breaches"])
```

**Your turn.** Repair the input boundary, leaving the learned table unchanged. In `usable_signal` keep only a signal stamped for the current booking day. Treat an old, future or absent timestamp as `"missing"`. The tests include today’s genuine “quiet” signal. A rule that ignores every file would discard useful information.

```python
def usable_signal(signal, file_day, booking_day):
    return signal  # Replace this line to check the file date.

tests = [("quiet", 10, 10, "quiet"), ("warning", 9, 10, "missing"),
         ("quiet", 11, 10, "missing"), ("warning", None, 10, "missing")]
failed = [case for case in tests if usable_signal(*case[:3]) != case[3]]
print("Signal, file day, booking day, expected", failed or "all checks passed")

guarded = [dict(row, signal=usable_signal(row["signal"], row["day"]-1, row["day"]))
           for row in stale_days]
protected = audit(guarded, policy)
print("Stale inputs now reproduce the declared fallback", protected == fallback)
metrics = dict(report, unfunded_eur=uncovered, start_day=start_day,
               outage_gain_aed=fallback["net_aed"], incumbent_peak_lots=base_gap,
               stale_gain_aed=stale["net_aed"], stale_breaches=stale["breaches"],
               freshness_checked=not failed and protected == fallback,
               original_table=first == policy, rule_checked=tested,
               **{k+"_lots": v for k,v in policy.items()})
```

<details><summary>Check the repair and its limit</summary>
<p>Try <code>return signal if file_day == booking_day else "missing"</code>. On the worked policy, yesterday’s data loses AED 620 and breaches capacity on four days. With the check, the service follows the missing-data rule, which loses the daily fee but covers every gap in this window. This repair assumes trustworthy file dates. Verify source timestamps and delivery cutoffs before relying on it. A valid timestamp cannot repair a bad prediction when today’s source mistakenly reports a quiet day.</p>
</details>

<details><summary>Check the worked policy after your own replay</summary><p>The example 0, 5, 3 scores a hypothetical AED 130 gain in total. Its daily interval spans −10.75 to 15 AED. Its worst shortfall is four lots. Both gates fail. With the feed missing it books the same amount as the incumbent, loses AED 240 to fees and breaks even without the fee. The rule is <code>lower &gt; 0 and peak &lt;= 2</code>. A custom table can give a different result. Use its actual numbers.</p></details>

<details><summary>“We fixed the quiet-day rule and reran the same days. Is that independent evidence?”</summary>
<p>You have a useful replay showing whether the fix handles the known failure. The bad day helped you design it. Record the change and test the frozen version on unused days to measure how well it travels.</p>
</details>

**Move on when** you can explain the difference between silent stale data and an explicit outage, test the response and state the deployment decision. Leave alternative-model tuning until you have another unseen sample.

**Decision note.** State your vote, both numerical gates, what the stress showed and which observation would change your vote. Distinguish a new test from reuse of this window.

**Mental model.** Pair the costs on each day to judge value, then inspect the largest gap to judge feasibility. A favourable average cannot supply missing cash.
