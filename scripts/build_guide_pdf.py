# ruff: noqa: E501
"""Build the plain-English, start-to-finish project guide as a PDF.

    uv run --with reportlab python scripts/build_guide_pdf.py

Writes docs/Incident_Copilot_Explained.pdf.
"""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    CondPageBreak,
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

REPO = Path(__file__).resolve().parents[1]
FIG = REPO / "docs" / "figures"
OUT = REPO / "docs" / "Incident_Copilot_Explained.pdf"
LIVE = "https://charan0512-incident-copilot.static.hf.space"
GITHUB = (
    "https://github.com/PeramVishnuSree/Agentic-incident-response-copilot-for-production-outages"
)

FONTS = Path("/System/Library/Fonts/Supplemental")
if (FONTS / "Arial.ttf").exists():
    pdfmetrics.registerFont(TTFont("Body", str(FONTS / "Arial.ttf")))
    pdfmetrics.registerFont(TTFont("Body-Bold", str(FONTS / "Arial Bold.ttf")))
    pdfmetrics.registerFont(TTFont("Body-Italic", str(FONTS / "Arial Italic.ttf")))
    pdfmetrics.registerFont(TTFont("Body-BoldItalic", str(FONTS / "Arial Bold Italic.ttf")))
    pdfmetrics.registerFontFamily(
        "Body", normal="Body", bold="Body-Bold", italic="Body-Italic", boldItalic="Body-BoldItalic"
    )
    BODY, BOLD = "Body", "Body-Bold"
else:
    BODY, BOLD = "Helvetica", "Helvetica-Bold"

NAVY = colors.HexColor("#0B1F3A")
TEAL = colors.HexColor("#007C7A")
INDIGO = colors.HexColor("#4F46E5")
LIGHT = colors.HexColor("#EEF3F8")
GREY = colors.HexColor("#5B6577")

STYLES = {
    "body": ParagraphStyle("body", fontName=BODY, fontSize=10.5, leading=15.5, spaceAfter=7),
    "h1": ParagraphStyle(
        "h1", fontName=BOLD, fontSize=20, leading=25, textColor=NAVY, spaceAfter=10
    ),
    "h2": ParagraphStyle(
        "h2",
        fontName=BOLD,
        fontSize=13.5,
        leading=18,
        textColor=TEAL,
        spaceBefore=10,
        spaceAfter=5,
        keepWithNext=1,
    ),
    "part": ParagraphStyle(
        "part", fontName=BOLD, fontSize=30, leading=36, textColor=NAVY, alignment=TA_CENTER
    ),
    "partsub": ParagraphStyle(
        "partsub", fontName=BODY, fontSize=13, leading=19, textColor=GREY, alignment=TA_CENTER
    ),
    "bullet": ParagraphStyle(
        "bullet",
        fontName=BODY,
        fontSize=10.5,
        leading=15,
        leftIndent=16,
        bulletIndent=4,
        spaceAfter=3,
    ),
    "cell": ParagraphStyle("cell", fontName=BODY, fontSize=9, leading=12),
    "cellhead": ParagraphStyle(
        "cellhead", fontName=BOLD, fontSize=9, leading=12, textColor=colors.white
    ),
    "caption": ParagraphStyle(
        "caption",
        fontName="Body-Italic" if BODY == "Body" else "Helvetica-Oblique",
        fontSize=8.5,
        leading=11,
        textColor=GREY,
        alignment=TA_CENTER,
        spaceAfter=10,
    ),
    "box": ParagraphStyle("box", fontName=BODY, fontSize=10, leading=14.5),
    "boxtitle": ParagraphStyle("boxtitle", fontName=BOLD, fontSize=10.5, leading=14),
    "code": ParagraphStyle(
        "code", fontName="Courier", fontSize=8.6, leading=11.5, textColor=colors.HexColor("#E2E8F0")
    ),
    "title": ParagraphStyle(
        "title", fontName=BOLD, fontSize=30, leading=37, textColor=NAVY, alignment=TA_CENTER
    ),
    "subtitle": ParagraphStyle(
        "subtitle", fontName=BODY, fontSize=14, leading=20, textColor=TEAL, alignment=TA_CENTER
    ),
    "center": ParagraphStyle("center", fontName=BODY, fontSize=11, leading=16, alignment=TA_CENTER),
    "toc1": ParagraphStyle("toc1", fontName=BODY, fontSize=10.5, leading=15, leftIndent=8),
    "toc0": ParagraphStyle(
        "toc0", fontName=BOLD, fontSize=11.5, leading=18, textColor=NAVY, spaceBefore=6
    ),
}

story: list = []
chapter = 0


class Guide(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and hasattr(flowable, "toc_level"):
            key = f"h{id(flowable)}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(
                flowable.getPlainText(), key, level=flowable.toc_level, closed=False
            )
            self.notify("TOCEntry", (flowable.toc_level, flowable.getPlainText(), self.page, key))


def on_page(canvas, doc):
    if doc.page == 1:
        return
    canvas.saveState()
    canvas.setFont(BODY, 8)
    canvas.setFillColor(GREY)
    canvas.drawString(0.8 * inch, 0.5 * inch, "Incident Copilot · explained from start to finish")
    canvas.drawRightString(letter[0] - 0.8 * inch, 0.5 * inch, f"Page {doc.page}")
    canvas.setStrokeColor(LIGHT)
    canvas.line(0.8 * inch, 0.65 * inch, letter[0] - 0.8 * inch, 0.65 * inch)
    canvas.restoreState()


def part(title: str, subtitle: str) -> None:
    story.append(PageBreak())
    story.append(Spacer(1, 2.6 * inch))
    para = Paragraph(title, STYLES["part"])
    para.toc_level = 0
    story.append(para)
    story.append(Spacer(1, 12))
    story.append(Paragraph(subtitle, STYLES["partsub"]))


def h1(text: str) -> None:
    global chapter
    chapter += 1
    story.append(PageBreak())
    para = Paragraph(f"{chapter}. {text}", STYLES["h1"])
    para.toc_level = 1
    story.append(para)


def h2(text: str) -> None:
    story.append(CondPageBreak(2.0 * inch))
    story.append(Paragraph(text, STYLES["h2"]))


def p(text: str) -> None:
    story.append(Paragraph(text, STYLES["body"]))


def bullets(items: list[str]) -> None:
    for item in items:
        story.append(Paragraph(item, STYLES["bullet"], bulletText="•"))
    story.append(Spacer(1, 4))


def numbered(items: list[str]) -> None:
    for i, item in enumerate(items, 1):
        story.append(Paragraph(item, STYLES["bullet"], bulletText=f"{i}."))
    story.append(Spacer(1, 4))


def table(rows: list[list[str]], widths: list[float]) -> None:
    data = [
        [Paragraph(str(c), STYLES["cellhead" if r == 0 else "cell"]) for c in row]
        for r, row in enumerate(rows)
    ]
    t = Table(data, colWidths=[w * inch for w in widths], repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C9D3E0")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    style += [("BACKGROUND", (0, r), (-1, r), LIGHT) for r in range(2, len(rows), 2)]
    t.setStyle(TableStyle(style))
    story.append(KeepTogether([t]) if len(rows) <= 8 else t)
    story.append(Spacer(1, 10))


def box(title: str, text: str, kind: str = "simple") -> None:
    fill, edge = {
        "simple": ("#E8F6F5", TEAL),
        "note": ("#FFF7E6", colors.HexColor("#D97706")),
        "honest": ("#FDECEC", colors.HexColor("#DC2626")),
        "try": ("#EEF0FF", INDIGO),
    }[kind]
    content = [Paragraph(title, STYLES["boxtitle"]), Spacer(1, 3)]
    for chunk in text.split("\n\n"):
        content.append(Paragraph(chunk, STYLES["box"]))
        content.append(Spacer(1, 3))
    t = Table([[content]], colWidths=[6.9 * inch])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(fill)),
                ("LINEBEFORE", (0, 0), (0, -1), 3, edge),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(KeepTogether([t, Spacer(1, 10)]))


def code(text: str) -> None:
    t = Table([[Preformatted(text, STYLES["code"])]], colWidths=[6.9 * inch])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#0F172A")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(KeepTogether([t, Spacer(1, 10)]))


def image(name: str, caption: str, width: float = 6.9) -> None:
    path = FIG / name
    if not path.exists():
        return
    img = Image(str(path))
    ratio = img.imageHeight / img.imageWidth
    img.drawWidth, img.drawHeight = width * inch, width * inch * ratio
    story.append(KeepTogether([img, Spacer(1, 4), Paragraph(caption, STYLES["caption"])]))


# ---------------------------------------------------------------- front matter


def cover() -> None:
    story.append(Spacer(1, 1.7 * inch))
    story.append(Paragraph("Agentic Incident-Response Copilot", STYLES["title"]))
    story.append(Paragraph("for Production Outages", STYLES["title"]))
    story.append(Spacer(1, 16))
    story.append(
        Paragraph(
            "The whole project explained in simple English, from the idea to the live demo",
            STYLES["subtitle"],
        )
    )
    story.append(Spacer(1, 40))
    for line in (
        "CMPE 295A · San José State University",
        "Charan Sai Gandham · Venkata Satya Charan Naga Deep Patrini · Vishnu Sree Peram",
        "Advisor: Dr. Bertin Cordova-Diba",
        "December 2026",
    ):
        story.append(Paragraph(line, STYLES["center"]))
    story.append(Spacer(1, 40))
    story.append(
        Paragraph(
            f'<b>Live demo (open in any browser):</b><br/><font color="#4F46E5">{LIVE}</font>',
            STYLES["center"],
        )
    )


