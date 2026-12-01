# ruff: noqa: E501
"""Build the short early-prototype report for the advisor (CMPE 295A) with the 295B plan.

    uv run --with reportlab python scripts/build_prototype_report.py

Writes docs/Early_Prototype_Report_295A.pdf. Shares styles with build_guide_pdf.py.
"""

from __future__ import annotations

import sys
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import CondPageBreak, Paragraph, Spacer

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_guide_pdf as g  # noqa: E402
from build_guide_pdf import (  # noqa: E402
    GITHUB,
    LIVE,
    STYLES,
    box,
    bullets,
    h2,
    image,
    numbered,
    p,
    story,
    table,
)

OUT = g.REPO / "docs" / "Early_Prototype_Report_295A.pdf"


def h1(text: str) -> None:
    g.chapter += 1
    story.append(CondPageBreak(2.6 * inch))
    story.append(Spacer(1, 6))
    para = Paragraph(f"{g.chapter}. {text}", STYLES["h1"])
    para.toc_level = 0
    story.append(para)


def header() -> None:
    story.append(Paragraph("Early Prototype Report", STYLES["title"]))
    story.append(
        Paragraph("Agentic Incident-Response Copilot for Production Outages", STYLES["subtitle"])
    )
    story.append(Spacer(1, 10))
    for line in (
        "CMPE 295A · San José State University · December 2026",
        "Charan Sai Gandham · Venkata Satya Charan Naga Deep Patrini · Vishnu Sree Peram",
        "Advisor: Dr. Bertin Cordova-Diba",
    ):
        story.append(Paragraph(line, STYLES["center"]))
    story.append(Spacer(1, 10))
    table(
        [
            ["Try the prototype", "Where"],
            ["Public demo (no install, works on any device)", LIVE],
            ["Source code (pull request #3)", GITHUB],
            [
                "Run locally with the live LLM",
                "make data, then make web, then open http://127.0.0.1:8090",
            ],
            ["Full plain-English guide (52 pages)", "docs/Incident_Copilot_Explained.pdf"],
        ],
        [2.6, 4.3],
    )


def summary() -> None:
    h1("Summary")
    p(
        "Our early prototype runs <b>real outages</b> from the public RCAEval RE2-OB benchmark (Online Boutique) "
        "through the complete copilot pipeline: <b>alert → LLM investigation with cited evidence → ranked root "
        "cause → playbook remedy → human approval → restricted dry-run execution → verification → feedback loop</b>. "
        "Every team member's components are on this one path, and each piece has preliminary data."
    )
    table(
        [
            ["Measure", "Result"],
            ["Best official baseline (N-Sigma), 90 cases, AC@1", "0.79 [95% CI 0.70–0.87]"],
            [
                "Our LLM agent (local Qwen3-4B), 30 cases, AC@1",
                "0.93, 100% valid tool calls, 8.3 s and $0 per incident",
            ],
            ["Planner: first plan targets the true service", "93%"],
            ["Planner + feedback loop: resolved within 1 / 2 / 3 approvals", "93% / 97% / 100%"],
            [
                "Unsafe actions executed without approval",
                "0 (enforced by the approval gate and allowlist)",
            ],
        ],
        [3.6, 3.3],
    )
    box(
        "Honest limits",
        "The agent's lead over N-Sigma on the same 30 cases (+0.10) is not yet statistically significant. All "
        "numbers use the known fault start time (oracle onset). Execution is dry-run and recovery is simulated "
        "from the benchmark label. These are the first items of the 295B plan (Section 6).",
        "honest",
    )


