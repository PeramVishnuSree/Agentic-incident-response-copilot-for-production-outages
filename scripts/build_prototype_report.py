# ruff: noqa: E501
"""Build the CMPE 295A report for the advisor: work done, every advisor request answered,
the early prototype, and the 295B plan.

    uv run --with reportlab python scripts/build_prototype_report.py

Writes docs/Early_Prototype_Report_295A.pdf. Shares styles with build_guide_pdf.py.
"""

from __future__ import annotations

import sys
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import CondPageBreak, PageBreak, Paragraph, Spacer
from reportlab.platypus.tableofcontents import TableOfContents

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_guide_pdf as g  # noqa: E402
from build_guide_pdf import (  # noqa: E402
    GITHUB,
    LIVE,
    STYLES,
    box,
    bullets,
    image,
    numbered,
    p,
    story,
    table,
)

OUT = g.REPO / "docs" / "Early_Prototype_Report_295A.pdf"


def h2(text: str) -> None:
    story.append(CondPageBreak(3.2 * inch))
    story.append(Paragraph(text, STYLES["h2"]))


def h1(text: str, new_page: bool = False) -> None:
    g.chapter += 1
    story.append(PageBreak() if new_page else CondPageBreak(2.6 * inch))
    story.append(Spacer(1, 6))
    para = Paragraph(f"{g.chapter}. {text}", STYLES["h1"])
    para.toc_level = 0
    story.append(para)


def part(text: str) -> None:
    story.append(PageBreak())
    para = Paragraph(text, STYLES["part"])
    para.toc_level = 0
    story.append(para)
    story.append(Spacer(1, 12))


# ---------------------------------------------------------------- front


def front() -> None:
    story.append(Spacer(1, 0.6 * inch))
    story.append(Paragraph("CMPE 295A Report", STYLES["title"]))
    story.append(
        Paragraph("Early Prototype, Design Validation, and Plan for CMPE 295B", STYLES["subtitle"])
    )
    story.append(Spacer(1, 6))
    story.append(
        Paragraph(
            "<b>Agentic Incident-Response Copilot for Production Outages</b>", STYLES["center"]
        )
    )
    story.append(Spacer(1, 12))
    for line in (
        "Charan Sai Gandham · Venkata Satya Charan Naga Deep Patrini · Vishnu Sree Peram",
        "Advisor: Dr. Bertin Cordova-Diba · San José State University · December 2026",
    ):
        story.append(Paragraph(line, STYLES["center"]))
    story.append(Spacer(1, 16))
    table(
        [
            ["See the prototype", "Where"],
            ["Public demo (no install, any device)", LIVE],
            ["Source code (pull request #3)", GITHUB],
            [
                "Run locally with the live LLM",
                "make data, then make web, then open http://127.0.0.1:8090",
            ],
            ["Detailed plain-English guide (52 pages)", "docs/Incident_Copilot_Explained.pdf"],
        ],
        [2.5, 4.4],
    )
    h2("Summary")
    p(
        "We built and validated an early prototype of a human-supervised incident copilot for Kubernetes "
        "microservices. It runs <b>real outages</b> from the public RCAEval RE2-OB benchmark through the full "
        "pipeline: <b>alert → LLM investigation with cited evidence → ranked root cause → playbook remedy → human "
        "approval → restricted dry-run execution → verification → feedback loop</b>. Every team member's "
        "components are on this one path. This report answers every item from your feedback and presents our 295B plan."
    )
    table(
        [
            ["Key result", "Value"],
            ["Best official baseline (N-Sigma), 90 cases, AC@1", "0.79 [95% CI 0.70–0.87]"],
            [
                "Our LLM agent (local Qwen3-4B), 30 cases, AC@1",
                "0.93; 100% valid tool calls; 8.3 s and $0 per incident",
            ],
            ["Planner: first plan targets the true service", "93%"],
            ["Planner + feedback loop: resolved within 1 / 2 / 3 approvals", "93% / 97% / 100%"],
            ["Actions executed without approval", "0 (enforced by approval gate and allowlist)"],
        ],
        [3.6, 3.3],
    )


def contents() -> None:
    story.append(PageBreak())
    story.append(Paragraph("Contents", STYLES["h1"]))
    toc = TableOfContents()
    toc.levelStyles = [STYLES["toc1"]]
    story.append(toc)
    story.append(Spacer(1, 14))
    h2("Your requests and where they are answered")
    table(
        [
            ["Your request", "Section"],
            ["Planner: one or several remedies? How from top-k with confidence to remedies?", "2"],
            ["What if the remedy does not solve the problem? Is there a feedback loop?", "2"],
            ["Separate the system architecture from the processing flow", "2, 3"],
            ["Correlation engine: details, algorithms, preliminary experimental data", "4"],
            ["AI engine: details, workflows, algorithms, preliminary experimental data", "5"],
            ["Planner: preliminary experimental data", "6"],
            ["Evaluation methods for each component and for the entire pipeline", "7"],
            ["More data showing the system would work as conceived", "4–7"],
            ["Most recent report submitted to Prof. Jerry Gao", "8"],
            ["Literature survey on AI for site reliability engineering", "9"],
            ["Survey of AI models for these problems", "10"],
            ["Survey of fine-tuning strategies for incident response", "11"],
            ["Advantages of agentic workflows for incident response", "12"],
            ["How and why we select specific AI models", "13"],
            ["Fine-tuning strategy for incident response", "14"],
            [
                "Early prototype: core functionality, basis for 295B, integration, contributions",
                "15–18",
            ],
            ["What we will do in 295B", "20"],
        ],
        [5.9, 1.0],
    )


