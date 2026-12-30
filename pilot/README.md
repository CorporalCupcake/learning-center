# Ameen’s Learning Center

## Quantum computing · Six chapters

**Purpose** — understand what a quantum computation can reveal, compare ways of implementing it and decide whether a feasibility claim merits a test. Allow **130 minutes**. No banking or physics background is required.

Read in order. Every notebook includes saved results and runs independently. Each has one experiment, one optional change and a decision checkpoint. The last three use the same conflict graph so a proposed advantage can be traced back to its assumptions.

| Chapter | Time | What to decide |
|---|---:|---|
| [1 · Four choices](quantum-four-choices.ipynb) | 20 min | What does one oracle call buy? |
| [2 · Bell pairs](quantum-02-bell-pairs.ipynb) | 20 min | Would a shared coin explain the observations? |
| [3 · Algorithm families](quantum-03-algorithm-families.ipynb) | 25 min | Do we need a label, a probability or a phase? |
| [4 · Conflict graph](quantum-04-conflict-graph.ipynb) | 25 min | Can we compare two controls against an exact optimum? |
| [5 · Hardware and readout](quantum-05-hardware-readout.ipynb) | 20 min | Would more shots fix a disappointing result? |
| [6 · FAIR-X feasibility](quantum-06-feasibility.ipynb) | 20 min | Should we test, watch or stop? |

### Continuity and coverage

| Chapter | What it uses from earlier lessons | Concepts introduced or developed here |
|---|---|---|
| 1 | Four ordinary binary labels | Physical qubits, basis states, register and bit order, amplitudes, superposition, normalization, measurement, X/H/Z/CZ gates, coherent phase oracle, interference, Grover reflection and classical query counts. Optional glimpse of entanglement. |
| 2 | 1 · state vectors, H, signs and `q1 q0` | Pure state vs mixture, complex amplitudes, global vs relative phase, X/Y/Z axes and measurement bases, Bloch sphere, Y and rotations, tensor products, separability, CNOT vs CZ, Bell entanglement vs classical correlation and circuit reading. |
| 3 | 1 · reflection and queries. 2 · phase, basis change and controlled operations | Grover scaling and overshoot, reversible access, QFT, eigenstates and phase estimation, Monte Carlo vs amplitude estimation, Shor at recognition level, simulation, search, optimization and quantum ML evidence. |
| 4 | 1–2 · bit order, phase and rotations. 3 · sampling a candidate vs verifying it | Paths, maximum vs maximal independent sets, enumeration, feasibility, penalties, cost and driver Hamiltonians, one-layer QAOA, analog sweep, discretization, adiabatic evolution, annealing, universal gates, neutral atoms, Rydberg blockade and Pasqal context. Digital–analog controls vs classical–quantum tuning. |
| 5 | 1 · coherent oracle. 2 · tensor product and CNOT. 4 · eight probabilities from the 60-interval sweep | Superconducting circuits, ions, atoms and photonics. Compilation, native gates, layout, connectivity, SWAP routing, depth, coherence, noise, readout, shots, sampling uncertainty, suppression, mitigation, correction and logical resource costs. |
| 6 | 1 and 3 · oracle assumptions. 4 · path optimum and tuning. 5 · both shot batches and execution costs | Exact path baseline, general solvers and bounds, quality targets, Wilson intervals, input encoding, job costs, queue and repetition, reproducibility, scaling, vendor evidence and funding decision. |

### Run locally

Use **Restart Kernel and Run All Cells** in Jupyter. Tested with Python 3.12.16. Chapters 1–2 use Qiskit 2.6.3, 3 uses standard Python, 4 uses NumPy 2.5.5 and SciPy 1.18.1, 5 uses NumPy and 6 uses SciPy. No credentials, hardware access, external files or network calls are needed to run the examples. The optional references open online.

All quantum results are local simulations or calculations. The timing assumptions in Chapter 6 are fictional. The decision concerns that proposal only.

## Other tracks · introductory pilots only

These remain independent of quantum. ML also uses pandas 3.1.2 and Matplotlib 3.11.2 alongside NumPy. The other two use standard Python. The topics below describe future work.

### [Applied ML](ml-review-queue.ipynb) · 15 min

- **Data to production.** Define schemas and contracts, validate joins and trace lineage in batch and streaming pipelines. Prepare time-safe features, set baselines, compare models, evaluate and calibrate probabilities, then monitor drift and outcomes in production.
- **Causal inference.** Ask how much loss a review prevents. Define treatment effects, use directed acyclic graphs (DAGs) to expose confounding and selection bias, then design an A/B test. When randomization is unavailable, examine matching assumptions (overlap and no unmeasured confounding) and difference-in-differences (parallel trends). Estimate net value after review costs and customer friction.

### [Generative AI](genai-policy-evidence.ipynb) · 10 min

Build retrieval-augmented generation (RAG) through chunking, search and reranking. Compare prompts and models. Test tool use and agents with permission limits, security checks and human approval. Evaluate evidence, abstention, latency and cost, then monitor failures.

### [Blockchain & stablecoins](blockchain-transfer.ipynb) · 10 min

Compare networks and custody models. Trace issuance, reserves, redemption and peg stress. Contrast stablecoins, tokenized deposits and central bank digital currencies (CBDCs). Compare payments, settlement and reconciliation with existing rails, including liquidity, FX, total cost and operational, cyber and regulatory risks.

[Banking & Treasury](../courses/banking-treasury/index.html) is a separate reference.
