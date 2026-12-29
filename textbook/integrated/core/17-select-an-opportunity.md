# Which idea warrants a month of research?

Your bank has one month of engineering capacity. Three suppliers have offered demonstrations. No business unit has filed a request. You lead an emerging technology programme. Find a problem worth testing before deciding which technology, if any, deserves a pilot.

This project uses a new desk and a new dataset. You will select an opportunity today, build a challenger in Workshop 18, audit it in 19 and defend a recommendation in 20. The investigation can succeed even if the technology fails.

## Understand the desk before the proposal

Imagine a euro payment due at noon. Our bank keeps euros with a second bank that handles local payments for us. That bank is the **correspondent**. We call the balance we hold there our **nostro account**. An AED balance back home does not meet that obligation until the bank can arrange euro funding by the cutoff. Holding excess euros has a cost. A deficit may require an expensive last-minute transfer.

Suppose we need EUR 10,000 and the desk quotes AED 4.00 per euro for delivery tomorrow. The cost would be AED 40,000. If the rate rises to 4.05 before we agree a trade, the cost rises by 10,000 × 0.05 = AED 500. A rate agreed today for delivery on a future date is a **forward**. Locking that price for tomorrow still leaves today’s noon payment uncovered. Separate the exchange rate, the currency amount and the date the cash is usable.

The following fictional observations cover 100 operating days. Assume the costs have been expressed in AED using an agreed reporting rate. Nobody has demonstrated how much is actually avoidable.

| Desk observation | Proposed response | Easier comparison |
|---|---|---|
| Frequent overfunding plus occasional euro shortfalls | A learned reserve policy | Scheduled outflow plus a fixed buffer |
| Analysts reconcile inconsistent notices by hand | A tool-using assistant | A deterministic register comparison with referrals |
| A scheduler sometimes returns too late | Hybrid quantum search | A tuned conventional solver with the same time budget |

A technology lead should also propose something no vendor offered. Interview the correspondent about when the warning signal arrives. An earlier status file might solve more of the problem than a better model. Give that idea an owner and a cost before ruling it out.

## Test the size of the opportunity

Use the desk’s recorded penalty or workload as an upper bound on what can be recovered. A minute of reassigned capacity is valued at AED 3 in this example. The 100-day forward view assumes similar volumes. Assume the quoted costs include implementation and running costs for that horizon.

The desk spent AED 14,000 on funding penalties. Recovering 10% saves 1,400 before paying 3,000, leaving a loss of 1,600. At 45% it saves 6,300, leaving 3,300. To break even ask what share of 14,000 equals 3,000. Divide both sides by 14,000 to get 3,000 ÷ 14,000 ≈ 21.4%. These endpoints are scenarios we chose. They have no measured confidence level.

For the assistant, 1,400 minutes × AED 3 gives AED 4,200 of potential capacity. The cash benefit depends on what work changes. Show which overtime invoice shrinks or which extra cases the desk can actually take.

```python
# Observed loss or time value, proposed cost, plausible low/high recovery fractions
cases = {
    "Euro funding": (14_000, 3_000, 0.10, 0.45),
    "Evidence assistant": (1_400 * 3, 2_100, 0.20, 0.45),
    "Hybrid solver": (5_000, 7_000, 0.25, 0.90),
}

def screen(exposure, cost, low, high):
    return round(cost/exposure, 3), round(exposure*low-cost), round(exposure*high-cost)

for name, assumptions in cases.items():
    print(name, "break-even fraction, low and high net AED", screen(*assumptions))
```

The break-even fraction asks how much of the observed burden must disappear just to cover the proposed spend. More than 100% would require a new benefit or much lower cost. An interval crossing zero is an argument for a cheap experiment when the upside is material and the uncertainty is answerable.

**Try the unoffered idea.** Suppose the correspondent will deliver an earlier file for AED 1,600. What fraction of the funding cost would it need to eliminate? Test a range of your own. Decide whether your experiment needs a fourth comparator.

```python
early_file_cost = 1600
early_file = screen(14_000, early_file_cost, 0.05, 0.25)
print("Earlier file", early_file)
assert early_file[1] < early_file[2]
```