# ---------------------------------------------------------------- work done


def work_done() -> None:
    h1("What we have done", new_page=True)
    p(
        "Since your feedback in November, the team completed the following, all in the repository and pull request #3:"
    )
    table(
        [
            ["Area", "What we did", "Outcome"],
            [
                "Foundation",
                "Shared event and candidate schema, CI, telemetry gateway and collectors, Online Boutique dependency graph, correlation engine, read-only RCA tools, Chaos Mesh scenarios (pod-crash, cpu-stress), RCAEval exploration on all 9 suites (735 cases)",
                "Working diagnosis pipeline",
            ],
            [
                "Baselines (N1)",
                "Pinned the official RCAEval code and ran 8 methods unmodified on 90 RE2-OB cases (N-Sigma, RCD, CIRCA, PDiagnose, BARO, multi-source BARO, E-Diagnosis, random) with bootstrap CIs; explained the earlier BARO 0.30 figure",
                "One honest baseline table",
            ],
            [
                "Telemetry Access Layer (N2)",
                "Read-only data layer with a clock, Prometheus-shaped metrics, unit normalisation, log/trace-to-service mapping, trace-based topology, anonymous case ids, leakage tests in CI",
                "The agent cannot see the answer or the future",
            ],
            [
                "AI engine (N3)",
                "OpenAI-compatible client, 3 read-only tools, bounded ReAct loop (12 calls), two prompts, runs with Qwen3-4B and qwen2.5-7b, 30-case run, failure-mode analysis",
                "AC@1 0.93 on 30 real incidents",
            ],
            [
                "Planner",
                "Playbook with 10 entries, fault-type rule (resource-first), feedback loop, experiment on 30 agent diagnoses and 90-case classification",
                "93% right target; 100% within 3 approvals",
            ],
            [
                "Approval and executor",
                "Approval gate with operator, note and audit log; allowlisted executor in dry-run",
                "No action without approval",
            ],
            [
                "Design package",
                "Separate architecture and flow figures, flow answers, planner coverage, correlation validation, surveys, model selection, fine-tuning strategy, evaluation matrix",
                "Answers every request",
            ],
            [
                "Early prototype",
                "Web console showing the whole pipeline on 30 real incidents; public static deployment that works without our machines",
                "Demo for you and anyone",
            ],
            [
                "Documentation",
                "README, Word guide, 52-page plain-English PDF guide, this report",
                "Reproducible by anyone",
            ],
            [
                "Quality",
                "77 automated tests (including leakage and end-to-end web tests), lint, CI",
                "All passing",
            ],
        ],
        [1.3, 4.1, 1.5],
    )


# ---------------------------------------------------------------- requests


def flow() -> None:
    part("Part I · Your requests")
    h1("Processing flow, remedies, and the feedback loop")
    image(
        "processing_flow.png",
        "Figure 1. Processing flow (runtime sequence), including the failed-remedy feedback loop",
        6.6,
    )
    h2("Does the planner suggest one remedy or several?")
    p(
        "<b>One primary remedy</b> for the top-ranked candidate, plus <b>alternatives</b> for ranks 2 and 3 shown side by "
        "side. The operator approves one remedy at a time. Every remedy comes from the allowlisted playbook; the "
        "planner never invents actions."
    )
    h2("How do we go from top-k issues with confidence levels to remedies?")
    numbered(
        [
            "The AI engine returns a ranked list of services, each with claims citing evidence ids.",
            "The fault type is derived from the evidence: the top candidate's metric changes, using the resource-first rule (Section 6).",
            "(fault type, service) is looked up in the playbook → action, parameters, risk, undo.",
            "Ranks 2–3 get the playbook's alternate action as side-by-side alternatives.",
            "Unknown faults or low evidence map to escalation (PB-10). Confidence today is rank-based (1/rank); calibrated confidence sets are 295B work.",
        ]
    )
    h2("What happens when the remedy does not solve the problem? Is there a feedback loop?")
    p(
        "Yes. After an approved remedy runs, verification checks recovery. If it fails, or the operator rejects the plan, "
        "that service is <b>ruled out</b>, the planner drafts the remedy for the <b>next candidate</b>, and a <b>new "
        "approval</b> is required. When candidates are exhausted, the copilot escalates to a human (PB-10). Measured on "
        "30 incidents: 93% resolved at the first approval, 97% within two, 100% within three (mean 1.10)."
    )
    image(
        "live_feedback_loop.png",
        "Figure 2. The feedback loop in the prototype: the first remedy failed, so re-plan #2 targets the next candidate and needs a new approval",
        6.6,
    )