def how_to_read() -> None:
    story.append(PageBreak())
    story.append(Paragraph("How to read this guide", STYLES["h1"]))
    p(
        "This guide explains everything we built and measured, in plain English. You do not need to "
        "read it in order. If you only have ten minutes, read Chapter 1 (the one-page summary), "
        "Chapter 9 (the website tour) and Chapter 27 (questions the professor may ask)."
    )
    p("Coloured boxes help you find the important parts quickly:")
    box(
        "In simple words",
        "A short, everyday explanation of a technical idea. If a paragraph feels hard, read the green box first.",
        "simple",
    )
    box("Good to know", "Extra detail that helps but is not essential.", "note")
    box(
        "Honest limit",
        "Something our results do not prove yet. The professor values honesty, so we say these openly.",
        "honest",
    )
    box("Try it yourself", "Something you can click or run to see it with your own eyes.", "try")
    p("The guide has five parts:")
    table(
        [
            ["Part", "What it covers", "Chapters"],
            ["A. The idea", "The problem, our solution, and the words you need", "1–4"],
            [
                "B. How it works",
                "Data, architecture, flow, and every component in detail",
                "5–8",
            ],
            [
                "C. The demo",
                "The website, two full walkthroughs, the public link, running it yourself",
                "9–14",
            ],
            [
                "D. The proof",
                "How we test, all results, mistakes we fixed, model choice, fine-tuning, literature, limits",
                "15–21",
            ],
            [
                "E. The project work",
                "Everything we did, the professor's requests, team, code, Git, Q&amp;A, next steps",
                "22–28",
            ],
        ],
        [1.4, 4.4, 1.1],
    )


def contents() -> None:
    story.append(PageBreak())
    story.append(Paragraph("Contents", STYLES["h1"]))
    toc = TableOfContents()
    toc.levelStyles = [STYLES["toc0"], STYLES["toc1"]]
    toc.dotsMinLevel = 1
    story.append(toc)


# ---------------------------------------------------------------- part A


def ch_summary() -> None:
    h1("The whole project on one page")
    box(
        "In simple words",
        "Big websites are made of many small programs that talk to each other. When one of them breaks, "
        "everything around it starts to look broken too, and engineers waste a lot of time finding the "
        "real culprit. We built an <b>AI assistant</b> that does the detective work, shows its evidence, "
        "suggests a <b>safe, pre-approved fix</b>, and <b>waits for a human to say yes</b> before doing anything.",
    )
    h2("What the copilot does, in seven steps")
    numbered(
        [
            "<b>Notices</b> that something is wrong (an alert: numbers like CPU or response time jumped).",
            "<b>Investigates</b> with a small AI model (Qwen3-4B) that runs on a laptop. It can only <i>read</i> data, using three tools, at most 12 times.",
            "<b>Reports</b> a ranked list of suspects (#1, #2, #3). Every claim must point to the evidence it came from (E1, E2, …).",
            "<b>Plans</b> a fix by looking up the top suspect and the type of problem in a playbook, a fixed table of known-safe actions.",
            "<b>Asks a human.</b> The operator reads the evidence and clicks Approve or Reject, with their name and a reason.",
            "<b>Executes</b> only allowlisted actions, in a safe practice mode (dry-run) in this prototype.",
            "<b>Checks</b> whether things recovered. If not, that suspect is ruled out and the next suspect gets a new plan, which again needs approval (the feedback loop).",
        ]
    )
    h2("The key results")
    table(
        [
            ["What we measured", "Result", "What it means"],
            [
                "Best traditional method (N-Sigma), 90 real failures",
                "0.79",
                "Finds the true broken service first in 79% of cases",
            ],
            [
                "Our AI agent, 30 real failures",
                "0.93",
                "Finds it first in 93% of cases; 100% valid tool use; about 8 seconds; $0",
            ],
            [
                "Planner: first fix aimed at the right service",
                "93%",
                "28 of 30 incidents",
            ],
            [
                "Planner + feedback loop: fixed within 3 approvals",
                "100%",
                "Every incident resolved within three human approvals",
            ],
            [
                "Choosing the right <i>type</i> of fix",
                "57%",
                "Our weakest point; we know why and how to improve it",
            ],
        ],
        [2.6, 0.8, 3.5],
    )
    box(
        "Honest limit",
        "The AI's lead over N-Sigma on the same 30 cases (0.93 vs 0.83) is not yet statistically "
        "significant. All numbers assume we know when the failure started, so they are best-case numbers.",
        "honest",
    )
    h2("What you can show")
    bullets(
        [
            f"<b>Public website:</b> {LIVE} — works on any phone or laptop, even when our computers are off.",
            "<b>Local website with the live AI:</b> <font face='Courier'>make web</font> then open http://127.0.0.1:8090.",
            f"<b>Code:</b> {GITHUB} (pull request #3).",
            "<b>Word guide and this PDF</b> in the docs folder; the advisor report PDF in 295A_Design_Validation.",
        ]
    )


def ch_problem() -> None:
    h1("The problem we are solving")
    p(
        "Modern applications are not one big program. They are split into many small services, called "
        "<b>microservices</b>, that call each other over the network. We use Google's demo shop "
        "<b>Online Boutique</b>, which has about a dozen: frontend (the web page), cart, checkout, payment, "
        "currency, product catalog, recommendations, email, shipping, ads, and a Redis cache for the cart."
    )
    box(
        "In simple words",
        "Think of a restaurant kitchen. The waiter (frontend) depends on the cook (checkout), who depends "
        "on the fridge (database) and the cashier (payment). If the fridge breaks, the cook is slow, the "
        "waiter is slow, and customers complain to everyone. The manager must find out that the "
        "<i>fridge</i> is the real problem, not the waiter. That detective work is called "
        "<b>root cause analysis (RCA)</b>.",
    )
    h2("Why finding the root cause is hard")
    bullets(
        [
            "<b>Alert storms.</b> One failure triggers dozens of alarms across many services at once.",
            "<b>Victims look like culprits.</b> A service waiting on a slow neighbour looks just as slow as the neighbour.",
            "<b>Too much data.</b> Thousands of measurements, millions of log lines, and records of every request.",
            "<b>Fixing is risky.</b> Restarting the wrong service can make the outage worse.",
            "<b>Time is money.</b> Every minute of outage costs revenue and trust.",
        ]
    )
    h2("Our approach")
    p(
        "Let an AI do the boring, fast part (reading lots of data and narrowing down suspects), but keep "
        "the dangerous part (changing the live system) in human hands. Four rules make this safe:"
    )
    numbered(
        [
            "The AI can <b>only read</b>. It has no tool that can change anything.",
            "The AI must <b>show its evidence</b>, so a human can check it.",
            "Fixes come only from a <b>playbook</b> of known-safe actions. The AI never invents commands.",
            "A <b>human approves every change</b>, and every decision is written to an audit trail.",
        ]
    )


def ch_solution() -> None:
    h1("Our solution in one picture")
    p(
        "The professor asked us to show two different diagrams: the <b>system architecture</b> (what "
        "parts exist) and the <b>processing flow</b> (what happens over time). Here is the flow, because "
        "it tells the story best. Chapters 6 and 7 explain both diagrams in detail."
    )
    image(
        "processing_flow.png",
        "Processing flow: from alert to resolution, including the feedback loop",
    )
    table(
        [
            ["Step", "Who does it", "What happens", "Can it change the system?"],
            ["Alert", "Monitoring", "Numbers jump; an incident opens", "No"],
            ["Investigate", "AI agent", "Reads metrics, logs, service map", "No (read-only tools)"],
            ["Report", "AI agent", "Ranked suspects with evidence", "No"],
            ["Plan", "Planner", "Looks up a safe fix in the playbook", "No"],
            ["Approve", "Human", "Reads evidence, approves or rejects", "No"],
            [
                "Execute",
                "Executor",
                "Runs the approved, allowlisted action",
                "Yes, only here (dry-run now)",
            ],
            ["Verify", "Verifier / human", "Did it recover? If not, feedback loop", "No"],
        ],
        [0.9, 1.2, 2.9, 1.9],
    )


def ch_glossary() -> None:
    h1("Words you need to know")
    p("You will see these words throughout the guide and the website.")
    table(
        [
            ["Word", "Simple meaning"],
            [
                "Microservice",
                "One small program in a bigger application (for example, the cart service).",
            ],
            ["Incident / outage", "A period when the application is broken or slow for users."],
            ["Telemetry", "Data a running system produces about itself: metrics, logs and traces."],
            [
                "Metric",
                "A number measured over time, like CPU use, memory, or response time (latency).",
            ],
            ["Log", "A line of text a program writes, like 'error: timeout talking to payment'."],
            ["Trace", "A record of one user request travelling from service to service."],
            ["Service map (topology)", "Who calls whom. Built from traces."],
            ["Root cause", "The service where the problem actually started."],
            [
                "Fault type",
                "The kind of problem: cpu, mem (memory), disk, socket (too many connections), delay (slow network), loss (lost network packets).",
            ],
            [
                "z-score",
                "How unusual a number is now compared with before. z = 2 is a little unusual; z = 100 is a huge jump.",
            ],
            [
                "LLM",
                "Large language model, the kind of AI behind ChatGPT. We use a small open one, Qwen3-4B.",
            ],
            [
                "Agent",
                "An AI that can use tools, read the results, and decide what to look at next.",
            ],
            [
                "ReAct",
                "'Reason + Act': think, use a tool, read the answer, think again, until done.",
            ],
            [
                "Tool call",
                "One request the agent makes, like 'give me the metrics for checkoutservice'.",
            ],
            [
                "Evidence id (E1, E2…)",
                "A label on each tool result. Claims must cite these so humans can check them.",
            ],
            [
                "Playbook",
                "A fixed table of known-safe fixes, like 'CPU problem → raise CPU limit'.",
            ],
            [
                "Allowlist",
                "The short list of actions the executor is allowed to run. Anything else is refused.",
            ],
            ["Dry-run", "Practice mode: prints exactly what it would do, but changes nothing."],
            [
                "Audit trail",
                "A permanent, time-stamped record of every step and every human decision.",
            ],
            [
                "Feedback loop",
                "If a fix does not work, rule that suspect out and try the next one, with a new approval.",
            ],
            ["Benchmark", "A public dataset with known answers, used to score methods fairly."],
            [
                "AC@1",
                "'Accuracy at 1': share of incidents where the true cause is ranked first. AC@3: in the top 3.",
            ],
            ["Avg@5", "Average of AC@1 to AC@5. Rewards putting the true cause near the top."],
            [
                "95% confidence interval (CI)",
                "The range the true score probably lies in, given we only tested a limited number of cases.",
            ],
            [
                "Bootstrap",
                "A way to compute that range: re-score many random re-samples of the cases.",
            ],
            [
                "Baseline",
                "An existing method we compare against. Our AI must beat it to be worth using.",
            ],
            [
                "Oracle onset",
                "We use the known start time of the failure. Real systems must detect it themselves.",
            ],
            [
                "Leakage",
                "Any way the AI could accidentally see the answer. We block it and test for it.",
            ],
            ["Replay", "Playing back recorded data as if it were happening live."],
            [
                "Static website",
                "A website made only of files (no server program). It can be hosted for free.",
            ],
        ],
        [1.8, 5.1],
    )


