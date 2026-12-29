# Coverage and validation report

[Five core projects](../../00-start.ipynb) · [Library guide](../README.md) · [Search the library](../00-start.ipynb)

The first five short projects give a working introduction. The eight extended projects and 68 studies supply the full coverage below. Paths in the lesson, topic and comparison tables start in `library/`. The [execution log](execution.csv) and [manifest](manifest.json) use the top-level course folder.

| Core project | Where to look for the full treatment |
|---|---|
| [Fund the weekend](../../01-fund-the-weekend.ipynb) | Extended project 1 on the ledger, settlement, liquidity and issuer risk |
| [Test the queue](../../02-test-the-queue.ipynb) | Projects 3 and 7 on model evaluation, quantum classifiers and intervention effects |
| [Test a read-only agent](../../03-test-a-read-only-agent.ipynb) | Project 6 on learning representations, retrieval, permissions and unsupported claims |
| [Test quantum scheduling](../../04-test-quantum-scheduling.ipynb) | Projects 3, 4 and 5 on measurement, amplification, constrained optimisation and solver costs |
| [Price the funding risk](../../05-price-the-funding-risk.ipynb) | Projects 2, 4 and 8 on forecasting, credit risk, pricing and investment review |

This course follows the published Learning Center sequences at source revision `54420bd`. It treats those three courses as the required floor. A case remains a full teaching sequence inside a companion notebook, including its worked reasoning and changed-condition questions. The full source comparison covers the study material. A first pass through the five short projects covers a selection of the most useful mechanisms.

## What maps where