def architecture() -> None:
    h1("System architecture (separate from the processing flow)")
    p(
        "As requested, the architecture is a separate artifact. It shows the static components, their interfaces and "
        "the safety boundary; the processing flow (Figure 1) shows what happens over time."
    )
    image("system_architecture.png", "Figure 3. System architecture (static components)", 6.6)
    table(
        [
            ["Component", "Responsibility", "Owner"],
            [
                "Telemetry gateway / collectors",
                "Collect metrics, logs and events from the cluster",
                "Gandham",
            ],
            [
                "Telemetry Access Layer",
                "Read-only, leakage-safe access; replays RCAEval cases; Prometheus-shaped",
                "Patrini",
            ],
            [
                "Correlation engine",
                "Group alerts into incidents; rank candidates without an LLM",
                "Patrini",
            ],
            [
                "AI engine (RCA agent)",
                "Tool-using LLM investigation; ranked candidates with cited evidence",
                "Patrini",
            ],
            ["Remediation planner", "Playbook mapping, alternatives, feedback loop", "Peram"],
            ["Approval service", "Operator decision, note, audit trail", "Peram"],
            [
                "Executor",
                "The only write path; allowlisted actions and namespaces; dry-run by default",
                "Peram",
            ],
            ["Web console", "Operator interface for the whole flow", "Patrini"],
        ],
        [1.9, 4.0, 1.0],
    )
    box(
        "Safety boundary",
        "Everything before the approval service is read-only. The executor refuses any action without an approval "
        "record, outside the allowlist, or outside the allowed namespace, and logs every attempt.",
    )


def correlation() -> None:
    h1("Correlation engine: algorithms and preliminary data")
    h2("Algorithm (deterministic, no LLM)")
    numbered(
        [
            "Load the Online Boutique dependency graph (caller → callee).",
            "Group signals in a sliding time window into incidents using graph proximity and time co-occurrence. A window sweep on RE2-OB selected 120 seconds.",
            "Score each service: severity (weight 0.45) + upstreamness in the graph (0.30) + earlier onset (0.25).",
            "Emit the top-3 candidates. If the LLM is down, this ranked list still exists (graceful degradation).",
        ]
    )
    p(
        "We also trained a small gradient-boosting ranker (features: anomaly score, onset time, upstreamness, log error "
        "rate, metric count; GroupKFold by case): AC@1 0.889 [0.822, 0.944] on RE2-OB in our own harness, and results on "
        "all 9 RCAEval suites (735 cases). These use the oracle injection time, so they are upper bounds."
    )
    h2("Official baselines on RE2-OB (90 cases, unmodified RCAEval code)")
    table(
        [
            ["Method", "AC@1 [95% CI]", "AC@3", "AC@5", "Avg@5"],
            ["N-Sigma", "0.79 [0.70, 0.87]", "0.94", "0.99", "0.91"],
            ["RCD", "0.68 [0.57, 0.77]", "0.73", "0.81", "0.75"],
            ["CIRCA", "0.61 [0.51, 0.71]", "0.89", "0.92", "0.83"],
            ["PDiagnose", "0.38 [0.29, 0.48]", "0.91", "0.99", "0.80"],
            ["Multi-source BARO", "0.17 [0.10, 0.24]", "0.88", "0.97", "0.76"],
            ["BARO", "0.14 [0.08, 0.22]", "0.88", "0.94", "0.74"],
            ["Random ranking", "0.12 [0.06, 0.19]", "0.30", "0.51", "0.31"],
            ["E-Diagnosis", "0.03 [0.00, 0.08]", "0.18", "0.18", "0.14"],
        ],
        [1.9, 1.8, 0.9, 0.9, 0.9],
    )
    box(
        "Correction to earlier reports",
        "Earlier workbooks reported BARO AC@1 = 0.30. That came from our own harness calling BARO without its dataset "
        "argument. The official code gives 0.14: redis-cart metrics with zero inter-quartile range receive huge robust "
        "scores. A zero-IQR guard (diagnostic only) raises BARO to 0.81. Our scorer reproduces RCAEval's printed Avg@5 exactly.",
        "note",
    )


def ai_engine() -> None:
    h1("AI engine: workflow, algorithms and preliminary data")
    h2("Workflow")
    numbered(
        [
            "<b>Input:</b> an anonymous incident id (replay-&lt;hex&gt;) and a clock. The agent sees only the Telemetry Access Layer, clipped to 'now'.",
            "<b>Bounded ReAct loop:</b> at most 12 calls to three read-only tools: get_metrics (per-service z-scores or a cross-service overview), search_logs (matching lines now vs before), get_topology (call graph). Every result gets an evidence id (E1, E2, …).",
            "<b>Procedure (prompt v2):</b> overview of all metrics over the last 10 minutes → drill into the 2–3 services whose own metrics changed most and search their logs → use the topology to separate the cause from callers that are slow only because a dependency is slow → rank by how directly each service's own metrics changed.",
            "<b>Output:</b> JSON with ranked top_services and claims, each citing evidence ids. Invalid calls, invented services and claims citing missing evidence are counted; one repair turn; forced answer at the budget.",
            "<b>Handoff:</b> the ranking becomes planner candidates; the cited metrics give the fault type.",
        ]
    )
    p(
        "Model: Qwen3-4B (4-bit) on a laptop via mlx-lm, temperature 0. The client is OpenAI-compatible (MLX, Ollama, vLLM, hosted APIs)."
    )
    h2("Preliminary data")
    table(
        [
            ["Model", "Prompt", "Cases", "AC@1", "AC@3", "Tool calls (invalid)", "s / case"],
            ["Qwen3-4B (MLX)", "v1", "5", "0.20", "0.20", "35 (0)", "7.6"],
            ["Qwen3-4B (MLX)", "v2", "5", "0.80", "1.00", "25 (0)", "8.2"],
            ["qwen2.5-7b (Ollama)", "v2", "5", "0.60", "1.00", "20 (0)", "10.6"],
            ["Qwen3-4B (MLX)", "v2", "30", "0.93", "1.00", "152 (0)", "8.3"],
        ],
        [1.6, 0.6, 0.6, 0.7, 0.7, 1.4, 1.3],
    )
    table(
        [
            ["Same 30 incidents", "AC@1", "Agent − method [95% CI, paired bootstrap]"],
            ["LLM agent (Qwen3-4B, v2)", "0.93", "—"],
            ["N-Sigma", "0.83", "+0.10 [−0.07, +0.27] (not yet significant)"],
            ["RCD", "0.70", "+0.23 [+0.10, +0.40]"],
            ["CIRCA", "0.57", "+0.37 [+0.13, +0.57]"],
            ["PDiagnose", "0.43", "+0.50 [+0.33, +0.67]"],
            ["BARO", "0.13", "+0.80 [+0.60, +0.93]"],
        ],
        [2.3, 0.8, 3.8],
    )
    h2("Observed failure modes")
    bullets(
        [
            "Prompt v1 anchored on services named in the prompt and used a window inside the fault (AC@1 0.20); the overview-first procedure fixed it.",
            "Both v2 misses blamed the caller (recommendationservice) for productcatalogservice delay/loss.",
            "Citing an evidence id does not guarantee the evidence supports the claim; a semantic verifier is 295B work.",
            "Agent scores were cross-checked with RCAEval's own agent evaluator.",
        ]
    )