def core() -> None:
    h1("Core project functionality")
    p(
        "The prototype demonstrates every stage of the copilot on 30 real incidents (one per service × fault type):"
    )
    table(
        [
            ["Stage", "What the prototype does", "Real or simulated"],
            [
                "Detect",
                "Opens an incident from metric changes and error logs; shows symptoms, service map and signal charts",
                "Real benchmark telemetry",
            ],
            [
                "Investigate",
                "Qwen3-4B runs a bounded ReAct loop with 3 read-only tools (metrics, logs, topology), max 12 calls",
                "Real LLM (live on laptop; recorded runs on the public site)",
            ],
            [
                "Diagnose",
                "Ranked suspects; every claim cites evidence ids; checks for invalid calls, invented services, unsupported claims",
                "Real",
            ],
            [
                "Plan",
                "Maps (top suspect, fault type) to the remediation playbook: one primary remedy plus alternatives for ranks 2–3",
                "Real",
            ],
            [
                "Approve",
                "Operator name, reason and explicit confirmation required; append-only audit trail",
                "Real",
            ],
            [
                "Execute",
                "Allowlisted executor refuses anything without approval, off-allowlist or outside the namespace",
                "Dry-run (no cluster writes)",
            ],
            [
                "Verify + feedback",
                "Failed remedy rules the service out; planner proposes the next suspect; new approval; escalate when exhausted",
                "Recovery simulated from the benchmark label",
            ],
        ],
        [1.0, 4.0, 1.9],
    )
    image(
        "live_feedback_loop.png",
        "Public demo: the first remedy failed, so the planner proposes re-plan #2 for the next suspect, which needs a new approval",
    )


def basis() -> None:
    h1("A basis for broadening functionality in 295B")
    p(
        "Each component was built behind an interface so that 295B extends it rather than rewrites it:"
    )
    table(
        [
            ["Extension point in the prototype", "What 295B plugs in"],
            [
                "Telemetry Access Layer returns Prometheus-shaped data from a replay backend",
                "A live Prometheus / Loki / Tempo backend on the kind cluster, with no change to the agent",
            ],
            [
                "Clock source is explicit (oracle onset today)",
                "Detected onset from the onset detector (C1)",
            ],
            [
                "OpenAI-compatible LLM client (MLX, Ollama, vLLM)",
                "Fine-tuned Qwen3 models on SJSU HPC and hosted models for the model bake-off",
            ],
            [
                "Executor has a dry-run path and a stubbed live path",
                "kubectl actions on the kind cluster with Chaos Mesh faults and real SLO verification",
            ],
            [
                "Playbook is a YAML table",
                "New entries (e.g. network-error handling for packet loss) without code changes",
            ],
            ["In-memory approval gate and audit log", "PostgreSQL incident and audit store"],
            [
                "Scoring with CIs and paired bootstrap (eval/rcaeval)",
                "All nine RCAEval suites, detected-onset re-runs, HolmesGPT comparison, human study",
            ],
        ],
        [3.3, 3.6],
    )


def integration() -> None:
    h1("Integration of work from each team member")
    p("One incident passes through every member's components in order:")
    table(
        [
            ["Step", "Component", "Built by"],
            [
                "1. Fault and telemetry",
                "Kind / Online Boutique / Chaos Mesh testbed design, telemetry gateway, event schema, fault scenarios",
                "Charan Sai Gandham",
            ],
            [
                "2. Safe data access",
                "Telemetry Access Layer and RCAEval replay with leakage tests",
                "Naga Charan Patrini",
            ],
            [
                "3. Diagnosis",
                "LLM agent, tools and baselines (N1–N3); correlation engine",
                "Naga Charan Patrini",
            ],
            ["4. Remedy", "Remediation playbook and planner, feedback loop", "Vishnu Sree Peram"],
            ["5. Human control", "Approval gate and audit trail", "Vishnu Sree Peram"],
            ["6. Action", "Allowlisted executor (dry-run)", "Vishnu Sree Peram"],
            [
                "7. Measurement",
                "Scoring interface (AC@k, CIs, paired bootstrap), planner experiment",
                "Peram (interface), Patrini (runs)",
            ],
            [
                "8. Operator view",
                "Web console tying all steps together; public static deployment",
                "Naga Charan Patrini",
            ],
        ],
        [1.5, 3.8, 1.6],
    )
    p(
        "The integration is tested automatically: 77 tests (including leakage tests and end-to-end web-session tests) pass in CI."
    )