# ---------------------------------------------------------------- part B


def ch_data() -> None:
    h1("The data: real failures from a public benchmark")
    p(
        "The professor asked for <b>data showing the system would actually work</b>. Instead of making up "
        "our own test cases, we used <b>RCAEval</b> (Pham et al., WWW 2025), a public benchmark of 735 "
        "real fault injections into three microservice applications. Anyone can download it and check our numbers."
    )
    box(
        "In simple words",
        "Researchers ran the shop, deliberately broke one service at a known time, and recorded "
        "everything. Because they wrote down which service they broke, we can score whether our AI "
        "found the right one, like an exam with an answer key.",
    )
    h2("The part we use: RE2-OB (90 failures in Online Boutique)")
    table(
        [
            ["Item", "Details"],
            [
                "Services broken",
                "checkoutservice, currencyservice, emailservice, productcatalogservice, recommendationservice (5)",
            ],
            ["Fault types", "cpu, mem, disk, socket, delay, loss (6)"],
            ["Repetitions", "3 of each combination, so 5 × 6 × 3 = 90 cases"],
            [
                "Files per case",
                "metrics.parquet (numbers over time), logs.parquet, traces.parquet, inject_time.txt (the answer's start time)",
            ],
            [
                "Demo set",
                "The first repetition of each combination: 30 incidents, shown as INC-2401 … INC-2430",
            ],
            ["Size", "About 1 GB for all 90; about 290 MB for the 30 demo cases"],
        ],
        [1.6, 5.3],
    )
    p(
        "In the website the incidents are called INC-2401 to INC-2430, not by their folder names, because "
        "the folder name contains the answer (for example re2ob_checkoutservice_cpu_1). The AI never sees it either."
    )
    box(
        "Good to know",
        "Earlier in the semester we also ran all nine RCAEval suites (735 cases), a window-size sweep "
        "(120 seconds worked best for grouping alerts) and a learned ranker (about 0.89 AC@1 on RE2-OB). "
        "Those results live in eval/artifacts/rcaeval/. The final demo and numbers in this guide focus on RE2-OB.",
        "note",
    )


def ch_architecture() -> None:
    h1("System architecture: the parts and who owns them")
    p(
        "The architecture shows <b>what exists</b>: the building blocks and the walls between them. It "
        "does not show time. (The professor asked us to keep this separate from the flow.)"
    )
    image(
        "system_architecture.png", "System architecture: static components and the safety boundary"
    )
    table(
        [
            ["Component", "What it does, simply", "Owner"],
            [
                "Telemetry gateway and collectors",
                "Collect metrics, logs and events from the live cluster",
                "Gandham",
            ],
            [
                "Telemetry Access Layer (TAL)",
                "The only door to the data. Read-only, hides the answer, never shows the future",
                "Patrini",
            ],
            [
                "Correlation engine",
                "Groups related alerts into one incident and ranks suspects without AI",
                "Patrini",
            ],
            [
                "RCA agent (AI engine)",
                "The AI detective: uses read-only tools, returns ranked suspects with evidence",
                "Patrini",
            ],
            [
                "Remediation planner",
                "Turns the diagnosis into a playbook fix, with alternatives and the feedback loop",
                "Peram",
            ],
            ["Approval service", "Records the human's yes/no, name, reason and time", "Peram"],
            [
                "Executor",
                "The only part that can change the system. Allowlisted actions only; dry-run now",
                "Peram",
            ],
            [
                "Web console",
                "The website operators use to follow and control all of the above",
                "Patrini",
            ],
        ],
        [2.0, 4.0, 0.9],
    )
    box(
        "In simple words",
        "Everything before the approval step can only <i>look</i>. Only the executor can <i>touch</i>, and it "
        "refuses unless there is an approval record, the action is on the allowlist, and the target is in "
        "the allowed namespace (online-boutique). That is our safety wall.",
    )


def ch_flow() -> None:
    h1("Processing flow: what happens, step by step")
    p("This is the runtime story of one incident. The numbers match the boxes on the website.")
    numbered(
        [
            "<b>Alert.</b> The system compares the last 10 minutes with the 10 minutes before. Big changes and error logs open an incident. The website shows the strongest changes and the frontend response time.",
            "<b>Investigate.</b> The AI gets an anonymous incident id and the current time. It usually starts with an overview of the most-changed metrics, then looks closely at 2–3 suspect services, their logs, and the service map.",
            "<b>Report.</b> It returns a ranked list (top_services) and short claims, each citing evidence ids.",
            "<b>Plan.</b> The planner takes suspect #1, works out the fault type from the metrics the AI cited, and looks up the playbook. It shows <b>one main fix</b> plus <b>alternatives</b> for suspects #2 and #3.",
            "<b>Approve.</b> A human must type their name and a reason and tick 'I reviewed the evidence'. Or they can reject.",
            "<b>Execute.</b> The executor checks the approval and the allowlist, then runs the action (dry-run here).",
            "<b>Verify.</b> Did the service recover? If yes, the incident is resolved.",
            "<b>Feedback loop.</b> If it did not recover, or the human rejected the plan, that suspect is ruled out and the planner proposes a fix for the next suspect, which needs a <b>new approval</b>. When suspects run out, it escalates to a human engineer.",
        ]
    )
    h2("The professor's flow questions, answered")
    table(
        [
            ["Professor asked", "Our answer"],
            [
                "Does the planner suggest one remedy or several?",
                "One main remedy for suspect #1, plus alternatives for #2 and #3 shown side by side. The human approves one at a time.",
            ],
            [
                "How do you go from top-k suspects with confidence to remedies?",
                "The fault type comes from the evidence (which metric of the top suspect jumped). Fault type → playbook row → action, parameters, risk, undo. Unknown → escalate.",
            ],
            [
                "What if the remedy does not solve the problem?",
                "Verification fails → that service is ruled out → the next suspect's fix is proposed → new approval. Measured: 100% resolved within 3 approvals on 30 incidents.",
            ],
            [
                "Is there a feedback loop?",
                "Yes. It is drawn in the flow diagram, built into the planner, and you can click through it on the website.",
            ],
            [
                "Separate architecture from processing flow.",
                "Done: two separate figures (Chapters 6 and 7), also on the website's Architecture page.",
            ],
        ],
        [2.4, 4.5],
    )
    box(
        "Good to know",
        "Incident status on the website moves like this: <b>detected → investigating → awaiting approval → "
        "verifying → resolved</b>. Side exits: <b>rejected</b> (human said no) and <b>escalated</b> (no safe automatic action left).",
        "note",
    )