<details><summary>Check the comparison</summary><p>At AED 1,600 the file needs to eliminate roughly 11.4% of the observed burden. It could complement a forecast. Testing both together first would make it difficult to tell whether the data improvement alone was sufficient.</p></details>

## Build a technology watchlist from evidence

Treat each signal as a claim with a source, a boundary and a next test. Ask who produced the measurement, whether the comparison used the same task and what a desk operator could reproduce. A paper proposing a mechanism, an implementation guide, a supplier benchmark and your own measured pilot answer different questions.

Use one of these readings already indexed in the course when you can access it. The offline alternative is to use the experiment you ran in the named workshop.

| Signal to investigate | Source to inspect | Test in this bank |
|---|---|---|
| Better reserve estimates | [Rolling forecast evaluation](https://otexts.com/fpp3/tscv.html) or Workshop 02 | Freeze what was known before the euro cutoff and replay both policies |
| Evidence assistants | Workshop 12 paired trial | Compare against a fixed reconciliation rule including time spent checking sources |
| Fewer payoff estimates | [Quantum amplitude estimation](https://arxiv.org/abs/quant-ph/0005055) or Workshop 15 | Include state preparation, verification and accuracy costs on a priced contract |

A method paper on estimating payoffs cannot validate a supplier’s settlement scheduler. A transfer to a different problem needs its own evidence. Record one specific result you reproduced, a missing assumption and an event that would make you revisit a deferred technology.

## Decide whether the evidence travels

Two newsletters repeat a supplier’s claim of “40% fewer shortfalls”. Both cite the same ten-day demonstration. Count one experiment. If shortfalls fell from five to three, that is two fewer days, a 40% reduction relative to five. It says nothing about the **size** of the remaining gaps. Three gaps of four lots each could be worse than five gaps of one.

Turn the headline into an entry another analyst can check. Record the original document, version, page or table, comparison rule, dates, exclusions and who funded the test. Then ask what changed between their desk and ours.

| Evidence available | What it supports | Next test before spending more |
|---|---|---|
| Paper or simulation | A mechanism can work under stated assumptions | Reproduce one result and deliberately break an assumption |
| Prototype on historical data | It can process these recorded cases | Compare with an earlier file and a fixed buffer on untouched days |
| Live inputs with the desk still in charge | It can meet the clock under observed conditions | Rehearse an outage with Operations and agree who can stop it |

If a test cannot change the decision, postpone it. Even recovering 100% of the scheduler’s AED 5,000 burden cannot pay its AED 7,000 quote. A better runtime demo alone cannot close that gap.

## Write the experiment charter

The next three workshops investigate the euro funding proposal so you can compare your reasoning with a common case. You can still recommend a different priority. Distinguish the historical opportunity estimate above from the new replay sample. The replay will compare bookings on recorded days under an explicit penalty model.

Before opening the next notebook, commit to a baseline, unit of comparison and rejection rule. Do not use account balances observed after booking. Operations can cover an emergency shortfall of at most two lots of EUR 10,000 each. The proposed method must show a positive lower estimate of net savings and stay within that backup limit. Decide what a missing warning should trigger.

```python
funding = screen(*cases["Euro funding"])
metrics = dict(break_even_fraction=funding[0], downside_aed=funding[1],
               upside_aed=funding[2], early_file_break_even=early_file[0],
               emergency_limit_lots=2)
```

<details><summary>“The proposal could save AED 6,300. Should I put that in the budget?”</summary>
<p>That is the gross upside at an assumed 45% recovery. The original quote leaves 3,300 net in that scenario. A 10% recovery loses 1,600. Test whether the improvement is real, early enough and large enough before promising savings.</p>
</details>

**Move on when** you can give the desk a problem, a non-model alternative, a credible mechanism and one measurable reason to abandon the pilot. Defer surveying additional suppliers until an unresolved question justifies it.

**Decision note.** Write four sentences covering the opportunity, your evidence source, the strongest comparator, and a threshold and owner for stopping. This becomes the opening of your research brief.

**Mental model.** Work backwards from a costly decision to the information that could change it. A technology earns a test when its proposed mechanism, plausible upside and unresolved question fit that decision.
