// Original topic identifiers are stable so bookmarks and completion history survive reordering.
window.CATALOG = [
  {file: "f1-vectors-matrices-geometry.html", module: "F1", title: "Vectors and Matrices: Lists of Numbers as Arrows", codes: ["F1.1"], label: "F1.1", minutes: 4},
  {file: "f1-gradients-optimisation.html", module: "F1", title: "Gradient Descent: How Models Learn", codes: ["F1.2"], label: "F1.2", minutes: 6},
  {file: "f1-probability-bayes-distributions.html", module: "F1", title: "Probability, Base Rates and Distributions", codes: ["F1.3"], label: "F1.3", minutes: 5},
  {file: "f1-likelihood-entropy.html", module: "F1", title: "Likelihood and Entropy: The Maths Behind Training", codes: ["F1.4"], label: "F1.4", minutes: 5},
  {file: "f2-uncertainty-intervals-bootstrap.html", module: "F2", title: "Standard Error and Confidence Intervals: How Wrong Might This Number Be?", codes: ["F2.1"], label: "F2.1", minutes: 6},
  {file: "f2-tests-pvalues-power.html", module: "F2", title: "Hypothesis Tests, P-values and Power", codes: ["F2.2"], label: "F2.2", minutes: 5},
  {file: "f2-confounding-simpson-selection.html", module: "F2", title: "Confounding, Simpson's Paradox and Selection Bias", codes: ["F2.3"], label: "F2.3", minutes: 5},
  {file: "f3-experiments-and-writeups.html", module: "F2", title: "A/B Tests and Experiments", codes: ["F2.4"], label: "F2.4", minutes: 4},
  {file: "f3-eda-quality-visualisation.html", module: "F3", title: "Exploring Data, Checking Quality and Honest Charts", codes: ["F3.1"], label: "F3.1", minutes: 5},
  {file: "f3-sql-thinking.html", module: "F3", title: "SQL Thinking: Joins, Windows and Aggregation", codes: ["F3.2"], label: "F3.2", minutes: 5},
  {file: "f3-feature-engineering.html", module: "F3", title: "Feature Engineering", codes: ["F3.3"], label: "F3.3", minutes: 5},
  {file: "f3-leakage-point-in-time.html", module: "F3", title: "Data Leakage: When the Model Sees the Future", codes: ["F3.4"], label: "F3.4", minutes: 5},
  {file: "f11-numpy-arrays-broadcasting-and-vectorisation.html", module: "F3", title: "Python Data Tools: NumPy, pandas, Dates and Plotting", codes: ["F3.5"], label: "F3.5", minutes: 5},
  {file: "f10-reading-python-fluently.html", module: "F3", title: "Reading, Testing and Structuring Code", codes: ["F3.6"], label: "F3.6", minutes: 5},
  {file: "f2-regression-glms.html", module: "ML1", title: "Regression: Linear, Logistic and GLMs", codes: ["ML1.1"], label: "ML1.1", minutes: 6},
  {file: "f4-decision-trees-random-forests-and.html", module: "ML1", title: "Decision Trees, Random Forests and Boosting", codes: ["ML1.2"], label: "ML1.2", minutes: 7},
  {file: "f4-bias-variance-and-generalisation.html", module: "ML1", title: "Bias, Variance and Overfitting", codes: ["ML1.3"], label: "ML1.3", minutes: 6},
  {file: "f4-hyperparameter-tuning-grid-random-and.html", module: "ML1", title: "Other Classic Models and Tuning Them", codes: ["ML1.4"], label: "ML1.4", minutes: 5},
  {file: "f4-cross-validation-including-temporal-splits.html", module: "ML2", title: "Cross-Validation and Time Splits", codes: ["ML2.1"], label: "ML2.1", minutes: 6},
  {file: "f3-imbalanced-data.html", module: "ML2", title: "Imbalanced Data: When What You Want Is Rare", codes: ["ML2.2"], label: "ML2.2", minutes: 5},
  {file: "f7-precision-recall-thresholds-calibration.html", module: "ML2", title: "Precision, Recall, Thresholds and Calibration", codes: ["ML2.3"], label: "ML2.3", minutes: 7},
  {file: "f7-forecast-and-regression-metrics-mae.html", module: "ML2", title: "Scoring Numbers and Rankings: MAE, RMSE, MAPE and NDCG", codes: ["ML2.4"], label: "ML2.4", minutes: 7},
  {file: "f4-anomaly-detection-isolation-forests-autoencoders.html", module: "ML3", title: "Clustering, Anomaly Detection and Dimensionality Reduction", codes: ["ML3.1"], label: "ML3.1", minutes: 7},
  {file: "f8-global-versus-local-explanations.html", module: "ML4", title: "Explaining a Model: Feature Importance and SHAP", codes: ["ML4.1"], label: "ML4.1", minutes: 6},
  {file: "f8-partial-dependence-and-ice-plots.html", module: "ML4", title: "Partial Dependence and Counterfactuals: What Would Change the Answer?", codes: ["ML4.2"], label: "ML4.2", minutes: 6},
  {file: "f2-survival-analysis.html", module: "ML5", title: "Survival Analysis: Modelling Time Until Something Happens", codes: ["ML5.1"], label: "ML5.1", minutes: 6},
  {file: "f9-causal-inference.html", module: "ML5", title: "Causal Inference: Did It Actually Work?", codes: ["ML5.2"], label: "ML5.2", minutes: 7},
  {file: "f9-recommender-systems-and-ranking.html", module: "ML5", title: "Recommender Systems and Ranking", codes: ["ML5.3"], label: "ML5.3", minutes: 6},
  {file: "f9-bandits-and-reinforcement-learning.html", module: "ML5", title: "Bandits and Reinforcement Learning", codes: ["ML5.4"], label: "ML5.4", minutes: 7},
  // FO-START
  {file: "fo1-forecasting-baselines-seasonality.html", module: "FO1", title: "Forecasting Basics: Baselines, Trend and Seasonality", codes: ["FO1.1"], label: "FO1.1", minutes: 8},
  {file: "fo1-exponential-smoothing-arima.html", module: "FO1", title: "Exponential Smoothing and ARIMA", codes: ["FO1.2"], label: "FO1.2", minutes: 8},
  {file: "fo1-ml-forecasting.html", module: "FO1", title: "Forecasting with Machine Learning: Lags, Calendars and Holidays", codes: ["FO1.3"], label: "FO1.3", minutes: 8},
  {file: "fo1-hierarchical-forecasting.html", module: "FO1", title: "Many Series at Once: Hierarchies and Reconciliation", codes: ["FO1.4"], label: "FO1.4", minutes: 8},
  {file: "fo1-intervals-scenarios-backtesting.html", module: "FO1", title: "Forecast Ranges, Scenarios and Backtesting", codes: ["FO1.5"], label: "FO1.5", minutes: 9},
  {file: "fo1-forecasting-in-practice.html", module: "FO1", title: "Forecasting Demand Throughout the Day", codes: ["FO1.6"], label: "FO1.6", minutes: 9},
  {file: "fo2-what-optimisation-is.html", module: "FO2", title: "What Optimisation Is: Goals, Decisions and Constraints", codes: ["FO2.1"], label: "FO2.1", minutes: 7},
  {file: "fo2-linear-programming.html", module: "FO2", title: "Linear Programming: Getting the Most From Limited Resources", codes: ["FO2.2"], label: "FO2.2", minutes: 8},
  {file: "fo2-integer-programming-scheduling.html", module: "FO2", title: "Integer Programming: Yes-or-No Decisions, Scheduling and Rostering", codes: ["FO2.3"], label: "FO2.3", minutes: 7},
  {file: "fo2-queues-and-staffing.html", module: "FO2", title: "Queues and Staffing: How Many People Do You Need?", codes: ["FO2.4"], label: "FO2.4", minutes: 7},
  {file: "fo2-simulation-monte-carlo.html", module: "FO2", title: "Simulation and Monte Carlo: Planning When the Future Is Uncertain", codes: ["FO2.5"], label: "FO2.5", minutes: 8},
  {file: "fo2-prediction-to-decision.html", module: "FO2", title: "From Prediction to Decision: Optimising Under Uncertainty", codes: ["FO2.6"], label: "FO2.6", minutes: 7},
  // FO-END
  {file: "f5-neurons-layers-and-backpropagation.html", module: "DL1", title: "Neural Networks and Backpropagation", codes: ["DL1.1"], label: "DL1.1", minutes: 7},
  {file: "f6-loss-functions-and-what-they.html", module: "DL1", title: "Loss Functions: What Training Optimises", codes: ["DL1.2"], label: "DL1.2", minutes: 7},
  {file: "f6-overfitting-dropout-and-data-augmentation.html", module: "DL1", title: "Regularising Neural Networks: Dropout, Augmentation and Loss Curves", codes: ["DL1.3"], label: "DL1.3", minutes: 6},
  {file: "f5-convolutions.html", module: "DL1", title: "CNNs and RNNs: Patterns in Images and Sequences", codes: ["DL1.4"], label: "DL1.4", minutes: 7},
  {file: "f5-attention.html", module: "DL1", title: "Embeddings and Attention", codes: ["DL1.5"], label: "DL1.5", minutes: 6},
  {file: "f5-self-supervised-and-contrastive-learning.html", module: "DL1", title: "Self-Supervised and Contrastive Learning", codes: ["DL1.6"], label: "DL1.6", minutes: 6},
  {file: "m1-tokenisation.html", module: "DL2", title: "Tokens and the Transformer: How an LLM Reads and Writes", codes: ["DL2.1"], label: "DL2.1", minutes: 7},
  {file: "m1-pretraining-then-post-training.html", module: "DL2", title: "Pretraining and Post-Training: From Text Predictor to Assistant", codes: ["DL2.2"], label: "DL2.2", minutes: 7},
  {file: "m1-context-windows-and-the-kv.html", module: "DL2", title: "Context Windows, Hallucination and Model Types", codes: ["DL2.3"], label: "DL2.3", minutes: 7},
  {file: "m2-prompting-and-context-engineering.html", module: "DL3", title: "Prompting and Context Engineering", codes: ["DL3.1"], label: "DL3.1", minutes: 7},
  {file: "m2-prompting-versus-rag-versus-fine.html", module: "DL3", title: "Prompting, RAG or Fine-Tuning?", codes: ["DL3.2"], label: "DL3.2", minutes: 7},
  {file: "m2-model-choice-cost-and-latency.html", module: "DL3", title: "Choosing a Model: Quality, Cost and Speed", codes: ["DL3.3"], label: "DL3.3", minutes: 7},
  {file: "a5-reasoning-models-and-test-time.html", module: "DL3", title: "Reasoning Models and Running Models Yourself", codes: ["DL3.4"], label: "DL3.4", minutes: 6},
  {file: "m3-keyword-search-and-bm25.html", module: "S1", title: "Keyword and Semantic Search", codes: ["S1.1"], label: "S1.1", minutes: 7},
  {file: "m3-chunking-strategies.html", module: "S1", title: "Chunking and Vector Search", codes: ["S1.2"], label: "S1.2", minutes: 7},
  {file: "m3-hybrid-search-and-reciprocal-rank.html", module: "S1", title: "Hybrid Search and Reranking", codes: ["S1.3"], label: "S1.3", minutes: 6},
  {file: "m3-query-rewriting-hyde-and-multi.html", module: "S1", title: "Query Rewriting and Permission-Aware Retrieval", codes: ["S1.4"], label: "S1.4", minutes: 6},
  {file: "m3-parsing-messy-pdfs-and-scans.html", module: "S1", title: "Messy Documents: Parsing PDFs, Searching Page Images and Fixing RAG", codes: ["S1.5"], label: "S1.5", minutes: 8},
  {file: "a6-agentic-rag.html", module: "S1", title: "Agentic RAG and GraphRAG", codes: ["S1.6"], label: "S1.6", minutes: 5},
  {file: "m4-the-agent-loop-reason-act.html", module: "S2", title: "The Agent Loop and Tools", codes: ["S2.1"], label: "S2.1", minutes: 6},
  {file: "m4-memory-short-term-long-term.html", module: "S2", title: "Agent Memory and Planning", codes: ["S2.2"], label: "S2.2", minutes: 7},
  {file: "m4-guardrails-and-approval-gates.html", module: "S2", title: "Guardrails, Approval Gates and Simple Agent Designs", codes: ["S2.3"], label: "S2.3", minutes: 6},
  {file: "a2-mcp-and-a2a.html", module: "S2", title: "MCP, A2A and Computer-Use Agents", codes: ["S2.4"], label: "S2.4", minutes: 7},
  {file: "a2-long-running-agents.html", module: "S2", title: "Long-Running Agents and Autonomy Levels", codes: ["S2.5"], label: "S2.5", minutes: 6},
  {file: "m5-reference-based-metrics-bleu-rouge.html", module: "S3", title: "Grading Generated Text: Overlap Metrics and LLM Judges", codes: ["S3.1"], label: "S3.1", minutes: 8},
  {file: "m5-human-evaluation-and-annotator-agreement.html", module: "S3", title: "Human Evaluation and Building Test Sets", codes: ["S3.2"], label: "S3.2", minutes: 7},
  {file: "a4-statistics-for-evals.html", module: "S3", title: "Statistics for Evals", codes: ["S3.3"], label: "S3.3", minutes: 6},
  {file: "a4-hallucination-detection-and-groundedness.html", module: "S3", title: "Catching Hallucinations", codes: ["S3.4"], label: "S3.4", minutes: 6},
  {file: "m5-evaluating-agents-trajectories-tool-use.html", module: "S3", title: "Evaluating Agents: Trajectories, Simulated Users and Live Feedback", codes: ["S3.5"], label: "S3.5", minutes: 8},
  {file: "a14-arabic-llms-jais-allam-falcon.html", module: "B3", title: "Arabic LLMs", codes: ["B3.6"], label: "B3.6", minutes: 6},
  {file: "p1-warehouses-lakes-and-lakehouses.html", module: "P1", title: "Warehouses, Lakes, Batch and Streaming", codes: ["P1.1"], label: "P1.1", minutes: 7},
  {file: "p1-feature-stores-and-online-offline.html", module: "P1", title: "Feature Stores and Data Contracts", codes: ["P1.2"], label: "P1.2", minutes: 7},
  {file: "p1-lineage-and-metadata.html", module: "P1", title: "Lineage, File Formats and Spark", codes: ["P1.3"], label: "P1.3", minutes: 6},
  {file: "p2-the-model-lifecycle-from-experiment.html", module: "P2", title: "The Model Lifecycle and Versioning", codes: ["P2.1"], label: "P2.1", minutes: 6},
  {file: "p2-deployment-patterns-batch-real-time.html", module: "P2", title: "Deploying Models: Batch, Real-Time, Shadow and Canary", codes: ["P2.2"], label: "P2.2", minutes: 6},
  {file: "f7-drift-monitoring-psi-ks-and.html", module: "P2", title: "Drift and Monitoring: Knowing When a Model Stops Working", codes: ["P2.3"], label: "P2.3", minutes: 5},
  {file: "p2-prompt-versioning-and-llm-tracing.html", module: "P2", title: "LLMOps: Prompt Versions, Traces and Evals in CI", codes: ["P2.4"], label: "P2.4", minutes: 6},
  {file: "a15-ai-gateways-guardrails-and-token.html", module: "P2", title: "AI Gateways, Token Budgets and AI Coding Tools", codes: ["P2.5"], label: "P2.5", minutes: 7},
  {file: "p3-quantization-pruning-and-distillation.html", module: "P3", title: "Making Models Smaller and Faster: Quantization, Pruning and Distillation", codes: ["P3.1"], label: "P3.1", minutes: 7},
  {file: "a5-why-inference-got-cheap-moe.html", module: "P3", title: "Why Inference Got Cheap: MoE, Speculative Decoding and Caching", codes: ["P3.2"], label: "P3.2", minutes: 6},
  {file: "p4-cloud-building-blocks-compute-storage.html", module: "P3", title: "Cloud Building Blocks and GPUs", codes: ["P3.3"], label: "P3.3", minutes: 6},
  {file: "p4-hybrid-and-on-premises-deployment.html", module: "P3", title: "Hybrid and On-Premises Deployment", codes: ["P3.4"], label: "P3.4", minutes: 6},
  {file: "a11-sovereign-ai-g42-and-core42.html", module: "P3", title: "Sovereign AI and Confidential Computing", codes: ["P3.5"], label: "P3.5", minutes: 7},
  {file: "p5-designing-a-real-time-fraud.html", module: "P4", title: "Real-Time Ranking and Retrieval Services", codes: ["P4.1"], label: "P4.1", minutes: 7},
  {file: "p5-designing-batch-propensity-and-campaign.html", module: "P4", title: "Designing Batch Scoring Systems", codes: ["P4.2"], label: "P4.2", minutes: 6},
  {file: "g1-threat-modelling-an-ai-system.html", module: "P5", title: "Threat Modelling an AI System", codes: ["P5.1"], label: "P5.1", minutes: 6},
  {file: "g1-data-poisoning.html", module: "P5", title: "Attacks on Models: Poisoning, Evasion and Extraction", codes: ["P5.2"], label: "P5.2", minutes: 5},
  {file: "a3-indirect-prompt-injection.html", module: "P5", title: "Prompt Injection", codes: ["P5.3"], label: "P5.3", minutes: 5},
  {file: "a3-mcp-tool-poisoning-and-malicious.html", module: "P5", title: "MCP Tool Poisoning and Malicious Servers", codes: ["P5.4"], label: "P5.4", minutes: 5},
  {file: "g2-fairness-definitions-and-their-trade.html", module: "P6", title: "Fairness: Definitions and Trade-Offs", codes: ["P6.1"], label: "P6.1", minutes: 7},
  {file: "g2-privacy-basics-minimisation-consent-anonymisation.html", module: "P6", title: "Privacy Basics: Why Removing Names Isn't Enough", codes: ["P6.2"], label: "P6.2", minutes: 5},
  {file: "a11-differential-privacy-clean-rooms-homomorphic.html", module: "P6", title: "Privacy-Enhancing Technologies", codes: ["P6.3"], label: "P6.3", minutes: 7},
  {file: "g3-what-counts-as-a-model.html", module: "P6", title: "Model Risk: What Counts as a Model", codes: ["P6.4"], label: "P6.4", minutes: 4},
  {file: "g3-ongoing-monitoring-and-periodic-review.html", module: "P6", title: "Periodic Reviews and Vendor Models", codes: ["P6.5"], label: "P6.5", minutes: 5},
  {file: "a12-eu-ai-act-iso-iec.html", module: "P6", title: "AI Frameworks: EU AI Act, ISO 42001 and NIST", codes: ["P6.7"], label: "P6.7", minutes: 4},
  // P7-START
  {file: "p7-governance-operating-model.html", module: "P7", title: "Independent Model Validation and Release Criteria", codes: ["P7.1"], label: "P7.1", minutes: 7},
  {file: "p7-inventory-and-risk-tiering.html", module: "P7", title: "Model Inventory and Risk Tiering", codes: ["P7.2"], label: "P7.2", minutes: 7},
  {file: "p7-model-documentation.html", module: "P7", title: "Model Documentation: What a Validator Needs to See", codes: ["P7.3"], label: "P7.3", minutes: 7},
  {file: "p7-validation-testing-techniques.html", module: "P7", title: "How a Validator Tests a Model: Soundness, Backtesting, Sensitivity and Challengers", codes: ["P7.4"], label: "P7.4", minutes: 8},
  {file: "p7-testing-genai-for-approval.html", module: "P7", title: "Testing GenAI and Agents for Approval: Test Plans, Red Teaming and Acceptance Criteria", codes: ["P7.5"], label: "P7.5", minutes: 8},
  {file: "p7-designing-monitoring.html", module: "P7", title: "Designing Model Monitoring: Metrics, Thresholds and Dashboards", codes: ["P7.6"], label: "P7.6", minutes: 11},
  {file: "p7-incidents-rollback-retirement.html", module: "P7", title: "Model Incidents, Rollback and Retirement", codes: ["P7.7"], label: "P7.7", minutes: 7},
  {file: "p7-audit-ready-evidence.html", module: "P7", title: "Reproducing Historical Predictions and Decisions", codes: ["P7.8"], label: "P7.8", minutes: 8},
  // P7-END
  {file: "c1-turning-a-vague-request-into.html", module: "W1", title: "Turning a Vague Request into a Decision Problem", codes: ["W1.1"], label: "W1.1", minutes: 6},
  {file: "c1-baselines-what-happens-without-the.html", module: "W1", title: "Baselines, and When Not to Use ML", codes: ["W1.2"], label: "W1.2", minutes: 6},
  {file: "c2-writing-for-validators-and-risk.html", module: "W1", title: "Writing for Validators and Facing Hard Questions", codes: ["W1.4"], label: "W1.4", minutes: 7},
  {file: "a16-measuring-genai-value-honestly.html", module: "W2", title: "Measuring GenAI Value Honestly", codes: ["W2.1"], label: "W2.1", minutes: 7},
  // PM-START
  // PM-END
  {file: "r1-mixture-of-experts-at-scale.html", module: "R1", title: "Mixture-of-Experts and Recurrent Challengers", codes: ["R1.1"], label: "R1.1", minutes: 6},
  {file: "r1-diffusion-language-models-llada-gemini.html", module: "R1", title: "Diffusion Language Models and Multi-Token Prediction", codes: ["R1.2"], label: "R1.2", minutes: 6},
  {file: "r1-reasoning-in-latent-space-coconut.html", module: "R1", title: "Latent Reasoning and World Models", codes: ["R1.3"], label: "R1.3", minutes: 6},
  {file: "r2-scaling-laws-then-and-now.html", module: "R2", title: "Scaling Laws", codes: ["R2.1"], label: "R2.1", minutes: 6},
  {file: "r2-synthetic-data-and-model-collapse.html", module: "R2", title: "Synthetic Data, Model Collapse and Model Merging", codes: ["R2.2"], label: "R2.2", minutes: 7},
  {file: "r3-from-rlhf-to-dpo-to.html", module: "R2", title: "From RLHF to DPO to Verifiable Rewards", codes: ["R2.3"], label: "R2.3", minutes: 6},
  {file: "r3-process-reward-models-and-verifiers.html", module: "R2", title: "Verifiers and Test-Time Scaling", codes: ["R2.4"], label: "R2.4", minutes: 6},
  {file: "r3-constitutional-ai-and-rl-from.html", module: "R2", title: "Constitutional AI and Reward Hacking", codes: ["R2.5"], label: "R2.5", minutes: 6},
  {file: "r4-sycophancy.html", module: "R3", title: "Sycophancy and Models That Act Differently When Watched", codes: ["R3.1"], label: "R3.1", minutes: 6},
  {file: "r4-chain-of-thought-faithfulness-and.html", module: "R3", title: "Can You Trust a Model's Reasoning?", codes: ["R3.2"], label: "R3.2", minutes: 6},
  {file: "r5-superposition-and-sparse-autoencoders.html", module: "R3", title: "Superposition and Sparse Autoencoders", codes: ["R3.3"], label: "R3.3", minutes: 6},
  {file: "r5-linear-representations-probing-representation-engineering.html", module: "R3", title: "Probing and Steering a Model From Inside", codes: ["R3.4"], label: "R3.4", minutes: 6},
  {file: "r6-double-descent-and-grokking.html", module: "R4", title: "Double Descent and Grokking", codes: ["R4.1"], label: "R4.1", minutes: 7},
  {file: "r6-lottery-tickets-loss-landscapes-implicit.html", module: "R4", title: "Why Gradient Descent Finds Good Solutions", codes: ["R4.2"], label: "R4.2", minutes: 7},
  {file: "r7-metr-task-time-horizons.html", module: "R4", title: "How Long a Task Can AI Finish?", codes: ["R4.3"], label: "R4.3", minutes: 6},
  {file: "r7-item-response-theory-for-benchmarks.html", module: "R4", title: "Smarter Benchmarks: Item Response Theory", codes: ["R4.4"], label: "R4.4", minutes: 5},
  {file: "r8-conformal-prediction.html", module: "R5", title: "Conformal Prediction and Causal ML", codes: ["R5.1"], label: "R5.1", minutes: 6},
  {file: "r8-modern-a-b-testing-cuped.html", module: "R5", title: "Modern A/B Testing: CUPED and Always-Valid Tests", codes: ["R5.2"], label: "R5.2", minutes: 5},
  {file: "r8-synthetic-control-and-modern-difference.html", module: "R5", title: "Synthetic Control and Difference-in-Differences", codes: ["R5.3"], label: "R5.3", minutes: 6},
  {file: "r9-relational-deep-learning-relbench.html", module: "R5", title: "Deep Learning on Databases and Tabular Foundation Models", codes: ["R5.4"], label: "R5.4", minutes: 7},
  {file: "r9-time-series-foundation-models-chronos.html", module: "R5", title: "Pretrained Forecasting Models", codes: ["R5.5"], label: "R5.5", minutes: 6},
  {file: "r10-matryoshka-embeddings.html", module: "R5", title: "Matryoshka and Multi-Vector Embeddings", codes: ["R5.6"], label: "R5.6", minutes: 6},
  {file: "r11-data-attribution-and-influence-functions.html", module: "R5", title: "Data Attribution and Unlearning", codes: ["R5.7"], label: "R5.7", minutes: 6},
  {file: "r11-memorisation-membership-inference-private-training.html", module: "R5", title: "Memorisation and Private Training", codes: ["R5.8"], label: "R5.8", minutes: 6},
  {file: "r13-spotting-and-auditing-data-science.html", module: "R5", title: "AI Agents Doing Data Science", codes: ["R5.9"], label: "R5.9", minutes: 6}
];