def ch_components() -> None:
    h1("Every component in detail")

    h2("8.1 Telemetry Access Layer (TAL): the safe door to the data")
    p(
        "The AI never opens data files directly. It asks the TAL, which behaves like a real monitoring "
        "system. For the benchmark, the TAL is the RCAEvalReplay class in libs/telemetry_access."
    )
    bullets(
        [
            "<b>Anonymous name.</b> Each incident is called replay-&lt;random letters&gt;. The real folder name (which contains the answer) is never shown.",
            "<b>A clock.</b> 'Now' is set to the fault start + 5 minutes. Nothing after 'now' can be read, just like real life.",
            "<b>Familiar format.</b> Metrics come back in the same shape as Prometheus (the standard monitoring tool), so in 295B we can plug in a live Prometheus without changing the AI.",
            "<b>Fixed data problems:</b> different time units (seconds, milliseconds, microseconds, nanoseconds) are normalised; log and trace lines are mapped to the right service; the service map is built only from traces seen before 'now'.",
            "<b>Leakage tests</b> run automatically on real cases. They check that no future data, case name, service/fault label or the word 'inject' can ever reach the AI.",
        ]
    )
    box(
        "In simple words",
        "It is like giving a detective a case file with the suspect's name blacked out and no pages from the future. "
        "If the detective still names the culprit, it was real detective work, not cheating.",
    )

    h2("8.2 The three read-only tools")
    table(
        [
            ["Tool", "What it gives back"],
            [
                "get_metrics(service, start, end)",
                "For each metric: the average now versus the same length of time before, as a z-score. With no service, it returns the 12 most-changed metrics across all services (the overview).",
            ],
            [
                "search_logs(service, pattern, start, end)",
                "How many log lines match (for example 'error|timeout') now versus before, per service, plus the most common messages.",
            ],
            ["get_topology()", "The list of services and who calls whom."],
        ],
        [2.4, 4.5],
    )
    p(
        "The tools take a <b>service name</b>, not a metric name, so the AI cannot ask for metrics that do not exist. "
        "We found and fixed one bug: a metric that never changes (for example redis disk activity = 0) has zero "
        "spread, which made the z-score explode to 1,000,000. We now set a small minimum spread."
    )

    h2("8.3 The AI agent (bounded ReAct loop)")
    p(
        "Code: services/rca-agent/rca_agent/llm/react_loop.py. The model is <b>Qwen3-4B</b> (4-bit, about 2.5 GB), "
        "running on a Mac through mlx-lm, with temperature 0 so it gives the same answer each time. The client "
        "speaks the standard OpenAI format, so Ollama, vLLM or a hosted API can be swapped in."
    )
    bullets(
        [
            "<b>Rules:</b> read only through tools; compare recent minutes with the time before; cite evidence ids; at most 12 tool calls; answer as JSON with top_services and claims.",
            "<b>Prompt v2 (the procedure that works):</b> (1) overview of all metrics over the last 10 minutes; (2) drill into the 2–3 services whose <i>own</i> metrics changed most and search their logs; (3) use the service map to tell the culprit from callers that are only slow because they wait on it; (4) rank by how directly each service's own metrics changed.",
            "<b>Safety nets:</b> invalid tool calls, invented service names, claims citing missing evidence, and broken JSON are all detected and counted. If the budget runs out, the agent is forced to answer.",
        ]
    )
    box(
        "Good to know",
        "With the first, simple prompt (v1) the AI copied example services from the prompt and looked at a "
        "60-second window that sat completely inside the failure, so nothing looked unusual. Accuracy was 0.20. "
        "Prompt v2 raised it to 0.80 on the same 5 cases, and 0.93 on 30.",
        "note",
    )

    h2("8.4 Correlation engine and traditional methods (baselines)")
    p(
        "The correlation engine groups alerts that happen close together and are connected in the service "
        "map, then scores services by severity (45%), being upstream (30%) and starting earlier (25%). It works "
        "even if the AI is down. To check whether AI is worth it, we ran the <b>official</b> code of eight published methods:"
    )
    table(
        [
            ["Method", "Idea in one line"],
            [
                "N-Sigma",
                "Rank metrics by how many standard deviations they moved. Simple and strong.",
            ],
            ["BARO", "Bayesian change detection with robust (median-based) scores."],
            ["CIRCA, RCD", "Build a cause-and-effect graph between metrics and search it."],
            ["PDiagnose", "Combines metrics, logs and traces."],
            ["Multi-source BARO, E-Diagnosis", "Further published references."],
            ["Random", "Random order. Anything useful must beat this."],
        ],
        [2.0, 4.9],
    )

    h2("8.5 Remediation planner and the playbook")
    p("Code: services/remediation-planner. The playbook (remediation_playbook.yaml) has ten rows:")
    table(
        [
            ["Id", "Fault", "Main action", "Alternative", "Risk"],
            ["PB-01", "pod crash", "restart_pod", "—", "low"],
            ["PB-02", "cpu", "set_cpu_limit", "scale_deployment", "medium"],
            ["PB-03", "mem", "set_memory_limit", "restart_pod", "medium"],
            ["PB-04", "delay", "restart_pod", "escalate_manual", "medium"],
            ["PB-05", "loss", "escalate_manual", "restart_pod", "high"],
            ["PB-06", "disk", "restart_pod", "escalate_manual", "medium"],
            ["PB-07", "socket", "restart_pod", "scale_deployment", "medium"],
            ["PB-08", "bad deploy", "rollback_deployment", "—", "medium"],
            ["PB-09", "functional bug", "rollback_deployment", "escalate_manual", "high"],
            ["PB-10", "unknown", "escalate_manual", "—", "high"],
        ],
        [0.7, 1.3, 1.8, 1.8, 0.8],
    )
    p(
        "<b>How the fault type is chosen (the 'resource-first' rule).</b> Response time goes up under "
        "<i>every</i> kind of failure, so it is a symptom, not a clue. If a CPU, memory, disk or socket metric of "
        "the top suspect jumped by more than 3 standard deviations, the biggest of those decides the fault type. "
        "Otherwise, rising response time means 'delay'. This rule raised accuracy from 38% to 52% on all 90 cases."
    )
    box(
        "In simple words",
        "A fever (slow response) appears with almost every illness, so a doctor looks for a more specific sign "
        "first (a rash, a cough). Our rule does the same: look for a specific resource problem first, and only "
        "blame the network if nothing specific shows up.",
    )

    h2("8.6 Approval gate and executor")
    bullets(
        [
            "<b>Approval gate:</b> stores each plan, then records the decision (approve or reject), the operator's name, their note, the time, and an approval id. Without a name, it refuses.",
            "<b>Executor (dry_run = True):</b> refuses without an approval id; refuses actions not on the allowlist; refuses namespaces other than online-boutique; otherwise prints 'DRY-RUN: would run &lt;action&gt; on deploy/&lt;service&gt; …'.",
            "<b>Escalation</b> (escalate_manual) changes nothing in the cluster; it hands the incident to a human engineer.",
        ]
    )


# ---------------------------------------------------------------- part C


def ch_website() -> None:
    h1("Tour of the demo website")
    p(
        "The website shows the whole pipeline on real incidents. It has four pages, chosen from the top menu."
    )
    image(
        "live_home.png",
        "The opening screen of the public website: 30 incidents on the left, the flow in the middle",
    )
    h2("Top bar")
    bullets(
        [
            "<b>Incident console</b>: the main page (below).",
            "<b>Evaluation</b>: all result tables and charts (Chapter 16).",
            "<b>Architecture &amp; flow</b>: the two diagrams and answers to the professor's flow questions.",
            "<b>Team &amp; safety</b>: who built what, and the safety rules.",
            "<b>Status pill</b> (top right): 'LLM online' when the live AI is running on your laptop, 'Hosted demo · recorded Qwen3-4B runs' on the public site, or 'LLM offline · recorded runs only'.",
            "<b>Operator box</b>: the name written into the audit trail (default advisor-demo).",
        ]
    )
    h2("The incident page, section by section")
    table(
        [
            ["#", "Section", "What you see", "What to click"],
            [
                "–",
                "Header",
                "Severity, incident label, status, alert title, alert time, 'now', anonymous case id",
                "↺ Reset incident (start over)",
            ],
            [
                "–",
                "Stepper",
                "Detect → Investigate → Diagnose → Plan → Approve → Execute → Verify, lighting up as you go",
                "—",
            ],
            [
                "1",
                "What broke",
                "Alert, biggest metric changes with z-scores, error-log counts and top messages",
                "—",
            ],
            [
                "2",
                "Service map",
                "Who calls whom; suspects coloured #1 red, #2 orange, #3 yellow; ruled-out dashed; truth green after reveal",
                "—",
            ],
            [
                "3",
                "Signals",
                "Small charts of the last 20 minutes; red band = window analysed; dashed line = alert",
                "—",
            ],
            [
                "4",
                "LLM investigation",
                "Each tool call as a step with its evidence id, arguments, summary and time; 12-call budget bar",
                "Run live agent / Run investigation (recorded); click any E-chip to see raw evidence",
            ],
            [
                "5",
                "Root-cause report",
                "Checks (valid calls, invented services, claims without evidence, fault type), ranked suspects, claims with evidence",
                "Evidence chips",
            ],
            [
                "6",
                "Remediation plan",
                "Playbook id, action, target, risk, why, fault type, parameters, undo, policy checks, alternatives",
                "Approve &amp; execute / Reject",
            ],
            [
                "7",
                "Execute &amp; verify",
                "Each attempt: approval id, operator, note, executor result, verification",
                "Check recovery (simulated) / Operator: recovered / still failing / Propose next",
            ],
            ["8", "Audit trail", "Every step and decision with time and actor", "—"],
            [
                "9",
                "Ground truth",
                "The real answer and the rankings of N-Sigma, CIRCA, RCD and BARO",
                "Reveal ground truth",
            ],
        ],
        [0.3, 1.2, 3.3, 2.1],
    )
    box(
        "Good to know",
        "Approval is deliberately not one click. The pop-up asks for an operator name, a reason, and a tick "
        "box: 'I reviewed the cited evidence and accept the risk and undo plan shown.' That is the human-in-the-loop rule made visible.",
        "note",
    )


def ch_walk1() -> None:
    h1("Walkthrough 1: an incident solved on the first try")
    p(
        "INC-2401 is a real benchmark case (CPU stress on checkoutservice, revealed only at the end). "
        "Here is exactly what happened in a live run with Qwen3-4B on the laptop."
    )
    image("web_incident.png", "Incident opened: what broke, the service map and the signals")
    h2("The investigation: 5 tool calls in 7.6 seconds")
    numbered(
        [
            "get_metrics over all services → 12 metrics; the strongest change is checkoutservice_cpu (z = 114.6). Evidence <b>E1</b>.",
            "get_topology → 12 services, 9 call links. <b>E2</b>.",
            "get_metrics for checkoutservice → its own CPU confirms the problem. <b>E3</b>.",
            "search_logs for timeouts in checkoutservice → none. <b>E4</b>.",
            "search_logs for productcatalogservice → none. <b>E5</b>.",
        ]
    )
    image("web_investigation.png", "The AI's steps (left) and its root-cause report (right)")
    p(
        "<b>The report:</b> #1 checkoutservice, #2 redis-cart, #3 productcatalogservice, each claim citing E1/E3/E5. "
        "Confidence is shown as 100%, 50%, 33% (simply 1 ÷ rank, not a real probability yet)."
    )
    image(
        "web_approval_audit.png", "Plan, approval, dry-run execution, verification and audit trail"
    )
    h2("Plan, approve, execute, verify")
    bullets(
        [
            "<b>Plan:</b> PB-02 set_cpu_limit on deploy/checkoutservice, parameter scale_factor 2, risk medium, undo 'restore previous resources'. Alternatives: scale_deployment for the other two suspects.",
            "<b>Approve:</b> the operator types a name and a note and ticks the box. An approval id is recorded.",
            "<b>Execute:</b> 'DRY-RUN: would run set_cpu_limit on deploy/checkoutservice in online-boutique with params {scale_factor: 2}'.",
            "<b>Verify:</b> recovered → status Resolved after 1 approved attempt.",
            "<b>Reveal:</b> the truth is checkoutservice / cpu. The AI ranked it #1, as did N-Sigma and CIRCA.",
        ]
    )