def contributions() -> None:
    h1("Contribution of each team member")
    table(
        [
            ["Member", "Contributions to the early prototype"],
            [
                "Charan Sai Gandham",
                "Kind cluster with Online Boutique and Chaos Mesh; observability stack and telemetry gateway; shared event schema; "
                "pod-crash and cpu-stress fault scenarios. In progress: fault-onset detection (C1) and HPC bring-up for open models (C3).",
            ],
            [
                "Venkata Satya Charan Naga Deep Patrini",
                "N1: official RCAEval baselines on 90 cases with confidence intervals, and the BARO 0.30 → 0.14 explanation. "
                "N2: Telemetry Access Layer with clock, anonymised ids and leakage tests. N3: local LLM agent (Qwen3-4B), "
                "tools, bounded ReAct loop, 30-case run. Web console, public demo, planner experiment runs.",
            ],
            [
                "Vishnu Sree Peram",
                "Remediation playbook (10 entries) and planner with alternatives and the feedback loop; approval gate with audit "
                "log; allowlisted dry-run executor; evaluation interface design (scoring and splits, implemented with Patrini) and the evaluation-methods matrix.",
            ],
        ],
        [1.9, 5.0],
    )


def plan_295b() -> None:
    h1("Plan for CMPE 295B")
    p(
        "<b>Goal for 295B:</b> move from replayed benchmark incidents to a live, measured copilot, and answer the research question: does the copilot make operators faster and more correct, and what happens when it is wrong?"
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
                "Explicit fault-type label and network signals (fixes packet loss); semantic evidence verifier; calibrated confidence; hosted-model bake-off",
                "Patrini",
            ],
            [
                "Fine-tuning",
                "QLoRA on verified trajectories from Sock Shop and Train Ticket, then DPO on caller/callee mistakes; Online Boutique held out; SJSU HPC",
                "Patrini (lead), Gandham (HPC)",
            ],
            [
                "Evaluation",
                "All nine RCAEval suites, detected-onset re-runs, HolmesGPT comparison, end-to-end time to recovery",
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
                "Approved action changes the kind cluster and verification confirms recovery; audit in PostgreSQL",
            ],
            [
                "6–10",
                "AI improvements + fine-tuning",
                "Fault-type accuracy above 70% on RE2-OB; fine-tuned model passes the gates below or is documented as not adopted",
            ],
            [
                "8–12",
                "Full evaluation",
                "Results on all nine suites with CIs; comparison with HolmesGPT and the best baseline",
            ],
            [
                "10–14",
                "Human study",
                "Study protocol approved, sessions run, time-to-root-cause and accuracy compared",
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
            "Agent AC@1 above the best baseline on RE2-OB <b>with detected onset</b>, with a confidence interval that excludes zero on the larger test set.",
            "Fault-type accuracy ≥ 70% (today 57%); packet loss handled or escalated by default.",
            "Fine-tuned model adopted only if +0.05 AC@1 on held-out cases, ≥ 99% valid tool calls, ≥ 90% semantically supported claims, latency ≤ 1.5× base.",
            "Zero executed actions without an approval record; every action reversible or escalated.",
            "Human study: measurable change in time to root cause and accuracy with the copilot.",
        ]
    )
    h2("Main risks and how we handle them")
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
                "Too few participants for the human study",
                "Recruit early; within-subject design; pilot with classmates",
            ],
            [
                "Detected onset lowers accuracy",
                "Report both clocks; tune detection on other suites, test on RE2-OB",
            ],
        ],
        [2.6, 4.3],
    )


def closing() -> None:
    h1("Requested feedback")
    numbered(
        [
            "Is the 295B scope (live system, safe action, fine-tuning, human study) right-sized for one semester?",
            "Any preference for the human-study design or participant pool?",
            "Should we prioritise breadth (all nine suites) or depth (live cluster) if time runs short?",
        ]
    )


def main() -> None:
    header()
    summary()
    core()
    basis()
    integration()
    contributions()
    plan_295b()
    closing()
    doc = g.Guide(
        str(OUT),
        pagesize=letter,
        leftMargin=0.8 * inch,
        rightMargin=0.8 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.85 * inch,
        title="Early Prototype Report · CMPE 295A",
        author="CMPE 295A team",
    )
    doc.multiBuild(story, onFirstPage=footer, onLaterPages=footer)
    print(f"Wrote {OUT}")


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont(g.BODY, 8)
    canvas.setFillColor(g.GREY)
    canvas.drawString(
        0.8 * inch, 0.5 * inch, "Early Prototype Report · Incident Copilot · CMPE 295A"
    )
    canvas.drawRightString(letter[0] - 0.8 * inch, 0.5 * inch, f"Page {doc.page}")
    canvas.restoreState()


if __name__ == "__main__":
    main()
