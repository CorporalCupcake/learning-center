The committee has one experimental budget and three decisions. Can the bank promise weekend payouts, should it replace the scheduling engine, and which customer-facing idea deserves further study? Choose the owner, comparator and stop condition for each. A proposal to run a study is different from approval to affect customers.

**Your commission.** Prepare a one-page recommendation with a reproducible appendix. A treasurer should be able to find the binding cash amount and time. An engineer must know which records, versions and latency measurements to reproduce. An independent validator should be able to challenge the population and the comparison. A senior sponsor should be able to decline, narrow or commission the work without having to decode a circuit diagram.

Before opening the implementation, write the sentence you expect to defend. Name a result that would reverse it. Then compare with the worked analysis. The [Basel risk data principles](https://www.bis.org/publ/bcbs239.htm) and [operational resilience principles](https://www.bis.org/bcbs/publ/d516.htm) give institutional context. The limits below are fictional governance choices. Confirm the actual entity, jurisdiction, scope and current rule with the responsible specialists.

@@
Reopening a file with the same name does not establish that the evidence is the same. Imagine someone silently changes the definition of a positive label while leaving the score unchanged. The measured recall can change, even though the ranking has not. We need a chain from source to decision.

Use the seven records in `portfolio` where present. `evidence` reports whether a record came from your run or the supplied worked examples. An example is legitimate for rehearsal. It cannot demonstrate that you reproduced that project. For every input store its origin and a digest of the result. Record also the source files used **now**. A digest identifies bytes for later comparison. It cannot establish who produced them, which file ran historically, or whether the calculation was correct.

```python
from desk import ROOT, RESOURCES, PORTFOLIO, PROJECTS, evidence, publish
from hashlib import sha256
from importlib.metadata import version
import json, platform
import numpy as np

records, provenance = {}, {}
for i in range(1, 8):
    source, record = evidence(i)
    records[i] = record["metrics"]
    provenance[source] = sha256((ROOT / source).read_bytes()).hexdigest()
    print(i, PROJECTS[i-1][3], "from", source)
    print(record["recommendation"])

sources = [*ROOT.glob("projects/0[1-8]-*.ipynb"), *RESOURCES.glob("data/*.csv"),
           RESOURCES/"quantum_lab.py", RESOURCES/"desk.py", RESOURCES/"projects.json"]
for path in sorted(sources):
    provenance[path.relative_to(ROOT).as_posix()] = sha256(path.read_bytes()).hexdigest()
software = {p: version(p) for p in ["numpy", "scipy", "scikit-learn", "torch", "qiskit", "matplotlib"]}
software["python"] = platform.python_version()
print("Current software", software)
```

Challenge the records. Could there be more problems found than payments reviewed? Can a detector return a probability outside the unit interval? Did a report call an unconditional success on a subset of days? Recompute selected results independently, including the payment ladder using a running sum on cash-only rows. If a check fails, freeze the report and reconcile the difference before acting.

```python
from desk import rows
from itertools import accumulate

cash, funding, review, price, solver, docs, offer = (records[i] for i in range(1,8))
cash_rows = [r for r in rows("settlement.csv") if r["available_as_cash"] == "yes"]
assert len({r["event_id"] for r in cash_rows}) == len(cash_rows)
def required(delayed):
    order = sorted(cash_rows, key=lambda r: "17:00" if delayed and r["event_id"]=="C01" else r["time"])
    balances = list(accumulate(int(r["amount_aed"]) for r in order))
    return max(0, -min(balances))
assert required(False) == cash["base_aed"] and required(True) == cash["late_aed"]
assert 0 <= review["hits"] <= min(review["positives"], review["reviewed"])
assert all(0 <= s["within"] <= 1 for s in price["estimates"].values())
assert docs["control_probes"] == [True, False, False, False]
assert offer["gain"][1] <= offer["gain"][0] <= offer["gain"][2]
print("Cross-checks passed. Inspect the assumptions in the originating projects.")
```

These checks can reject impossible values. They can accept a biased sample, a wrong unit copied consistently across files or a simulator with an incorrect economic objective. For a formal review, have an independent analyst reconstruct the result from immutable inputs and run altered cases before seeing the original conclusion. In the study on versioning, compare the effects of changing the model and the live input separately.

@@
Set the release conditions **before** examining the candidate's attractive average. Group conditions by consequence. A missing settlement line or unreconciled reserve deficit blocks the current offer. In the scheduling file, each day must return every payout by the inclusive ten-second deadline. For advisory tools, approvals and review authority must remain with named people. The contact study must use permitted, independently evaluated outreach. A positive model metric cannot compensate for an authority failure.

For the scheduler use a simple reliability bound. Even if a method passed all four independent representative days, how poor could its true daily success rate be? If it were $p$, four passes would occur with probability $p^4$. Solve $p^4=.05$ to obtain the one-sided exact 95% lower limit after four passes. To push that lower limit to .99 with zero failures, require $.05^{1/n}\ge.99$. Taking logs gives $n\ge\log(.05)/\log(.99)$. This assumes a fixed test size and independent Bernoulli trials with one success rate. Four historical days may share infrastructure and conditions, so this is a design illustration. Do not test repeatedly until a desired bound appears.

```python
import math
schedule = rows("schedules.csv")
limit = solver["deadline_s"]

def passing(method, cutoff):
    attempts = [r for r in schedule if r["method"] == method]
    assert sorted(int(r["day"]) for r in attempts) == [1,2,3,4]
    return sorted(int(r["day"]) for r in attempts
                  if not int(r["missed_payouts"]) and
                  sum(int(v) for k, v in r.items() if k.endswith("_s")) <= cutoff)

assert passing("hybrid", limit) == solver["hybrid_days"]
assert passing("GPU", limit) == solver["gpu_days"]
minimum_days = math.ceil(math.log(.05)/math.log(.99))
print("Lower limit after four passes", .05**.25, "all-pass days for 99%", minimum_days)
print("Eight-second stress", {m: passing(m,8) for m in ("GPU","MIP","hybrid")})
shortfall = max(0, cash["late_aed"] - cash["line_aed"])
gates = {"Delayed cash covered": shortfall == 0,
         "Issuer backing at marks": cash["issuer_gap_usd"] <= 0,
         "Hybrid schedule passes all four": len(solver["hybrid_days"]) == 4,
         "All seven local result files present": all(f"portfolio/{i:02}.json" in provenance
                                                       for i in range(1,8))}
print(gates)
```

A 95% lower limit near 47% after four perfect days makes a strong availability claim hard to defend. Even 299 perfect independent days would address only this one fixed success definition. Investigate correlated incidents, novel payment mixes, concentration, peak days and fallback contention. Plan a shadow exercise that cannot issue instructions, rehearsal of rollback with deliberate service unavailability and reconciled records of overrides. The [US model risk guidance](https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm) is jurisdiction-specific. The [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) is a voluntary resource. Neither establishes permission for this Gulf banking use.

Now challenge the economic argument. Suppose **only for sensitivity analysis** that a verified scheduler releases 500,000 units for eight hours on 200 days a year. At 5% simple annual funding cost and a 365-day year, one day is worth $500000\times.05\times8/(365\times24)$, about 22.83 units. The annual benefit is about 4,566 before implementation and operational costs. Assigning the entire released principal to profit would inflate the case drastically.

```python
import matplotlib.pyplot as plt

days = np.arange(0, 366)
annual_fee = 6000  # illustrative, same currency as the scheduling scenario
fig, ax = plt.subplots(figsize=(8, 3))
for rate in (.03, .05, .08):
    daily = 500_000 * rate * 8 / (365*24)
    ax.plot(days, days*daily-annual_fee, label=f"{rate:.0%} funding")
    print(f"{rate:.0%} · days to cover fee", math.ceil(annual_fee/daily))
ax.axhline(0, linestyle="--", color="black")
ax.set(xlabel="Days with verified eight-hour release", ylabel="Annual benefit less fee")
ax.legend()
plt.show()
```

Find each zero crossing. At 3% even a full year is insufficient. The slopes assume every counted day provides the same **incremental** benefit against the chosen incumbent. Savings observed only on successful days do not establish the number of such days. Include fallback, people, validation, integration and opportunity costs. Currency conversion would need a separate convention before adding any other project's value.

@@
Write the recommendation as a bounded decision. Preserve different denominators. Six reviews per day, a four-day scheduling pilot, 120 simulated price batches and a randomised customer file cannot be pooled into one adoption score. Use a decision table with one owner and a reopen condition per proposal. In a research paper, show how the sampling estimates vary. In an engineering handover, attach replay inputs and explicit fail-closed behaviour. For the committee, lead with the action and the loss it avoids.

The cell writes a worked brief and the current provenance record. It intentionally keeps the funding and backing checks separate. If a future run passes the toy gates, independent sign-off is still required. Compare your recommendation with this one and defend any disagreement.

```python
from IPython.display import Markdown, display

cash_action = "Hold" if shortfall or cash["issuer_gap_usd"] > 0 else "Refer for independent approval"
schedule_action = "Retain incumbent" if len(solver["hybrid_days"]) < 4 else "Extend shadow trial"
gain, lo, hi = offer["gain"]
proposal = ("Design a consented replication" if lo > 0 else "Resolve value uncertainty first")
status = "local result files" if gates["All seven local result files present"] else "includes example results"
brief = f"""# Weekend service · investment review

**{cash_action} the unconditional payout offer.** The 13:00 delay test leaves
AED {shortfall:,.0f} uncovered. Separately reconcile USD {cash['issuer_gap_usd']:,.0f}
of issuer claims. Treasury must demonstrate drawability and Operations must verify custody and redemption before reconsideration.

**{schedule_action}.** Hybrid met the complete deadline on {len(solver['hybrid_days'])}/4 days.
Engineering must validate all payouts, time the fallback and retain failed trials.
The four-path option reference was SAR {price['reference_sar']:.4f}.
Keep exact pricing for that case. A larger test needs matched accuracy and end-to-end cost.

**Protect the control boundary.** Model Risk should review the {review['hits']} detected
cases in {review['reviewed']} calls against {review['positives']} known positives.
The ridge funding plan was short on {funding['costs']['Ridge']['short_days']}/70 test days.
Keep an independent line check. Require source verification and human approval for drafts.
The weighted retrieval run returned an unsupported answer on {docs['search']['True'][1]} of seven probes.

**{proposal} for retention.** The simulated assignment policy earned an estimated
AED {gain:.2f} per eligible customer against no call, approximate 95% interval [{lo:.2f}, {hi:.2f}].
Customer Operations owns the design. Pre-register a primary comparison,
independent review, complaint limits and a stop on any unauthorised contact.

Evidence basis · {status}. All datasets are fictional. No live use is approved."""
PORTFOLIO.mkdir(exist_ok=True)
(PORTFOLIO/"brief.md").write_text(brief + "\n")
(PORTFOLIO/"replay.json").write_text(json.dumps(dict(files=provenance, software=software), indent=2))
display(Markdown(brief))
publish(8, dict(gates=gates, days=minimum_days), f"{cash_action} weekend offer. {schedule_action}. {proposal}.")
```

**Oral defence.** In 90 seconds brief the sponsor without using a model name. Then answer three challenges. Why did the bank reject a method that saved cash on matched days? Why did it decline to act automatically on the approval clause? What evidence could change the ranking of research projects?

<details><summary>Review panel notes</summary>A missed payout and a late answer remain failures. A retrieved clause describes the limits of authority and does not confer it. A new independently reproduced effect, credible failure bounds and measured incremental cost could change priority. Compare expected learning value with the cost of a reversible trial. State which decision remains blocked even if the experiment succeeds.</details>

**Independent transfer.** Replace the weekend promise with guaranteed same-day margin settlement in a second currency. Submit a dated cash ladder in each currency, explicit FX settlement and cutoff assumptions, a control owner, one counterexample to the proposed algorithm and an experiment that could falsify your recommendation. Revisit after a week using only the exported brief. Reopen the studies where you cannot reconstruct a reason.

**Portfolio standard.** Give yourself one point each for a reproducible number, a genuinely competing baseline, a tested failure, a quantified limitation and a decision with owner and reopening condition. A missing authority check or a hidden failed case requires revision whatever the total. You can now connect balance sheets, forecasts, sampling, physical models and governance in one defensible investigation. Live permissions, legal interpretation, demonstrated hardware performance and prospective customer benefit remain outside this evidence.