def ch_walk2() -> None:
    h1("Walkthrough 2: the feedback loop in action")
    p(
        "INC-2422 is harder: a packet-loss fault on productcatalogservice. The AI ranked "
        "recommendationservice first, frontend second and productcatalogservice third. This shows what "
        "happens when the first fix does not work. (Screenshots from the public website.)"
    )
    numbered(
        [
            "The plan targets suspect #1, recommendationservice (restart_pod). The operator approves it.",
            "The dry-run executes. Check recovery says <b>still failing</b>.",
            "Automatically: recommendationservice is <b>ruled out</b> (dashed on the map), and a <b>re-plan #2</b> is proposed for frontend. It needs a <b>new approval</b>.",
            "Approve → still failing → frontend ruled out → <b>re-plan #3</b> for productcatalogservice.",
            "Approve → <b>recovered</b> → 'Incident resolved after 3 approved remedy attempts.'",
            "Reveal: true cause productcatalogservice / loss, agent ranked it #3. N-Sigma, CIRCA and BARO ranked it #1 here, which is why we report the AI's results honestly case by case.",
        ]
    )
    image(
        "live_feedback_loop.png",
        "After the first fix fails: re-plan #2 for the next suspect, with the reason in the audit trail",
    )
    image(
        "live_resolved_reveal.png",
        "Resolved after three approved attempts; the reveal compares the AI with four baselines",
    )
    box(
        "Try it yourself",
        "On any incident, click <b>Reject</b> or <b>Operator: still failing → next candidate</b> to watch the loop. "
        "If all three suspects fail, the planner proposes PB-10 escalate_manual, and approving it marks the incident Escalated.",
        "try",
    )


def ch_live() -> None:
    h1("The public link: how it works with our computers off")
    p(f"Anyone can open <b>{LIVE}</b> on a phone or laptop. Nothing needs to be installed.")
    box(
        "In simple words",
        "The website is a set of files stored on Hugging Face's servers (a free hosting service for AI projects). "
        "When a friend opens the link, their browser downloads those files and runs the demo itself. Our "
        "laptops are not involved at all, so the site keeps working when they are off.",
    )
    h2("How we made it free and always on")
    numbered(
        [
            "<b>Precompute.</b> scripts/build_static_site.py runs the real pipeline (telemetry replay, the recorded Qwen3-4B investigations, planner, executor) for all 30 incidents and saves the results as small data files, about 8 MB in total.",
            "<b>Replay in the browser.</b> console/web/static-api.js is a small program in the page that copies the server's rules exactly: steps appear one by one, the plan appears, approve/reject, verify, feedback loop, escalation, reveal.",
            "<b>Separate for each visitor.</b> Every visitor's incidents and approvals are saved only in their own browser (local storage), so many friends can use it at the same time without seeing each other's clicks.",
            "<b>Upload.</b> scripts/deploy_hf_space.py uploads the files to a free static Hugging Face Space.",
        ]
    )
    box(
        "Good to know",
        "We first tried hosting the full server program on Hugging Face, but that now needs a paid plan. A "
        "static website is free, does not go to sleep, and has no memory limits, so it is actually the better "
        "choice for sharing.",
        "note",
    )
    h2("What is different from the laptop version")
    table(
        [
            ["Feature", "Laptop (make web)", "Public link"],
            [
                "AI investigation",
                "Live Qwen3-4B, or recorded run",
                "Recorded Qwen3-4B run, replayed step by step",
            ],
            ["Plan, approval, executor, feedback loop, reveal", "Yes", "Yes, same rules"],
            ["Evaluation, architecture, team pages", "Yes", "Yes"],
            ["Works when our computers are off", "No", "Yes"],
            ["Where your clicks are stored", "Server memory", "Your own browser"],
        ],
        [2.6, 2.1, 2.2],
    )
    h2("Updating the public site")
    code(
        "cd repo\n"
        "make site                                   # rebuild dist/site (about 8 MB)\n"
        "HF_TOKEN=<your write token> make publish    # upload and print the link"
    )
    box(
        "Honest limit",
        "A Hugging Face token is like a password. Never paste it into chats or commit it to Git. If it was ever "
        "shared, delete it at huggingface.co/settings/tokens and create a new one; the website keeps working.",
        "honest",
    )


def ch_run() -> None:
    h1("Running everything on your own computer")
    p(
        "You need macOS or Linux, Python 3.11 or newer, the uv tool, and about 1.5 GB of free disk space."
    )
    h2("Step 1: get the code and install")
    code(
        f"git clone {GITHUB}.git\n"
        "cd Agentic-incident-response-copilot-for-production-outages\n"
        "uv sync --dev"
    )
    h2("Step 2: download the benchmark data (once)")
    code("make data        # downloads the 90 RE2-OB cases into ../datasets/RCAEval")
    h2("Step 3 (optional): start the live AI")
    code(
        "# Apple Silicon Mac\n"
        "uv tool install mlx-lm\n"
        "mlx_lm.server --model mlx-community/Qwen3-4B-4bit --host 127.0.0.1 --port 8080\n\n"
        "# Any computer with Ollama\n"
        "ollama pull qwen2.5:7b-instruct\n"
        "export COPILOT_LLM_URL=http://127.0.0.1:11434/v1"
    )
    p(
        "Without the AI server the website still works: the recorded-run button replays the real saved investigation."
    )
    h2("Step 4: start the website")
    code("make web         # then open http://127.0.0.1:8090")
    h2("All useful commands")
    table(
        [
            ["Command", "What it does"],
            ["make web", "The demo website (port 8090)"],
            ["make site / make publish", "Build / publish the free public version"],
            ["make data", "Download the benchmark cases"],
            ["uv run pytest", "Run all 77 automatic tests"],
            ["uv run ruff check .", "Check code style"],
            ["make n1-report", "Baseline table with confidence intervals"],
            ["make rcaeval-official", "Re-run the official baselines (needs ../external/RCAEval)"],
            ["make n3-smoke", "Run the AI agent on benchmark cases"],
            ["make planner-eval", "The planner experiment"],
            [
                "make prototype / make prototype-ui",
                "Command-line version / older Streamlit console (port 8501)",
            ],
            ["make help", "List every command"],
        ],
        [2.4, 4.5],
    )
    h2("If something goes wrong")
    table(
        [
            ["Problem", "Fix"],
            [
                "The incident list is empty",
                "Run make data, or set RCAEVAL_DIR to the folder that contains RE2-OB/",
            ],
            ["'LLM offline'", "Start mlx_lm.server on port 8080, or set COPILOT_LLM_URL"],
            ["Port 8090 is busy", "lsof -ti tcp:8090 | xargs kill"],
            ["Old page after an update", "Hard refresh (Cmd+Shift+R)"],
            [
                "Public site shows an old state",
                "Click ↺ Reset incident, or clear the site's data in the browser",
            ],
        ],
        [2.2, 4.7],
    )


def ch_script() -> None:
    h1("A five-minute demo script")
    p("What to click and what to say when presenting to the professor or friends.")
    table(
        [
            ["Time", "Click", "Say"],
            [
                "0:00",
                "Open the site",
                "These are 30 real failures from a public benchmark, replayed as if live. The AI only sees anonymous data up to 'now'.",
            ],
            [
                "0:30",
                "INC-2401",
                "Here is what broke: the biggest metric jumps, the logs, the service map and the charts.",
            ],
            [
                "1:00",
                "Run investigation",
                "The AI uses three read-only tools, at most 12 calls. Every result gets an evidence id.",
            ],
            [
                "1:45",
                "An evidence chip",
                "Here is the raw data behind that claim. Humans can check everything.",
            ],
            [
                "2:15",
                "Plan section",
                "The planner looks up a safe fix in the playbook: action, risk, undo, alternatives. It never invents commands.",
            ],
            [
                "2:45",
                "Approve",
                "Nothing runs without a named human approval and a reason. The executor only runs allowlisted actions, in dry-run.",
            ],
            ["3:15", "Check recovery", "Resolved. Every step is in the audit trail."],
            [
                "3:30",
                "INC-2422 (or Reject)",
                "When a fix fails, the suspect is ruled out and the next one is proposed with a new approval.",
            ],
            [
                "4:15",
                "Reveal / Evaluation",
                "The AI scores 0.93 vs 0.83 for the best baseline on the same 30 incidents; the planner resolves 100% within 3 approvals. Limits: oracle onset, 30 cases.",
            ],
        ],
        [0.6, 1.4, 4.9],
    )


# ---------------------------------------------------------------- part D