// Per-viewer progress, kept in this browser only. Every access is guarded: storage can be blocked.
window.PROGRESS = (function () {
  const KEY = "gbac.progress.v1";
  const read = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } };
  const write = s => { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) { /* not saved; page still works */ } };
  return {
    done(file) { return !!(read().done || {})[file]; },
    setDone(file, on) { const s = read(); s.done = s.done || {}; if (on) s.done[file] = Date.now(); else delete s.done[file]; write(s); },
    doneCount() { const d = read().done || {}; return Object.values(d).filter(Boolean).length; },
    last() { return read().last || null; },
    section() { return read().section || ""; },
    visit(file, section = "") { const s = read(); s.last = file; s.section = section; write(s); },
    // Move ticks between copies of the site (each web address keeps its own). Export is the
    // list of done lesson files; import only adds ticks for lessons this site has, never removes.
    exportText() { return JSON.stringify({ gbacProgress: 1, done: Object.keys(read().done || {}) }); },
    importText(text) {
      let files;
      try { const o = JSON.parse(text); files = Array.isArray(o.done) ? o.done : Object.keys(o.done || {}); } catch (e) { return -1; }
      const known = new Set([...window.CATALOG.map(x => x.file), ...Array.from(document.querySelectorAll("[data-key]"), a => a.dataset.key)]);
      const s = read(); s.done = s.done || {}; let added = 0;
      files.forEach(f => { if (typeof f === "string" && known.has(f) && !s.done[f]) { s.done[f] = Date.now(); added++; } });
      write(s); return added;
    }
  };
})();

// Theme: auto (follow the system), light or dark. Stored per viewer.
window.THEME = (function () {
  const KEY = "gbac.theme";
  const get = () => { try { return localStorage.getItem(KEY) || "auto"; } catch (e) { return "auto"; } };
  const apply = t => { if (t === "auto") document.documentElement.removeAttribute("data-theme"); else document.documentElement.setAttribute("data-theme", t); };
  apply(get());
  return {
    get, apply,
    cycle() { const order = ["dark", "light", "auto"]; const t = order[(order.indexOf(get()) + 1) % 3]; try { localStorage.setItem(KEY, t); } catch (e) {} apply(t); return t; },
    label: t => ({ auto: "Theme: auto", light: "Theme: light", dark: "Theme: dark" })[t]
  };
})();