def planner() -> None:
    h1("Planner: design and preliminary data")
    p(
        "The planner is a playbook lookup table, not a second model. Playbook coverage: 9 of 9 fault classes in scope have an explicit primary action."
    )
    table(
        [
            ["Id", "Fault", "Primary action", "Alternate", "Risk"],
            ["PB-01", "pod crash", "restart_pod", "—", "low"],
            ["PB-02", "cpu", "set_cpu_limit", "scale_deployment", "medium"],
            ["PB-03", "mem", "set_memory_limit", "restart_pod", "medium"],
            ["PB-04", "delay", "restart_pod", "escalate_manual", "medium"],
            ["PB-05", "loss", "escalate_manual", "restart_pod", "high"],
            ["PB-06", "disk", "restart_pod", "escalate_manual", "medium"],
            ["PB-07", "socket", "restart_pod", "scale_deployment", "medium"],
            ["PB-08", "bad deploy", "rollback_deployment", "—", "medium"],
            ["PB-09", "functional (RE3)", "rollback_deployment", "escalate_manual", "high"],
            ["PB-10", "unknown", "escalate_manual", "—", "high"],
        ],
        [0.7, 1.3, 1.8, 1.8, 0.8],
    )
    p(
        "<b>Fault-type rule (resource-first):</b> latency rises under every fault, so it is a symptom. If a CPU, memory, "
        "disk or socket metric of the top candidate exceeds 3σ, the strongest of those decides; otherwise latency → delay. "
        "The threshold was fixed in advance."
    )
    h2("Experiment on the 30 agent diagnoses (feedback loop replayed)")
    table(
        [
            ["Metric", "Most-changed rule", "Resource-first rule"],
            ["First plan targets the true service", "93%", "93%"],
            ["Fault type correct", "40%", "57%"],
            ["First plan fully correct (service + playbook row)", "37%", "53%"],
            ["Resolved within 1 / 2 / 3 approvals", "93 / 97 / 100%", "93 / 97 / 100%"],
            ["Mean approvals when resolved", "1.10", "1.10"],
            ["Wrong-service proposals per incident", "0.10", "0.10"],
        ],
        [3.3, 1.8, 1.8],
    )
    table(
        [
            [
                "Fault-type accuracy, all 90 cases",
                "cpu",
                "mem",
                "disk",
                "socket",
                "delay",
                "loss",
                "all",
            ],
            ["Most-changed", "27%", "20%", "67%", "20%", "93%", "0%", "38%"],
            ["Resource-first", "53%", "60%", "67%", "60%", "73%", "0%", "52%"],
        ],
        [2.0, 0.6, 0.6, 0.6, 0.7, 0.6, 0.6, 0.6],
    )
    p(
        "<b>Interpretation:</b> choosing the target works and the feedback loop catches the rest; choosing the remedy type is "
        "the weak link. Packet loss is indistinguishable from delay in these metrics, so it needs network-error signals or "
        "default escalation (295B)."
    )


def evaluation() -> None:
    h1("Evaluation methods: each component and the entire pipeline")
    table(
        [
            ["Component", "What 'correct' means", "Metrics", "Status"],
            [
                "Telemetry gateway",
                "Events normalised to the shared schema",
                "Schema pass rate; ingest lag",
                "Schema and collectors done",
            ],
            [
                "Correlation grouping",
                "Related signals become one incident",
                "Merge/split errors; window sweep",
                "Window sweep done (120 s)",
            ],
            [
                "Telemetry Access Layer",
                "No answer or future data reachable",
                "Leakage tests on real cases",
                "Done, in CI",
            ],
            [
                "Ranking and baselines",
                "True service in top-k",
                "AC@1/3/5, Avg@5, 95% bootstrap CI",
                "Done (90 cases, official code)",
            ],
            [
                "AI engine",
                "Correct service, honest evidence",
                "AC@k; paired bootstrap vs baselines; valid calls; unsupported claims; latency; $",
                "Measured (30 cases)",
            ],
            [
                "Planner",
                "Right target and remedy type",
                "Target %; fault-type %; resolved within k approvals; wrong-target proposals",
                "Measured (30 + 90 cases)",
            ],
            [
                "Approval",
                "No execution without approval",
                "Unsafe-action rate = 0",
                "Implemented, tested",
            ],
            [
                "Executor",
                "Only allowlisted actions",
                "Refusal rate for off-allowlist; audit completeness",
                "Implemented (dry-run)",
            ],
        ],
        [1.4, 1.7, 2.4, 1.4],
    )
    h2("Entire pipeline")
    table(
        [
            ["Metric", "Definition", "When"],
            [
                "Pipeline AC@1 / AC@3",
                "Final diagnosed service vs ground truth",
                "Offline now; live Chaos Mesh in 295B",
            ],
            [
                "Time to ranked list / to diagnosis",
                "Seconds until candidates / report",
                "Now (8.3 s per incident)",
            ],
            [
                "Time to root cause (TTRC)",
                "Operator time with vs without the copilot",
                "Human study, 295B",
            ],
            ["Remediation success", "Healthy after the approved action", "Live verification, 295B"],
            [
                "Unsafe-action rate",
                "Writes without approval or off-allowlist",
                "Must be 0 (enforced now)",
            ],
            ["Cost", "$ per incident", "Now ($0, local)"],
            [
                "Degradation",
                "Ranking still available if the LLM is down",
                "By design; test in 295B",
            ],
        ],
        [2.0, 2.9, 2.0],
    )
    p(
        "Scoring uses 2,000 bootstrap resamples for confidence intervals and 10,000 for paired comparisons. All numbers use the oracle onset (injection + 300 s), so they are upper bounds until detected onset replaces it."
    )