def ch_eval_methods() -> None:
    h1("How we test each part")
    p(
        "The professor asked for evaluation methods for <b>each component</b> and for <b>the whole pipeline</b>. "
        "Each part is tested on its own, and then together."
    )
    table(
        [
            ["Component", "What 'correct' means", "How we measure", "Status"],
            [
                "Telemetry Access Layer",
                "The AI cannot see the answer or the future",
                "Automatic leakage tests on real cases",
                "Done, runs in CI",
            ],
            [
                "Baselines",
                "A fair reference to beat",
                "AC@1/3/5, Avg@5, 95% CI, official code",
                "Done, 90 cases",
            ],
            [
                "AI agent",
                "True cause near the top, honest evidence",
                "AC@k, paired bootstrap, valid calls, invented services, unsupported claims, seconds, cost",
                "Measured, 30 cases",
            ],
            [
                "Planner",
                "Right service and right type of fix",
                "% right target, % right fault type, resolved within k approvals, wrong-target proposals",
                "Measured, 30 + 90 cases",
            ],
            [
                "Approval + executor",
                "Nothing changes without approval; allowlist only",
                "Unsafe actions = 0; tests for refusals",
                "Done (dry-run)",
            ],
            [
                "Whole pipeline",
                "Correct, fast recovery",
                "AC@k, time to root cause, recovery, cost",
                "Offline now; human study in 295B",
            ],
        ],
        [1.4, 1.7, 2.5, 1.3],
    )
    h2("How scoring works")
    bullets(
        [
            "For each incident, a method gives a ranked list of services. If the true service is first, AC@1 counts 1 for that case; the score is the average over all cases.",
            "<b>Confidence intervals:</b> we re-score 2,000 random re-samples of the cases to see how much the score could move by luck.",
            "<b>Paired bootstrap:</b> to compare two methods on the same cases, we re-sample 10,000 times and look at the difference. If the range crosses zero, the difference is not proven.",
            "<b>Cross-checks:</b> our scorer reproduces RCAEval's own printed Avg@5 exactly, and RCAEval's agent evaluator gives the same agent scores.",
        ]
    )


def ch_results() -> None:
    h1("All results")
    h2("16.1 Traditional methods on all 90 failures (official RCAEval code)")
    table(
        [
            ["Method", "AC@1 [95% CI]", "AC@3", "AC@5", "Avg@5"],
            ["N-Sigma", "0.79 [0.70, 0.87]", "0.94", "0.99", "0.91"],
            ["RCD", "0.68 [0.57, 0.77]", "0.73", "0.81", "0.75"],
            ["CIRCA", "0.61 [0.51, 0.71]", "0.89", "0.92", "0.83"],
            ["PDiagnose", "0.38 [0.29, 0.48]", "0.91", "0.99", "0.80"],
            ["Multi-source BARO", "0.17 [0.10, 0.24]", "0.88", "0.97", "0.76"],
            ["BARO", "0.14 [0.08, 0.22]", "0.88", "0.94", "0.74"],
            ["Random", "0.12 [0.06, 0.19]", "0.30", "0.51", "0.31"],
            ["E-Diagnosis", "0.03 [0.00, 0.08]", "0.18", "0.18", "0.14"],
        ],
        [1.9, 1.8, 0.9, 0.9, 0.9],
    )
    h2("16.2 Our AI agent runs")
    table(
        [
            ["Model", "Prompt", "Cases", "AC@1", "AC@3", "Tool calls (invalid)", "Seconds / case"],
            ["Qwen3-4B (MLX)", "v1", "5", "0.20", "0.20", "35 (0)", "7.6"],
            ["Qwen3-4B (MLX)", "v2", "5", "0.80", "1.00", "25 (0)", "8.2"],
            ["qwen2.5-7b (Ollama)", "v2", "5", "0.60", "1.00", "20 (0)", "10.6"],
            ["Qwen3-4B (MLX)", "v2", "30", "0.93", "1.00", "152 (0)", "8.3"],
        ],
        [1.6, 0.6, 0.6, 0.7, 0.7, 1.4, 1.3],
    )
    h2("16.3 AI agent versus traditional methods on the same 30 incidents")
    table(
        [
            ["Method", "AC@1", "AI minus method [95% CI]", "Proven better?"],
            ["AI agent (Qwen3-4B, v2)", "0.93", "—", "—"],
            ["N-Sigma", "0.83", "+0.10 [−0.07, +0.27]", "Not yet"],
            ["RCD", "0.70", "+0.23 [+0.10, +0.40]", "Yes"],
            ["CIRCA", "0.57", "+0.37 [+0.13, +0.57]", "Yes"],
            ["PDiagnose", "0.43", "+0.50 [+0.33, +0.67]", "Yes"],
            ["BARO", "0.13", "+0.80 [+0.60, +0.93]", "Yes"],
        ],
        [2.2, 0.8, 2.6, 1.3],
    )
    image(
        "web_evaluation.png", "The website's Evaluation page: baselines with confidence intervals"
    )
    h2("16.4 Planner experiment")
    p(
        "For each of the 30 incidents we took the AI's ranking and cited metrics, chose the fault type, looked up "
        "the playbook, and replayed the feedback loop (a fix on the wrong service fails, that service is ruled "
        "out, the next suspect is proposed, new approval)."
    )
    table(
        [
            ["Measure (30 incidents)", "Old rule (biggest change)", "Resource-first rule"],
            ["First plan targets the true service", "93%", "93%"],
            ["Fault type correct", "40%", "57%"],
            ["First plan fully correct (service + playbook row)", "37%", "53%"],
            ["Resolved within 1 / 2 / 3 approvals", "93 / 97 / 100%", "93 / 97 / 100%"],
            ["Average approvals when resolved", "1.10", "1.10"],
            ["Wrong-service proposals per incident", "0.10", "0.10"],
        ],
        [3.3, 1.8, 1.8],
    )
    table(
        [
            ["Fault type accuracy, all 90", "cpu", "mem", "disk", "socket", "delay", "loss", "all"],
            ["Old rule", "27%", "20%", "67%", "20%", "93%", "0%", "38%"],
            ["Resource-first", "53%", "60%", "67%", "60%", "73%", "0%", "52%"],
        ],
        [2.0, 0.6, 0.6, 0.6, 0.7, 0.6, 0.6, 0.6],
    )
    box(
        "In simple words",
        "Choosing <i>which service</i> to fix works well, and the feedback loop catches the rest. Choosing "
        "<i>which kind</i> of fix is the weak link. Packet loss looks exactly like a slow network in these "
        "metrics (0%), so it needs network-error signals or should go straight to a human.",
    )
    image("web_planner.png", "Planner results on the website's Evaluation page")
    h2("16.5 What went wrong inside the AI (failure modes)")
    bullets(
        [
            "<b>Zero invalid tool calls in 232 calls.</b> Partly by design: tools take a service name and return short summaries.",
            "<b>Anchoring (prompt v1):</b> the model ran the same script on every case and never looked at the broken service. Fixed by the overview-first procedure.",
            "<b>Caller versus culprit:</b> both v2 misses blamed recommendationservice (the caller) for problems in productcatalogservice (the one it calls), because both showed huge slowdowns.",
            "<b>Evidence that exists but does not prove the claim:</b> citing E1 does not guarantee E1 says what the claim says. A meaning-level checker is 295B work.",
        ]
    )


def ch_corrections() -> None:
    h1("Mistakes we found and fixed")
    p("Being honest about mistakes makes the results trustworthy. These are the important ones.")
    table(
        [
            ["What we thought", "What was actually true", "Why"],
            [
                "BARO scores 0.30",
                "Official BARO scores 0.14",
                "Our own harness called BARO without its dataset setting. With the official code, redis-cart metrics that never change get huge robust scores. A small guard (diagnostic only) raises BARO to 0.81.",
            ],
            [
                "N-Sigma scores 0.856",
                "Official N-Sigma scores 0.79",
                "Same reason: our harness versus the official code.",
            ],
            [
                "RCD cannot run",
                "RCD runs: 0.68",
                "It needs a separate Python 3.8 environment, which we documented and set up.",
            ],
            [
                "Tool z-scores were fine",
                "Constant metrics produced z = 1,000,000",
                "Zero spread. Fixed with a minimum spread; agent accuracy stayed 0.93.",
            ],
            [
                "Prompt v2 accuracy on 5 cases (0.80) is the real number",
                "It was tuned on those 5 cases",
                "So the 30-case run (25 unseen cases) is the fair estimate.",
            ],
            [
                "Fault type from the biggest change",
                "Right only 38% of the time",
                "Response time rises under every fault. The resource-first rule, with a threshold fixed in advance, gives 52%.",
            ],
            [
                "Codex's version was complete",
                "Workspace members were dropped and tests were broken",
                "We restored them, got all tests and lint green, and re-checked every number.",
            ],
        ],
        [1.6, 1.8, 3.5],
    )


def ch_model() -> None:
    h1("Choosing the AI model: how and why")
    p(
        "The professor asked how and why we select specific models. We use measurable rules, not brand names."
    )
    table(
        [
            ["What matters", "How we measure it", "Pass mark", "Qwen3-4B"],
            [
                "Diagnosis quality",
                "AC@1 on the same cases",
                "At least the best baseline",
                "0.93 vs 0.83",
            ],
            ["Tool reliability", "% valid tool calls", "≥ 95%", "100% (152 calls)"],
            ["Evidence honesty", "% claims citing real evidence", "≥ 90%", "100%"],
            ["Speed", "Seconds per incident", "Interactive", "8.3 s"],
            ["Cost", "$ per incident", "Cheapest that passes", "$0 (runs locally)"],
            ["Privacy", "Can run without sending data out", "Must be possible", "Yes"],
        ],
        [1.5, 2.0, 1.6, 1.8],
    )
    p(
        "<b>Rule:</b> pick the cheapest model within 3 points of the best accuracy that passes every check. "
        "Qwen3-4B beat qwen2.5-7b on the same 5 cases (0.80 vs 0.60, a small sample) and passed every check on "
        "30 cases, so it is our choice. Hosted models (GPT-4o-mini, Claude Sonnet class) will be tested on the "
        "same 30 cases when budget allows; one replaces Qwen3-4B only if it is more than 3 points better."
    )
    box(
        "In simple words",
        "We hold a fair race on the same incidents and choose the cheapest runner that is fast enough and honest "
        "enough. A small local model keeps company data private and costs nothing per incident.",
    )