| Source | Units | Lessons | First destination | Lesson-level record |
|---|---:|---:|---|---|
| Banking & Treasury | 11 | 62 | [B001, accounts](../studies/01-weekend-payments/01-cash-ladder-reconciliation.ipynb#B001) | B001–B062 |
| AI & Machine Learning | 12 | 203 | [A001, decision and data](../studies/01-weekend-payments/01-cash-ladder-reconciliation.ipynb#A001) | A001–A203 |
| Quantum Computing & Quantum AI | 12 | 85 | [Q001, physical preparations](../studies/03-payment-review/23-quantum-states-and-measurement.ipynb#Q001) | Q001–Q085 |

- [Unit inventory](units.csv) gives each unit's purpose. [Lesson map](lessons.csv) records the published path and digest, original question, learning goals, headings, reasoning, transfer prompt, project stage and specific study location. Source paths refer to the Learning Center repository. Each lesson has one primary home.
- [Topic map](topics.csv) preserves 1,093 AI topic identifiers plus 84 indexed objectives now taught inside Banking. The other 65 of the original 1,242 manuscript identifiers now point exclusively to the independent Project Management course, outside these three published sequences. Redirects and obsolete bookmarks are not extra lessons.
- [Comparison by lesson](coverage-audit.csv) checks actual explanatory text at the destination, including 35,345 paragraphs, subheadings, table rows, list items, solution summaries, reasoning alternatives, code samples, figure captions and diagram labels. It normalises markup, punctuation, formula delimiters and documented edits. Each row records unmatched blocks and the need for independent subject review. Presence is evidence against accidental omission. It cannot certify a claim's truth or the quality of its teaching.
- [Implementation record](manifest.json) lists all projects, milestones, dependencies and studies. [Execution results](execution.csv) records each notebook's file digest, cell count, plots and outcome. The distributed notebooks have empty output cells so learners can make a prediction first. The [worked committee brief](../resources/examples/brief.md) and the seven underlying records were produced by actual runs.

## Integration decisions

| Decision and study range | Why the subjects meet | Important limit or revisit |
|---|---|---|
| 1 · Cash, 01–07 | Double entry and payment finality determine the unit to count. Joins, retries and as-of versions can change that count. | Keep financing and backing separate. Revisit the same three spreadsheet cases in [study 68](../studies/08-investment-committee/68-evaluating-technology-investments.ipynb#sheets). |
| 2 · Funding, 08–17 | The first ladder defines the draw target. Credit scenarios determine whether a profitable bridge can still be risky. The statistical loss follows from the costs of shortage and excess. | A stress amount and a conditional quantile answer different questions. Compare confirmed and late labels again at stage 3.1. |
| 3 · Review, 18–30 | Probabilities learned from labels and probabilities estimated from repeated physical preparations both influence a fixed queue. They have different sources of uncertainty. | Test ranking, calibration, measurement variation and label selection separately. Return to causal effects in stage 7.1. |
| 4 · Pricing, 31–37 | Replication supplies an exact control for both path sampling and amplitude estimation. The phase and evolution studies establish why controls and cleanup matter. | Keep physical and pricing distributions distinct. Test correlated losses before inferring a capital requirement. |
| 5 · Collateral, 38–42 | Legal feasibility defines the target for enumeration, mixed-integer programming, gates and neutral-atom controls. | The simulated pulse and the solver timing file are different experiments. Revisit failed schedules at stage 8.2. |
| 6 · Documents, 43–55 | Signal processing, training, retrieval and language evaluation address different failure points in a credit decision. | Specialist architecture, alignment and scaling studies retain their own examples. Access and authority return in stage 8.2. |
| 7 · Outreach, 56–59 | Discounted customer margin changes which experimentally estimated effects justify a scarce call. | Ranking does not identify a causal effect. Revisit weighted evidence and privacy in the investment paper. |
| 8 · Committee, 60–68 | Reproduction, monitoring, resilience, communications and independent oversight determine what the earlier results can support. | The handoff is a simulated research decision. It does not authorise deployment. |

The source has 414 tables, 347 figures, 277 SVG elements and 98 preformatted blocks. These categories overlap. The course carries 274 static SVG files and the other three original SVG elements inside live controls. The 42 local experiments comprise 17 AI examples, four banking labs and 21 quantum labs. Buttons for saved site progress, website navigation and draft text boxes have been replaced by notebook navigation, local evidence notes and self-comparison. The original reasoning choices, exercises and worked answers remain. The opening Oak and Pine listing comparison is developed in A001. Three independent CSV cases, the state-vector simulator and the four-function Qiskit example travel with the course. No original course is required at runtime.

## Corrections and checks

- **A019 and A027** now distinguish zero vectors from perpendicular nonzero vectors, remove an unsupported universal embedding range and require a usable gradient or estimate. A measurable objective alone can be flat or discontinuous. The project checks a derivative numerically. A rising validation loss also calls for investigating noise before concluding memorisation.
- **A045 and A048** show dollar amounts as prices and keep the classifier explanation together in one paragraph. The confusion matrix description now matches all four counts printed in the diagram. The example distinguishes the two errors from the metrics and explains how F1 combines precision and recall.
- **A086, A143, A164, A187, B061 and B062** restore multiplication signs that had been interpreted as italic formatting in the source.
- **A190** separates the [European Commission's implementation dates](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai) by category. B036, B060, B061, Q058, Q066 and Q080 identify the scope limits of regulatory and hardware snapshots. Consult current official material and determine the applicable entity before using a date or control. The [SAMA cloud provision](https://rulebook.sama.gov.sa/en/343-cloud-computing-0) and [operational resilience circular](https://rulebook.sama.gov.sa/en/enhancement-operational-resilience-address-quantum-computing-risks) concern specific institutional obligations. The [US supervisory letter](https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm) is a separate source.
- **Q058 and Q064** use a [digital-analog computation paper](https://arxiv.org/abs/1812.03637) in place of an unavailable tutorial. Q058 removes an unconfirmed catalogue date. Q083 points to the [Basel Committee economic capital report](https://www.bis.org/publications/200903-practices-range-practices-and-issues-economic-capital-frameworks). Q082 labels the accessible author preprint. The register retains replaced destinations.
- **Implementation checks** include duplicate and conflict handling, equal closing cash with unequal peak draws, reserve-payment invariance, scenario calculations, chronological model splits, numerical gradients, exact state probabilities, normalisation, replicate pricing, independent feasibility tests, step-size refinement, wrong-version documents, false approvals, bounded contact capacity and a separate capstone reconstruction. Five source fragments now have small executable fixtures. SQL and pseudocode excerpts are marked for reading. SQL execution is demonstrated separately with an in-memory database.
- **Rendering and reproducibility** checks validate notebook format, relative links, map anchors, local images, TeX syntax, software imports, actual kernel execution, standalone simulation programs, control initialisation and changes in a simulated DOM. Progress is tested with blank and saved notes. Capstone execution covers both learner files and the labelled sample fallback. The archive excludes local learner files. Frontend-specific styling, browser interaction, notebook scrolling and screen-reader behaviour have not been exhaustively tested.

## Remaining verification limits

The [reference register](references.csv) distinguishes retrieved pages, superseded URLs, a bibliographic record and entries needing review. Responses and titles were checked for availability, with closer checks on core APIs, standards and the central experiments. A page response is not a claim-by-claim verification. Six original destinations could not be retrieved directly, covering BentoML, one IEEE pilot, two Saudi data-protection resources and two UAE legal or supervisory sources. A PubMed record was identifiable through search only. No essential exercise needs any of these downloads.

Independent subject-matter review of the full inherited corpus remains outstanding. In particular, do not treat software examples, studies of vendor results or cross-jurisdictional material as independently certified. Numerical results describe the packaged inputs, seeds and versions. There is no real customer study, external service call in the projects, physical quantum run, production validation or demonstrated commercial or computational advantage.