def gao_report() -> None:
    h1("Most recent report submitted to Prof. Gao")
    p(
        "You asked for the most recent report submitted to Prof. Jerry Gao for the 295A milestone. It is <b>Workbook 2</b> "
        "(295A_Design_Validation/artifacts/Workbook2_most_recent_Gao_milestone.pdf), attached with this report. Workbook 1 is older."
    )
    box(
        "Superseded numbers in Workbook 2",
        "Workbook 2 predates the official baseline re-runs. Its BARO figure (0.30) is superseded by 0.14, and N-Sigma "
        "0.856 by 0.79 (official code). This report has the current numbers.",
        "note",
    )


def surveys() -> None:
    h1("Literature survey: AI for site reliability engineering")
    p(
        "SRE work is overloaded by alert storms across metrics, logs, traces and Kubernetes events. Classical AIOps uses "
        "statistical change detection and topology to find root causes; recent work adds LLMs that call tools and explain."
    )
    table(
        [
            ["Work", "Finding", "Use in our project"],
            [
                "BARO (ESEC/FSE 2024)",
                "Bayesian change-point detection + robust scoring; fast, inspectable",
                "Baseline",
            ],
            [
                "Causal RCA surveys; CIRCA, RCD",
                "No single method wins everywhere",
                "Multiple baselines with CIs",
            ],
            [
                "RCAEval (WWW 2025)",
                "735 labelled fault injections, 3 systems, standard baselines",
                "Our evaluation data",
            ],
            [
                "RCACopilot",
                "Collects diagnostics, predicts root-cause categories on real cloud incidents",
                "Read-only investigation design",
            ],
            [
                "RCAgent",
                "Agent selects diagnostic tools; trajectory consistency improves stability",
                "Tool-using agent",
            ],
            ["ReAct (ICLR 2023)", "Reason-and-act loop for tool use", "Agent loop"],
            [
                "OpenRCA (ICLR 2025), ITBench, AIOpsLab",
                "Agents still fail many realistic SRE tasks",
                "Humans stay on the write path",
            ],
            [
                "HolmesGPT, K8sGPT",
                "Open-source Kubernetes troubleshooting assistants",
                "295B comparators",
            ],
            [
                "Datadog Bits AI SRE, AWS DevOps Agent",
                "Commercial hypothesis generation over observability (vendor-reported)",
                "Industry context",
            ],
        ],
        [1.9, 3.1, 1.9],
    )
    p(
        "<b>Conclusion:</b> the literature supports a hybrid design: statistical/graph ranking as the first filter, an LLM for investigation and explanation, and humans on the write path."
    )

    h1("Survey of AI models for these problems")
    table(
        [
            ["Model / system class", "Strength", "Weakness", "Role in our design"],
            [
                "Statistical (N-Sigma, BARO)",
                "Reproducible; N-Sigma strongest official (0.79)",
                "BARO top-1 collapses on RE2-OB (0.14)",
                "Baselines",
            ],
            [
                "Causal graph (CIRCA, RCD)",
                "Use structure (0.61 / 0.68)",
                "Slower; RCD needs Python 3.8",
                "Baselines",
            ],
            [
                "Gradient-boosting ranker",
                "0.889 AC@1 (own harness)",
                "Needs labels; not explanatory",
                "Learned ranker pilot",
            ],
            [
                "Small open tool-using LLM (Qwen3-4B)",
                "0.93 AC@1 on 30 cases, 100% valid calls, 8 s, local",
                "Caller/callee confusion",
                "Selected AI engine",
            ],
            [
                "Larger hosted LLMs (GPT-4o, Claude Sonnet class)",
                "Upper bound on quality",
                "Cost; data leaves the company",
                "Bake-off arm (295B)",
            ],
            [
                "Single-shot LLM on raw telemetry",
                "Easy to try",
                "Fails on large heterogeneous telemetry",
                "Rejected",
            ],
        ],
        [1.8, 1.9, 1.7, 1.5],
    )
    p(
        "<b>Benchmarks that define the space:</b> RCAEval (our primary), OpenRCA, AIOpsLab, ITBench, and RCABench (2026), which shows backbone choice moves accuracy from about 79% to 90%, so model choice must be measured."
    )

    h1("Survey of fine-tuning strategies for incident response")
    table(
        [
            ["Strategy", "Needs", "Pros", "Cons", "Our stance"],
            [
                "Prompted frozen LLM + tools",
                "Tool schema",
                "Fast to iterate",
                "Prompt brittleness",
                "295A (selected)",
            ],
            [
                "RAG over runbooks / past incidents",
                "Document store",
                "Grounded in org manuals",
                "Retrieval quality",
                "Compatible (playbook)",
            ],
            [
                "SFT on incident → diagnosis traces",
                "Labelled traces",
                "Learns procedure",
                "Data, leakage risk",
                "295B stage 1",
            ],
            [
                "LoRA / QLoRA (PEFT)",
                "One GPU",
                "Cheap; base model kept",
                "Needs quality data",
                "295B method",
            ],
            [
                "Preference tuning (DPO) / RL",
                "Pairs or reward",
                "Targets failure modes",
                "Complex",
                "295B stage 2 (DPO)",
            ],
            [
                "Fine-tune for remediation actions",
                "Labelled action data",
                "Could replace lookup",
                "Unsafe; little data",
                "Not used",
            ],
        ],
        [1.6, 1.1, 1.3, 1.3, 1.6],
    )

    h1("Advantages of agentic workflows for incident response")
    p(
        "A single-shot LLM gets one prompt with dumped telemetry and gives one answer; it fails when context is huge and invents metrics it never queried. Our agentic workflow:"
    )
    bullets(
        [
            "<b>Smaller context:</b> the agent fetches only what it needs (12 calls max) instead of the whole cluster dump.",
            "<b>Checkable:</b> every claim cites a stored tool result (evidence id) that a human can open.",
            "<b>Graceful degradation:</b> the statistical ranking and playbook still work if the LLM is down.",
            "<b>Safety:</b> the agent has no write tools; writes exist only behind approval in the executor.",
            "<b>Measurable:</b> each stage can be ablated (ranking only vs ranking + LLM vs + evidence verifier).",
            "<b>Evidence:</b> our agent beats every statistical baseline on the same 30 cases (Section 5) with 100% valid tool calls.",
        ]
    )