def ch_finetune() -> None:
    h1("Fine-tuning plan (for 295B)")
    p(
        "<b>Fine-tuning</b> means extra training of a model on examples from our own problem. We will <b>not</b> "
        "train a model to write fixes (too little labelled data, and free-form cluster commands are unsafe), so "
        "fixes stay in the playbook. We <b>will</b> fine-tune the read-only detective, because its mistakes are "
        "reasoning mistakes (caller vs culprit) that prompts only partly fix."
    )
    numbered(
        [
            "<b>Collect good examples.</b> Run the agent (or a bigger Qwen3 14B/32B as a teacher) on the other two RCAEval apps (Sock Shop, Train Ticket; 430 cases), 4 tries each. Keep only runs that are correct, use tools validly and cite real evidence: about 1,000–1,500 examples.",
            "<b>Train cheaply with QLoRA.</b> Keep the base model frozen in 4-bit and train small add-on weights (LoRA rank 16, alpha 32, learning rate 1e-4, 2–3 passes). Qwen3-8B fits on one SJSU HPC A100; Qwen3-4B trains on a Mac.",
            "<b>Teach preferences with DPO.</b> Show pairs of a right and a wrong investigation of the same case, focusing on caller-vs-culprit mistakes.",
            "<b>No cheating.</b> Online Boutique is never used for training, only for testing.",
            "<b>Replace the base model only if</b> it gains at least +0.05 AC@1 on held-out cases with a confidence interval above zero, keeps ≥ 99% valid calls and ≥ 90% supported claims, and stays within 1.5× the speed.",
        ]
    )


def ch_literature() -> None:
    h1("What others have done (literature survey)")
    p(
        "The professor asked for surveys on AI for site reliability engineering, models, fine-tuning and agentic workflows. In brief:"
    )
    table(
        [
            ["Work", "What it shows", "How we use it"],
            [
                "RCAEval (WWW 2025)",
                "Public benchmark, 735 cases, standard baselines",
                "Our test data and baselines",
            ],
            [
                "BARO (FSE 2024), N-Sigma, CIRCA, RCD",
                "Root-cause ranking without AI",
                "Baselines the AI must beat",
            ],
            ["ReAct (ICLR 2023)", "Think-act loop for tool-using AI", "Our agent design"],
            [
                "RCACopilot, RCAgent",
                "AI agents for cloud incidents",
                "Inspiration for a read-only agent",
            ],
            [
                "OpenRCA, ITBench, AIOpsLab",
                "AI agents still fail many hard SRE tasks",
                "Why humans stay in control of changes",
            ],
            ["HolmesGPT, K8sGPT", "Open-source Kubernetes assistants", "Comparisons for 295B"],
            [
                "RCABench (2026)",
                "Choice of model moves accuracy by 10+ points",
                "Why model choice must be measured",
            ],
            [
                "LoRA / QLoRA, DPO",
                "Cheap fine-tuning; learning from preferences",
                "Our fine-tuning plan",
            ],
        ],
        [1.9, 2.6, 2.4],
    )
    h2("Why an agent instead of one big prompt")
    bullets(
        [
            "<b>Small context:</b> the agent fetches only what it needs instead of dumping all the data into one prompt.",
            "<b>Checkable:</b> every claim is tied to a tool result a human can open.",
            "<b>Still works without AI:</b> the statistical ranking and the playbook keep working if the model is down.",
            "<b>Limited damage:</b> the agent has no write tools at all.",
        ]
    )
    p(
        "The full survey is in 295A_Design_Validation/04_literature_surveys_and_model_selection.md and the advisor report PDF."
    )


def ch_limits() -> None:
    h1("Honest limits: what our numbers do not prove yet")
    bullets(
        [
            "<b>Known start time.</b> 'Now' is the true failure start + 5 minutes. A real system must detect the start itself, so all scores are best-case.",
            "<b>Small samples.</b> 30 AI cases; the lead over N-Sigma is not proven. The model comparison used only 5 cases.",
            "<b>One application.</b> Only Online Boutique so far.",
            "<b>Simulated recovery.</b> On the website, 'recovered' means the fix targeted the true service (from the answer key). Real recovery after a real action is 295B.",
            "<b>Shallow evidence check.</b> We check that cited evidence exists, not that it proves the claim.",
            "<b>Fault type is weak:</b> 57% on 30 cases; packet loss 0%.",
            "<b>Confidence is 1 ÷ rank,</b> not a calibrated probability.",
            "<b>Public site uses recorded runs,</b> not a live AI (free hosting has no GPU).",
        ]
    )


# ---------------------------------------------------------------- part E


def ch_everything() -> None:
    h1("Everything we did, from start to finish")
    table(
        [
            ["Stage", "What we did", "Result"],
            [
                "Foundation (earlier sprints)",
                "Shared schema, CI, telemetry gateway, dependency graph, correlation engine, read-only RCA tools, Chaos Mesh scenarios, RCAEval exploration on all 735 cases",
                "Working diagnosis pipeline, 70 tests",
            ],
            [
                "Review of Codex's work",
                "Found dropped workspace members and broken tests; restored them; re-checked every claim",
                "Tests and lint green",
            ],
            [
                "N1 · baselines",
                "Pinned official RCAEval, ran 8 methods unmodified (including RCD and PDiagnose), scoring with CIs, explained the BARO 0.30 → 0.14 gap",
                "One honest baseline table",
            ],
            [
                "N2 · Telemetry Access Layer",
                "Clock, Prometheus-shaped metrics, unit fixes, log/trace mapping, service map from traces, anonymous ids, leakage tests",
                "Safe data door, tested in CI",
            ],
            [
                "N3 · AI agent",
                "OpenAI-compatible client, three tools, bounded ReAct loop, prompt v2, runs with Qwen3-4B and qwen2.5-7b, failure-mode notes",
                "0.93 AC@1 on 30 cases",
            ],
            [
                "Planner experiment",
                "Fault-type rule, resource-first improvement, feedback-loop replay on 30 cases, classification on 90",
                "93% right target, 100% within 3 approvals",
            ],
            [
                "295A design package",
                "Architecture and flow figures, flow answers, planner coverage, correlation validation, surveys, model selection, fine-tuning, evaluation matrix, advisor report PDF",
                "Answers every professor request",
            ],
            [
                "Demo website",
                "FastAPI backend and HTML/JS frontend: alert, map, charts, live AI steps, report, plan, approval pop-up, dry-run, verify, feedback loop, audit, reveal, evaluation pages",
                "make web on port 8090",
            ],
            [
                "Sharing",
                "Per-visitor sessions, mobile layout, static build, in-browser replay, free Hugging Face Space",
                "Public link that works 24/7",
            ],
            [
                "Documentation",
                "New README, Word guide, this PDF, screenshots",
                "Anyone can run and understand it",
            ],
            [
                "Git",
                "Branch feature/295a-incident-copilot-web, pull request #3, CI passing",
                "Ready for team review",
            ],
        ],
        [1.5, 3.9, 1.5],
    )


def ch_professor() -> None:
    h1("The professor's requests and where each is answered")
    table(
        [
            ["Request from Dr. Cordova-Diba", "Where it is answered", "Status"],
            [
                "Planner: one or several remedies? From top-k with confidence to remedies?",
                "Chapter 7; website plan section; 01_flow_answers.md",
                "Done",
            ],
            [
                "What if the remedy fails? Feedback loop?",
                "Chapters 7 and 11; planner experiment (100% within 3 approvals)",
                "Done, measured",
            ],
            [
                "Separate system architecture from processing flow",
                "Chapters 6 and 7; two figures; website Architecture page",
                "Done",
            ],
            [
                "Correlation engine details and preliminary data",
                "Chapter 8.4; baselines on 90 cases; 03_correlation_engine_validation.md",
                "Done",
            ],
            [
                "AI engine details, workflows, algorithms and data",
                "Chapter 8.3; agent runs (0.93 on 30 cases)",
                "Done",
            ],
            ["Planner preliminary data", "Chapter 16.4; eval/planner_eval.py", "Done"],
            [
                "Evaluation methods per component and whole pipeline",
                "Chapter 15; 05_evaluation_methods_matrix.md",
                "Done",
            ],
            [
                "More data showing the system works as conceived",
                "Chapter 16; website Evaluation page",
                "Done",
            ],
            [
                "Most recent report sent to Prof. Gao",
                "295A_Design_Validation/artifacts/Workbook2 PDF + email draft",
                "Ready to send",
            ],
            [
                "Survey: AI for site reliability engineering",
                "Chapter 20; 04_literature_surveys_and_model_selection.md",
                "Done",
            ],
            ["Survey: AI models for these problems", "Chapters 19 and 20", "Done"],
            ["Survey: fine-tuning strategies", "Chapters 19 and 20", "Done"],
            ["Advantages of agentic workflows", "Chapter 20", "Done"],
            ["How and why models are selected", "Chapter 18", "Done"],
            ["Fine-tuning strategy details", "Chapter 19", "Done"],
        ],
        [2.7, 3.1, 1.1],
    )
    story.append(CondPageBreak(3.2 * inch))
    h2("Early prototype requirements (CMPE 295A)")
    table(
        [
            ["Requirement", "How the prototype meets it"],
            [
                "Core project functionality",
                "Real incident → AI investigation with evidence → root cause → playbook fix → human approval → dry-run → verify → feedback loop, on the website.",
            ],
            [
                "A basis for 295B",
                "Live Prometheus drops into the TAL; the executor already has the live path stubbed; fine-tuning and detected onset are planned with clear pass marks.",
            ],
            [
                "Integration of every member's work",
                "One end-to-end path runs through the testbed and telemetry design (Gandham), TAL and agent (Patrini), and planner, approval and executor (Peram).",
            ],
            [
                "Each member's contribution",
                "Shown on the website's Team &amp; safety page and in Chapter 24.",
            ],
        ],
        [2.0, 4.9],
    )