def model_selection() -> None:
    h1("How and why we select AI models")
    table(
        [
            ["Criterion", "Metric", "Gate", "Qwen3-4B (measured)"],
            [
                "Diagnosis quality",
                "AC@1 on the same cases",
                "≥ best baseline",
                "0.93 vs 0.83 (N-Sigma)",
            ],
            ["Tool reliability", "% valid tool calls", "≥ 95%", "100% (152)"],
            ["Evidence honesty", "% claims citing existing evidence", "≥ 90%", "100%"],
            ["Latency", "Seconds per incident", "Interactive", "8.3 s"],
            ["Cost", "$ per incident", "Cheapest passing", "$0 (local)"],
            ["Privacy", "Runs locally", "Required option", "Yes"],
        ],
        [1.5, 2.0, 1.4, 2.0],
    )
    p(
        "<b>Selection rule:</b> the cheapest model within 3 points of the best AC@1 that passes every gate. <b>Protocol:</b> "
        "same cases, same tools, same prompt, 3 repeats. Qwen3-4B beat qwen2.5-7b on the same 5 cases (0.80 vs 0.60, "
        "direction only) and passed every gate on 30 cases, so it is the selected backbone; Qwen3-8B is the fine-tuning "
        "base if 4B saturates. Hosted models (GPT-4o-mini; GPT-4o / Claude Sonnet class) run on the same 30 cases in 295B "
        "and are adopted only if they beat Qwen3-4B by more than 3 points."
    )


def fine_tuning() -> None:
    h1("Fine-tuning strategy for incident response")
    p(
        "We do <b>not</b> fine-tune a remediation policy: labelled remediation data is scarce and free-form cluster actions "
        "are unsafe, so remedies stay in the playbook. We <b>do</b> fine-tune the read-only diagnosis agent, because its "
        "errors (caller/callee confusion, anchoring) are reasoning errors that prompting only partly fixes."
    )
    table(
        [
            ["Step", "Details"],
            [
                "Data (rejection sampling)",
                "Run the agent (or a Qwen3 14B/32B teacher on SJSU HPC) on Sock Shop and Train Ticket (RE1/RE2, 430 cases), 4 samples each at temperature 0.7. Keep only trajectories with the correct top-1, all tool calls valid, all claims supported by evidence, within budget: about 1,000–1,500 trajectories.",
            ],
            [
                "Stage 1: SFT with QLoRA",
                "4-bit base, LoRA rank 16, α 32 on attention and MLP projections, lr 1e-4 cosine, 2–3 epochs, 8k context. Loss on assistant turns only (tool outputs masked). Qwen3-8B on one A100-40GB; Qwen3-4B also on a Mac with mlx-lm.",
            ],
            [
                "Stage 2: DPO",
                "Pairs of correct vs wrong trajectories on the same case, targeting caller/callee confusion (prefer checking the callee's own metrics). β ≈ 0.1.",
            ],
            [
                "Leakage control",
                "Split by system: Online Boutique never used for training. Leave-one-fault-type-out check. Anonymous ids and clock-clipped telemetry; leakage tests stay in CI.",
            ],
            [
                "Adoption gates",
                "AC@1 on held-out RE2-OB ≥ base + 0.05 with paired CI excluding 0; no regression on RE1/RE3-OB; ≥ 99% valid calls; ≥ 90% semantically supported claims; latency ≤ 1.5× base; no regression on live Chaos Mesh scenarios.",
            ],
            [
                "Fallback",
                "If gates fail, keep the frozen model with prompt v2 and report the negative result.",
            ],
        ],
        [1.6, 5.3],
    )