def ch_team() -> None:
    h1("Team contributions")
    table(
        [
            ["Member", "Owns", "In the prototype"],
            [
                "Charan Sai Gandham",
                "Kind / Online Boutique / Chaos Mesh testbed; telemetry gateway and event schema; fault scenarios and onset detection",
                "Live testbed design, fault scenarios, telemetry collection; onset detection is the next re-run",
            ],
            [
                "Venkata Satya Charan Naga Deep Patrini",
                "N1 baselines; N2 Telemetry Access Layer; N3 AI agent; web console",
                "Baseline table, safe data layer, AI investigation, the website",
            ],
            [
                "Vishnu Sree Peram",
                "Remediation playbook and planner; approval gate and audit; allowlisted executor; evaluation interface",
                "Plans, approvals, dry-run execution, scoring interface",
            ],
        ],
        [1.8, 2.8, 2.3],
    )


def ch_code() -> None:
    h1("Where everything lives in the code")
    table(
        [
            ["Path", "What is inside"],
            [
                "console/web_app.py",
                "Website server (FastAPI): all /api endpoints and the incident state machine",
            ],
            ["console/web/index.html, app.js, styles.css", "Website pages, drawing and styling"],
            [
                "console/web/static-api.js",
                "The server's rules re-written to run in the browser (public site)",
            ],
            [
                "console/real_incident.py",
                "Loads cases, saved runs, baseline rankings, fault-type rule",
            ],
            ["libs/telemetry_access/", "Telemetry Access Layer, benchmark replay, leakage tests"],
            ["services/rca-agent/rca_agent/llm/react_loop.py", "The AI agent loop and prompts"],
            ["services/rca-agent/rca_agent/tools/telemetry.py", "The three read-only tools"],
            ["services/remediation-planner/", "Playbook file and planner"],
            [
                "services/approval-service/, services/executor/",
                "Approval gate and allowlisted executor",
            ],
            ["services/correlation-engine/", "Alert grouping and non-AI ranking"],
            ["eval/rcaeval/", "Scoring, baselines, N1 report"],
            ["eval/planner_eval.py", "Planner experiment"],
            ["experiments/n3/", "Saved AI investigations, run summaries, failure modes"],
            ["eval/artifacts/rcaeval/", "Saved results (official runs, N1, planner)"],
            ["scripts/fetch_re2ob.py", "Downloads the benchmark"],
            [
                "scripts/build_static_site.py, deploy_hf_space.py",
                "Builds and publishes the public site",
            ],
            [
                "scripts/build_project_guide.py, build_guide_pdf.py",
                "Builds the Word guide and this PDF",
            ],
            ["tests/", "Automatic tests (77)"],
            ["docs/", "Architecture, baselines, prototype notes, figures, guides"],
            [
                "../295A_Design_Validation/",
                "Advisor package: report PDF, figures, surveys, playbook, email drafts",
            ],
        ],
        [3.0, 3.9],
    )


def ch_git() -> None:
    h1("Git and the pull request")
    p(
        f"All code is on GitHub: {GITHUB}. Our work is on the branch <b>feature/295a-incident-copilot-web</b> "
        "in <b>pull request #3</b>, which is open for team review and passes the automatic checks (CI)."
    )
    table(
        [
            ["Commit", "What it added"],
            ["d54bf8b", "Website, N1/N2/N3 results, planner experiment, README and Word guide"],
            [
                "639c84d",
                "Per-visitor sessions, hosted replay mode, mobile layout, container deployment",
            ],
            ["2c241b4", "Free static public website (in-browser replay) and publish commands"],
            ["(this guide)", "Plain-English PDF guide and screenshots of the public site"],
        ],
        [1.4, 5.5],
    )
    box(
        "Good to know",
        "The benchmark data, large Word files and build outputs are not stored in Git (they are in .gitignore). "
        "Anyone can recreate them with make data, make site and the guide scripts.",
        "note",
    )


def ch_qa() -> None:
    h1("Questions the professor may ask, with answers")
    pairs = [
        (
            "Is the AI actually better than simple statistics?",
            "On the same 30 incidents it scores 0.93 versus N-Sigma's 0.83, but that gap is not yet proven (range −0.07 to +0.27). It is clearly better than RCD, CIRCA, PDiagnose and BARO. It also explains its reasoning with evidence, which the statistical methods do not.",
        ),
        (
            "Could the AI be cheating by seeing the answer?",
            "No. It sees an anonymous id, no folder name or label, and no data after 'now'. Automatic leakage tests check this on real cases.",
        ),
        (
            "Why did BARO drop from 0.30 to 0.14?",
            "0.30 came from our own harness calling BARO incorrectly. The official code gives 0.14, because redis-cart metrics that never change dominate its robust scores.",
        ),
        (
            "Does the planner give one remedy or several?",
            "One main remedy for the top suspect, with alternatives for suspects 2 and 3 shown next to it. The operator approves one at a time.",
        ),
        (
            "What happens when the remedy does not work?",
            "That service is ruled out, the next suspect gets a plan, and a human must approve again. All 30 incidents were resolved within three approvals; on average 1.1.",
        ),
        (
            "Why a playbook instead of letting the AI choose the fix?",
            "Safety and auditability. AI-written cluster commands could cause damage. A playbook of allowlisted actions with risk and undo is how companies run on-call today.",
        ),
        (
            "Why Qwen3-4B?",
            "It is the smallest, cheapest model that passed every check: 0.93 accuracy, 100% valid tool calls, 8 seconds, $0, fully local. It beat qwen2.5-7b on the same cases.",
        ),
        (
            "What is the weakest part?",
            "Choosing the type of fix (57%), especially packet loss. Next steps: ask the agent for an explicit fault label, use network-error signals, or train a small classifier.",
        ),
        (
            "Are the numbers realistic?",
            "They are best-case because the failure start time is known. Replacing it with a detected start time is the next re-run.",
        ),
        (
            "How will you fine-tune?",
            "QLoRA on checked, successful investigations from other applications, then DPO on caller-vs-culprit mistakes, tested only on Online Boutique, with clear pass marks.",
        ),
        (
            "Is the execution real?",
            "Not yet: the executor runs in dry-run mode and recovery is simulated from the answer key. The live path on the kind cluster with Chaos Mesh is 295B.",
        ),
        (
            "How can I try it?",
            f"Open {LIVE}, pick an incident and click Run investigation. Nothing to install.",
        ),
        (
            "What did each member build?",
            "Gandham: testbed, telemetry, fault scenarios. Patrini: baselines, Telemetry Access Layer, AI agent, website. Peram: playbook planner, approval, executor, evaluation interface.",
        ),
    ]
    for q, a in pairs:
        story.append(
            KeepTogether(
                [
                    Paragraph(f"<b>Q: {q}</b>", STYLES["body"]),
                    Paragraph(f"A: {a}", STYLES["body"]),
                    Spacer(1, 4),
                ]
            )
        )


def ch_next() -> None:
    h1("What comes next (295B)")
    bullets(
        [
            "Detect the failure start time instead of using the known one.",
            "A meaning-level evidence checker and calibrated confidence.",
            "Better fault-type choice; network-error signals for packet loss.",
            "Hosted-model comparison on the same 30 cases, three repeats each.",
            "Fine-tuning as described in Chapter 19.",
            "Live executor on the kind cluster with Chaos Mesh faults and real recovery checks.",
            "A PostgreSQL store for incidents and the audit trail.",
            "Comparison with HolmesGPT, and harder datasets (other RCAEval suites, OpenRCA).",
            "A human study: how fast operators find the root cause with and without the copilot, and what happens when the copilot is wrong.",
        ]
    )
    story.append(Spacer(1, 20))
    box(
        "The one-sentence summary",
        "We built and measured a copilot that finds the broken service in 93% of 30 real benchmark failures, "
        "proposes only pre-approved fixes, never acts without a named human approval, learns from failed fixes "
        "through a feedback loop, and can be tried by anyone at a public link.",
    )


def main() -> None:
    cover()
    how_to_read()
    contents()
    part("Part A · The idea", "The problem, our solution, and the words you need")
    ch_summary()
    ch_problem()
    ch_solution()
    ch_glossary()
    part("Part B · How it works", "Data, architecture, flow and every component")
    ch_data()
    ch_architecture()
    ch_flow()
    ch_components()
    part(
        "Part C · The demo",
        "The website, two walkthroughs, the public link and running it yourself",
    )
    ch_website()
    ch_walk1()
    ch_walk2()
    ch_live()
    ch_run()
    ch_script()
    part("Part D · The proof", "How we test, the results, and what they do not show yet")
    ch_eval_methods()
    ch_results()
    ch_corrections()
    ch_model()
    ch_finetune()
    ch_literature()
    ch_limits()
    part(
        "Part E · The project work",
        "Everything we did, the professor's requests, team, code and next steps",
    )
    ch_everything()
    ch_professor()
    ch_team()
    ch_code()
    ch_git()
    ch_qa()
    ch_next()
    doc = Guide(
        str(OUT),
        pagesize=letter,
        leftMargin=0.8 * inch,
        rightMargin=0.8 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.85 * inch,
        title="Incident Copilot explained from start to finish",
        author="CMPE 295A team",
    )
    doc.multiBuild(story, onFirstPage=on_page, onLaterPages=on_page)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