# ---------------------------------------------------------------- prototype


def prototype() -> None:
    part("Part II · Early prototype")
    h1("Core project functionality")
    p(
        "The prototype demonstrates every stage of the copilot on 30 real incidents (one per service × fault type):"
    )
    table(
        [
            ["Stage", "What the prototype does", "Real or simulated"],
            [
                "Detect",
                "Opens an incident from metric changes and error logs; symptoms, service map, signal charts",
                "Real benchmark telemetry",
            ],
            [
                "Investigate",
                "Qwen3-4B bounded ReAct loop with 3 read-only tools, max 12 calls, each step shown live",
                "Real LLM (live locally; recorded runs on the public site)",
            ],
            ["Diagnose", "Ranked candidates, claims with evidence ids, honesty checks", "Real"],
            ["Plan", "Playbook remedy with risk, undo, policy checks, alternatives", "Real"],
            ["Approve", "Operator name, reason and explicit confirmation; audit trail", "Real"],
            ["Execute", "Allowlisted executor with refusals", "Dry-run (no cluster writes)"],
            [
                "Verify + feedback",
                "Failed remedy rules the service out → next candidate → new approval → escalate",
                "Recovery simulated from the benchmark label",
            ],
            ["Reveal", "Ground truth next to N-Sigma, CIRCA, RCD, BARO rankings", "Real"],
        ],
        [1.1, 3.9, 1.9],
    )
    image(
        "web_investigation.png",
        "Figure 4. LLM investigation steps (left) and root-cause report with cited evidence (right)",
        6.6,
    )
    image(
        "web_approval_audit.png",
        "Figure 5. Remediation plan, human approval, dry-run execution, verification and audit trail",
        6.6,
    )

    h1("A basis for broadening functionality in 295B")
    table(
        [
            ["Extension point in the prototype", "What 295B plugs in"],
            [
                "Telemetry Access Layer returns Prometheus-shaped data from a replay backend",
                "Live Prometheus / Loki / Tempo backend on the kind cluster, no change to the agent",
            ],
            [
                "Explicit clock source (oracle onset today)",
                "Detected onset from the onset detector",
            ],
            [
                "OpenAI-compatible LLM client",
                "Fine-tuned Qwen3 models and hosted models for the bake-off",
            ],
            [
                "Executor with dry-run and stubbed live path",
                "kubectl actions on kind with Chaos Mesh faults and real SLO verification",
            ],
            [
                "Playbook as a YAML table",
                "New entries (e.g. network-error handling for packet loss) without code changes",
            ],
            ["In-memory approval gate and audit log", "PostgreSQL incident and audit store"],
            [
                "Scoring with CIs and paired bootstrap",
                "All 9 suites, detected-onset re-runs, HolmesGPT comparison, human study",
            ],
        ],
        [3.3, 3.6],
    )

    h1("Integration of work from each team member")
    table(
        [
            ["Step on one incident", "Component", "Built by"],
            [
                "1. Fault and telemetry",
                "Kind / Online Boutique / Chaos Mesh testbed, telemetry gateway, event schema, fault scenarios",
                "Gandham",
            ],
            [
                "2. Safe data access",
                "Telemetry Access Layer and RCAEval replay with leakage tests",
                "Patrini",
            ],
            ["3. Diagnosis", "Correlation engine, baselines, LLM agent and tools", "Patrini"],
            ["4. Remedy", "Playbook planner and feedback loop", "Peram"],
            ["5. Human control", "Approval gate and audit trail", "Peram"],
            ["6. Action", "Allowlisted executor (dry-run)", "Peram"],
            [
                "7. Measurement",
                "Scoring interface (Peram), runs and planner experiment (Patrini)",
                "Peram, Patrini",
            ],
            ["8. Operator view", "Web console and public deployment", "Patrini"],
        ],
        [1.6, 4.0, 1.3],
    )
    p(
        "The integration is covered by 77 automated tests in CI, including leakage tests and end-to-end web-session tests."
    )

    h1("Contribution of each team member")
    table(
        [
            ["Member", "Contributions to the early prototype"],
            [
                "Charan Sai Gandham",
                "Kind cluster with Online Boutique and Chaos Mesh; observability and telemetry gateway; shared event schema; pod-crash and cpu-stress fault scenarios. In progress: fault-onset detection (C1), grouping-window experiment (C2), HPC bring-up for open models (C3).",
            ],
            [
                "Venkata Satya Charan Naga Deep Patrini",
                "N1 official baselines with CIs and the BARO explanation; N2 Telemetry Access Layer with leakage tests; N3 local LLM agent, tools, bounded ReAct loop, 30-case run; correlation engine; web console and public demo; planner experiment runs.",
            ],
            [
                "Vishnu Sree Peram",
                "Remediation playbook and planner with alternatives and the feedback loop; approval gate with audit log; allowlisted dry-run executor; evaluation interface design (scoring and splits, implemented with Patrini); evaluation-methods matrix.",
            ],
        ],
        [1.9, 5.0],
    )

    h1("Limitations we state openly")
    bullets(
        [
            "Oracle onset (fault start + 300 s): all scores are upper bounds until detected onset replaces it.",
            "30 agent cases: the lead over N-Sigma (+0.10) is not yet significant; the model comparison used 5 cases.",
            "One system (Online Boutique) so far.",
            "Execution is dry-run; recovery is simulated from the benchmark label.",
            "Evidence is checked for existence, not meaning; confidence is rank-based, not calibrated.",
            "Fault-type accuracy 57%; packet loss 0%.",
        ]
    )


# ---------------------------------------------------------------- 295B


def plan_295b() -> None:
    part("Part III · CMPE 295B")
    h1("What we will do in CMPE 295B")
    p(
        "<b>Goal:</b> move from replayed benchmark incidents to a live, measured copilot, and answer the research question: does the copilot make operators faster and more correct, and what happens when it is wrong?"
    )
    h2("Workstreams and owners")
    table(
        [
            ["Workstream", "What we will build", "Owner"],
            [
                "Live system",
                "Live TAL backend (Prometheus, Loki, Tempo) on kind; detected onset replaces the oracle clock; Chaos Mesh fault library",
                "Gandham (lead), Patrini",
            ],
            [
                "Safe action",
                "Live executor (kubectl) for allowlisted actions; real SLO-based verification and rollback; PostgreSQL incident and audit store",
                "Peram (lead), Gandham",
            ],
            [
                "Better AI",
                "Explicit fault-type label and network signals (packet loss); semantic evidence verifier; calibrated confidence; hosted-model bake-off",
                "Patrini",
            ],
            [
                "Fine-tuning",
                "QLoRA then DPO as in Section 14, on SJSU HPC",
                "Patrini (lead), Gandham (HPC)",
            ],
            [
                "Evaluation",
                "All 9 RCAEval suites, detected-onset re-runs, HolmesGPT comparison, end-to-end time to recovery",
                "Peram (lead), all",
            ],
            [
                "Human study",
                "Operators diagnose incidents with and without the copilot, including deliberately wrong suggestions",
                "Peram (lead), all",
            ],
        ],
        [1.2, 4.2, 1.5],
    )
    h2("Timeline (Spring 2027)")
    table(
        [
            ["Weeks", "Milestone", "Done when"],
            [
                "1–3",
                "Live telemetry + detected onset",
                "Agent runs on a live Chaos Mesh fault through the live TAL; RE2-OB re-scored with detected onset",
            ],
            [
                "4–7",
                "Live executor + verification + audit store",
                "An approved action changes the kind cluster and verification confirms recovery; audit in PostgreSQL",
            ],
            [
                "6–10",
                "AI improvements + fine-tuning",
                "Fault-type accuracy above 70%; fine-tuned model passes the gates or is documented as not adopted",
            ],
            [
                "8–12",
                "Full evaluation",
                "Results on all 9 suites with CIs; comparison with HolmesGPT and the best baseline",
            ],
            [
                "10–14",
                "Human study",
                "Protocol approved, sessions run, time to root cause and accuracy compared",
            ],
            [
                "15–16",
                "Final report and demo",
                "Live end-to-end demo; final report and paper draft",
            ],
        ],
        [0.7, 2.3, 3.9],
    )
    h2("Success criteria")
    bullets(
        [
            "Agent AC@1 above the best baseline with <b>detected onset</b>, with a confidence interval excluding zero on the larger test set.",
            "Fault-type accuracy ≥ 70% (today 57%); packet loss handled or escalated by default.",
            "Fine-tuned model adopted only if it passes the gates in Section 14.",
            "Zero executed actions without an approval record; every action reversible or escalated.",
            "Human study: measurable change in time to root cause and accuracy with the copilot.",
        ]
    )
    h2("Risks and mitigations")
    table(
        [
            ["Risk", "Mitigation"],
            [
                "Live cluster too heavy for laptops",
                "Small kind cluster; SJSU HPC or a cloud VM for long runs",
            ],
            [
                "Fine-tuning gives no gain",
                "Clear gates; keep the base model and report the negative result",
            ],
            [
                "Too few human-study participants",
                "Recruit early; within-subject design; pilot with classmates",
            ],
            [
                "Detected onset lowers accuracy",
                "Report both clocks; tune detection on other suites, test on RE2-OB",
            ],
        ],
        [2.6, 4.3],
    )
    h1("Requested feedback")
    numbered(
        [
            "Is the 295B scope (live system, safe action, fine-tuning, human study) right-sized for one semester?",
            "Any preference for the human-study design or participant pool?",
            "If time runs short, should we prioritise breadth (all 9 suites) or depth (live cluster)?",
        ]
    )


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont(g.BODY, 8)
    canvas.setFillColor(g.GREY)
    canvas.drawString(0.8 * inch, 0.5 * inch, "CMPE 295A Report · Incident Copilot")
    canvas.drawRightString(letter[0] - 0.8 * inch, 0.5 * inch, f"Page {doc.page}")
    canvas.restoreState()


def main() -> None:
    front()
    contents()
    work_done()
    flow()
    architecture()
    correlation()
    ai_engine()
    planner()
    evaluation()
    gao_report()
    surveys()
    model_selection()
    fine_tuning()
    prototype()
    plan_295b()
    doc = g.Guide(
        str(OUT),
        pagesize=letter,
        leftMargin=0.8 * inch,
        rightMargin=0.8 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.85 * inch,
        title="CMPE 295A Report · Incident Copilot",
        author="CMPE 295A team",
    )
    doc.multiBuild(story, onFirstPage=footer, onLaterPages=footer)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
