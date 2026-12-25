"""Generate Multi-Agent_Workflow_Automation_Guide.pdf (the full explanation).

Run:  python docs/generate_pdf.py
Requires: fpdf2, Pillow  (pip install -r requirements.txt)
Text is kept ASCII/cp1252-safe for the built-in PDF core fonts; the
architecture diagram is rendered with Pillow and embedded as an image.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from fpdf import FPDF

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "docs" / "assets"
OUT = ROOT / "Multi-Agent_Workflow_Automation_Guide.pdf"

# ------------------------------------------------------------------ diagram
def make_diagram(path: Path):
    W, H = 1700, 980
    img = Image.new("RGB", (W, H), (10, 15, 30))
    d = ImageDraw.Draw(img)
    try:
        f_title = ImageFont.truetype("arialbd.ttf", 40)
        f_h = ImageFont.truetype("arialbd.ttf", 27)
        f_b = ImageFont.truetype("arial.ttf", 22)
        f_s = ImageFont.truetype("arial.ttf", 19)
    except Exception:
        f_title = f_h = f_b = f_s = ImageFont.load_default()

    def box(x, y, w, h, title, lines, fill, tcol=(255, 255, 255)):
        d.rounded_rectangle([x, y, x + w, y + h], radius=22, fill=fill, outline=(255, 255, 255), width=2)
        d.text((x + w / 2, y + 16), title, font=f_h, fill=tcol, anchor="ma")
        for i, ln in enumerate(lines):
            d.text((x + w / 2, y + 62 + i * 30), ln, font=f_b, fill=(225, 232, 255), anchor="ma")

    def arrow(x1, y1, x2, y2):
        d.line([x1, y1, x2, y2], fill=(148, 197, 255), width=5)
        d.polygon([(x2, y2), (x2 - 16, y2 - 9), (x2 - 16, y2 + 9)], fill=(148, 197, 255))

    d.text((W / 2, 26), "AgentFlow - System Architecture", font=f_title, fill=(255, 255, 255), anchor="ma")

    # browser / API row
    box(60, 105, 480, 150, "BROWSER UI", ["HTML + CSS + JS (no build)", "responsive, live polling"], (38, 48, 110))
    box(610, 105, 480, 150, "FLASK API  (port 5100)", ["GET /api/meta   POST /api/run", "GET /api/runs/<id>  approve", "download .md"], (14, 92, 110))
    box(1160, 105, 480, 150, "SQLite  runs.db", ["run history persists", "survives restarts"], (90, 60, 130))
    arrow(540, 180, 605, 180); arrow(1095, 180, 1155, 180)

    # orchestrator bar
    box(60, 305, 1580, 120, "ORCHESTRATOR  (deterministic code - decides WHO runs next)",
        ["fixed graph + approval gate + timing/logs + state persistence"], (120, 45, 110))

    # agent row
    agents = [
        ("1 NOVA", ["Planner", "intent + plan"], (109, 72, 180)),
        ("2 SCOUT", ["Researcher", "facts/themes"], (8, 120, 140)),
        ("3 TITAN", ["Analyst", "scores/risks"], (150, 98, 8)),
        ("4 SCRIBBLE", ["Writer", "draft"], (170, 35, 95)),
        ("5 SHIELD", ["Verifier", "7 checks"], (16, 120, 60)),
        ("6 BOLT", ["Executor", "final pack"], (35, 80, 170)),
    ]
    x = 35
    for i, (t, lines, col) in enumerate(agents):
        box(x, 510, 255, 150, t, lines, col)
        if i:
            arrow(x - 28, 585, x - 4, 585)
        x += 282
    d.text((W / 2, 478), "AGENTS (agentic steps - smart work inside each box)", font=f_h, fill=(180, 200, 255), anchor="ma")

    # gate + bottom row
    box(60, 730, 740, 150, "HUMAN APPROVAL GATE", ["workflow pauses after Shield", "YOU click Approve & Execute", "nothing is finalised silently"], (140, 95, 10))
    box(900, 730, 740, 150, "FINAL DELIVERABLE", ["formatted report + checklist", "quality score + download .md"], (16, 120, 60))
    arrow(830, 660, 430, 725)   # agents -> gate
    d.line([1436, 660, 1436, 805], fill=(148, 197, 255), width=5)
    arrow(805, 805, 895, 805)   # gate -> final
    d.line([60, 425, 60, 585], fill=(148, 197, 255), width=5)
    arrow(60, 585, 80, 585)

    d.text((W / 2, 920), "Shared state = the run record: goal, per-agent outputs, logs, status, score.",
           font=f_s, fill=(148, 163, 184), anchor="ma")
    img.save(path)
    return path


# -------------------------------------------------------------------- PDF
class Guide(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("helvetica", "I", 9)
        self.set_text_color(110, 120, 145)
        self.cell(0, 8, "AgentFlow - Multi-Agent Workflow Automation  |  Complete Guide", align="L")
        self.ln(10)
        self.set_draw_color(200, 205, 220); self.line(10, self.get_y(), 200, self.get_y()); self.ln(4)

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-15)
        self.set_font("helvetica", "", 9); self.set_text_color(110, 120, 145)
        self.cell(0, 8, f"Page {self.page_no()}", align="C")

    def h1(self, txt):
        self.set_font("helvetica", "B", 17); self.set_text_color(30, 35, 70)
        self.ln(4); self.multi_cell(0, 9, txt); self.ln(1)
        self.set_draw_color(99, 102, 241); self.set_line_width(0.8)
        self.line(10, self.get_y(), 90, self.get_y()); self.ln(4)

    def h2(self, txt):
        self.check_page_break(14)
        self.set_font("helvetica", "B", 13); self.set_text_color(55, 48, 140)
        self.multi_cell(0, 7, txt); self.ln(1)

    def body(self, txt):
        self.set_font("helvetica", "", 11); self.set_text_color(35, 40, 55)
        self.multi_cell(0, 6.2, txt); self.ln(2)

    def bullets(self, items):
        self.set_font("helvetica", "", 11); self.set_text_color(35, 40, 55)
        for it in items:
            self.set_x(10)
            self.set_font("helvetica", "B", 11)
            self.cell(6, 6.2, "-")
            self.set_font("helvetica", "", 11)
            self.multi_cell(177, 6.2, it, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def check_page_break(self, need):
        if self.get_y() + need > self.h - 25:
            self.add_page()

    def _cell_height(self, w, txt):
        try:
            return self.multi_cell(w, 5.2, str(txt), dry_run=True, output="HEIGHT")
        except Exception:
            import math
            per = max(6, int(w / 1.95))
            return 5.2 * max(1, math.ceil(len(str(txt)) / per))

    def table(self, headers, rows, widths):
        x0 = 10
        # header row: filled rect + text + stroked rect (uniform height)
        self.check_page_break(14)
        hh = max(self._cell_height(w - 2, h) for w, h in zip(widths, headers)) + 2.4
        y0 = self.get_y()
        self.set_font("helvetica", "B", 10); self.set_text_color(255, 255, 255)
        self.set_fill_color(55, 48, 140); self.set_draw_color(40, 35, 100)
        for i, (w, htxt) in enumerate(zip(widths, headers)):
            cx = x0 + sum(widths[:i])
            self.rect(cx, y0, w, hh, "DF")
            self.set_xy(cx + 1, y0 + 1.2)
            self.multi_cell(w - 2, 5.2, htxt, new_x="RIGHT", new_y="TOP")
        self.set_xy(x0, y0 + hh)
        # body rows
        self.set_font("helvetica", "", 10); self.set_text_color(35, 40, 55)
        self.set_draw_color(120, 125, 150)
        fill = False
        for row in rows:
            rh = max(self._cell_height(w - 2, c) for w, c in zip(widths, row)) + 2.4
            self.check_page_break(rh + 2)
            y0 = self.get_y()
            if fill:
                self.set_fill_color(238, 240, 250)
            else:
                self.set_fill_color(255, 255, 255)
            for i, (w, cell) in enumerate(zip(widths, row)):
                cx = x0 + sum(widths[:i])
                self.rect(cx, y0, w, rh, "DF")
                self.set_xy(cx + 1, y0 + 1.2)
                self.multi_cell(w - 2, 5.2, str(cell), new_x="RIGHT", new_y="TOP")
            self.set_xy(x0, y0 + rh)
            fill = not fill
        self.ln(3)


def build():
    ASSETS.mkdir(parents=True, exist_ok=True)
    diagram = make_diagram(ASSETS / "architecture.png")

    pdf = Guide(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(True, margin=22)
    pdf.set_margins(10, 12, 10)

    # ---- cover ----
    pdf.add_page()
    pdf.set_fill_color(14, 18, 38); pdf.rect(0, 0, 210, 297, "F")
    pdf.set_fill_color(99, 102, 241); pdf.rect(0, 118, 210, 3, "F")
    pdf.set_fill_color(6, 182, 212); pdf.rect(0, 121, 210, 3, "F")
    pdf.ln(52)
    pdf.set_font("helvetica", "B", 30); pdf.set_text_color(255, 255, 255)
    pdf.multi_cell(0, 13, "Multi-Agent Workflow\nAutomation", align="C")
    pdf.ln(4)
    pdf.set_font("helvetica", "", 15); pdf.set_text_color(165, 243, 252)
    pdf.multi_cell(0, 8, "AgentFlow - what was built, how it works,\nand every technology used", align="C")
    pdf.ln(14)
    pdf.set_font("helvetica", "", 12); pdf.set_text_color(200, 210, 235)
    pdf.multi_cell(0, 7,
        "Six specialised agents - Planner, Researcher, Analyst, Writer,\n"
        "Verifier and Executor - collaborate on your goal through a live,\n"
        "transparent pipeline with a human approval gate.\n\n"
        "Companion to the runnable app in this folder:\n"
        "run.bat  or  python app.py   ->   http://127.0.0.1:5100", align="C")
    pdf.ln(30)
    pdf.set_font("helvetica", "", 11); pdf.set_text_color(148, 163, 184)
    pdf.cell(0, 7, "Complete Guide  |  Architecture - Agents - UI - API - Testing", align="C")
    pdf.add_page()

    # ---- TOC ----
    pdf.h1("Contents")
    toc = [
        "1. What is Multi-Agent Workflow Automation?",
        "2. What I built for you: AgentFlow",
        "3. Architecture (with diagram)",
        "4. The six agents, explained one by one",
        "5. The four workflow templates",
        "6. Orchestration patterns: what was chosen and why",
        "7. End-to-end walkthrough (a real test run)",
        "8. The modern responsive UI, explained",
        "9. Backend, API and data, explained",
        "10. Technology stack used (and why each piece)",
        "11. Security, guardrails and reliability",
        "12. File-by-file map of the project",
        "13. How to run it",
        "14. Testing and verification results",
        "15. Screenshots (desktop and mobile)",
        "16. Honest limitations of this version",
        "17. Future enhancements (roadmap)",
        "18. FAQ and troubleshooting",
        "19. Glossary",
    ]
    pdf.set_font("helvetica", "", 12); pdf.set_text_color(35, 40, 55)
    for t in toc:
        pdf.cell(0, 8, t); pdf.ln()
    pdf.body("How to use this guide: Sections 1-2 give the concept in plain language. "
             "Sections 3-10 explain every moving part of the actual project. "
             "Sections 13-15 show exactly how to run it and the proof that it works.")

    # ---- 1 ----
    pdf.h1("1. What is Multi-Agent Workflow Automation?")
    pdf.body("It is the combination of two ideas. Workflow automation means an event starts a process, "
             "steps run in a defined order (or in parallel), data flows between them, and retries, logging "
             "and approvals are handled centrally. A multi-agent system means instead of one giant prompt, "
             "several specialised agents each own one role - planner, researcher, writer, checker - use their "
             "own tools, and hand structured results to each other.")
    pdf.body("Put together: a trigger starts a durable workflow whose steps are autonomous, tool-using agents "
             "with clear roles, shared state, checkpoints, and a human approval gate before anything irreversible happens.")
    pdf.table(["Approach", "Best for"],
              [["Plain workflow (n8n, Zapier, cron + scripts)", "Deterministic, fully known steps"],
               ["Single agent with tools", "Open-ended tasks with one clear role"],
               ["Multi-agent workflow (this project)", "Long tasks needing different specialisations, parallel work, or an independent verifier"]],
              [62, 128])
    pdf.body("Rule of thumb: multiple agents pay off when one agent's instructions get overloaded, when subtasks "
             "can run in parallel, or when you need a verifier that does not share the maker's blind spots. "
             "Otherwise a single agent plus good tools is cheaper and more reliable.")

    # ---- 2 ----
    pdf.h1("2. What I built for you: AgentFlow")
    pdf.body("AgentFlow is a complete, runnable web app. You type a goal, pick a workflow template, audience "
             "and tone, and press Run. The team works live on screen: you see each agent light up, write its "
             "contribution, and append to a terminal-style log. After the Verifier scores the draft, the workflow "
             "pauses at a human approval gate. Only when you click 'Approve & Execute' does the Executor package "
             "the final deliverable, which you can read formatted in the page or download as a Markdown file.")
    pdf.bullets([
        "6 specialised agents with distinct roles, colours and icons (Section 4).",
        "4 ready-made workflow templates: Lead Research & Outreach, Research Report, Content Creation, Business Task Automation (Section 5).",
        "Live pipeline visualisation: animated agent cards, progress bar, streaming log, per-agent timing.",
        "Independent Verifier running 7 quality checks and producing a 0-100 score - the maker is not the checker.",
        "Human-in-the-loop approval gate between verification and execution.",
        "Run history saved in SQLite, so your runs survive restarts.",
        "REST API for every operation, so the engine can be driven from scripts or other apps.",
        "Modern dark glassmorphism UI that fully adapts to phones, tablets and desktops (Section 8).",
        "No installation beyond Flask, no API key, no internet needed: the agents use deterministic text analysis, so results are free and reproducible (see honest limitations, Section 16).",
    ])

    # ---- 3 ----
    pdf.h1("3. Architecture")
    pdf.image(str(diagram), x=10, w=190)
    pdf.body("Figure 1 - System architecture. Top row: the three layers that talk over HTTP. Middle: the "
             "orchestrator. Bottom: the six agent steps, the approval gate, and the final deliverable.")
    pdf.h2("Layer by layer")
    pdf.table(["Layer", "Responsibility", "Where it lives"],
              [["Browser UI", "Goal form, template picker, live pipeline, logs, charts, history. Polls the API every 700 ms while a run is active.", "templates/index.html, static/"],
               ["Flask API", "Thin HTTP wrapper: /api/meta, POST /api/run, GET /api/runs/<id>, GET /api/runs, POST approve, download.", "app.py"],
               ["Orchestrator", "Deterministic brain: decides who runs next, enforces the approval gate, times steps, writes logs, persists state.", "core/workflows.py"],
               ["Agents", "Smart workers. Each takes the shared state, does one job, returns a typed output plus log lines.", "core/agents.py"],
               ["Storage", "SQLite file data/runs.db: every run's full payload (goal, outputs, logs, status) for history and restart recovery.", "core/workflows.py"]],
              [28, 92, 70])
    pdf.body("The key design decision: the orchestrator is plain, predictable code - a fixed graph, not an LLM "
             "deciding what happens next. The agents do the clever work inside their own step. This combination "
             "(deterministic orchestration with agentic nodes) is the production-sane pattern: the flow is "
             "auditable, resumable and testable, while each step stays flexible.")

    # ---- 4 ----
    pdf.h1("4. The six agents, explained one by one")
    pdf.body("Every agent follows the same contract: input = the shared run state (goal, audience, tone, and "
             "earlier agents' outputs); output = a structured dictionary stored on the run record, plus human-readable "
             "log lines for the terminal. Because the contract is fixed, an agent powered by a real LLM can replace "
             "a deterministic one without changing anything else.")
    pdf.table(["#", "Agent (role)", "Input -> Output", "What it actually does here"],
              [["1", "Nova - Planner/Router", "goal -> intent, keywords, 6-step plan", "Extracts the dominant themes (keyword frequency, stop-words removed), classifies the template intent, builds the ordered plan."],
               ["2", "Scout - Researcher", "plan -> findings, topic", "Produces evidence-led findings: core subject, audience need, key entities, the evidence standard, and gaps to confirm. No invented facts."],
               ["3", "Titan - Analyst", "findings -> scored themes, risks, opportunities", "Scores each theme 0-100, ranks them, names the top priority, and lists risks with mitigations."],
               ["4", "Scribble - Writer", "analysis -> structured draft (Markdown)", "Writes the full draft: objective, key findings, scored analysis, recommended approach, risks, conclusion - in the chosen audience/tone."],
               ["5", "Shield - Verifier", "draft -> 7 checks, score, verdict", "Independent checker. Verifies objective present, grounded in the goal, findings covered, prioritisation shown, no placeholders, tone honoured, usable length. Score >= 70 = PASS."],
               ["6", "Bolt - Executor", "approved draft -> final deliverable", "Runs ONLY after your approval. Appends quality score, approval note and a next-actions checklist; unlocks the .md download."]],
              [8, 38, 52, 92])
    pdf.body("Worked micro-example: for the goal 'Should a fresher learn Python backend or frontend first...', "
             "Nova extracts themes like python, backend, frontend, internship. Titan scores 'python' highest. "
             "Scribble leads the draft with that priority. Shield checks the draft actually contains an objective, "
             "the analysis, the right tone and no placeholder text before you ever see the Approve button light up.")

    # ---- 5 ----
    pdf.h1("5. The four workflow templates")
    pdf.table(["Template", "Use it for", "Built-in example goal"],
              [["Lead Research & Outreach", "Research a company/topic, score fit, draft personalised outreach", "Find software internships at Delhi NCR startups and draft outreach emails..."],
               ["Research Report", "Turn a question into a structured, evidence-led report", "Should a fresher learn Python backend or frontend first...?"],
               ["Content Creation", "Blog posts, LinkedIn posts, campaign content", "Write a beginner-friendly LinkedIn post about my 30-day Python challenge"],
               ["Business Task Automation", "Meeting/task summaries, decisions, risks, action checklists", "Plan the launch of a small online course: modules, risks, promotion..."]],
              [42, 62, 86])
    pdf.body("Templates select the workflow label and example; the same six-agent pipeline serves all of them. "
             "In a production version each template would get its own agent toolset (for example, email-finding "
             "tools for outreach, web search for research reports).")

    # ---- 6 ----
    pdf.h1("6. Orchestration patterns: what was chosen and why")
    pdf.table(["Pattern", "How it works", "Used here?"],
              [["Sequential pipeline", "A -> B -> C, each refines the last output", "YES - the backbone: Planner -> ... -> Executor"],
               ["Generator-Verifier pair", "One agent produces, a separate agent checks against a rubric", "YES - Scribble writes, Shield verifies (7 checks)"],
               ["Human-in-the-loop gate", "Pause before irreversible/external actions for approval", "YES - mandatory pause before Bolt executes"],
               ["Supervisor / router", "One agent classifies and delegates to specialists", "Planner classifies intent, but routing itself is fixed code (safer)"],
               ["Fan-out / map-reduce", "Many workers in parallel, one synthesises", "Not yet - natural next step for Scout/Titan"],
               ["Hierarchical teams / debate / blackboard", "Managers, arguing agents, shared-board reactions", "Designed out deliberately - complexity without payoff at this scale"]],
              [42, 78, 70])
    pdf.body("Why not let an LLM-supervisor improvise the whole flow? Because then behaviour is unpredictable, "
             "costs are unbounded, and debugging is painful. A fixed graph with smart steps gives you 90% of the "
             "flexibility with none of the chaos - and you can add a supervisor later, measured, if a bottleneck appears.")

    # ---- 7 ----
    pdf.h1("7. End-to-end walkthrough (a real test run)")
    pdf.body("The following is an actual automated test run executed against this app (see Section 14 for the "
             "full verified results):")
    pdf.bullets([
        "Goal submitted: 'Should a fresher learn Python backend or frontend first to get an internship in 3 months?' (Research Report template, audience: Students & freshers, tone: Professional).",
        "API returned HTTP 201 with run id ab38435f4e, status 'running'.",
        "Nova, Scout, Titan, Scribble and Shield each ran in order; the UI cards lit up one by one and the progress bar advanced 17% -> 33% -> 50% -> 67% -> 83%.",
        "Shield scored the draft 100/100 and the run paused at status 'awaiting_approval' - Bolt still idle, exactly as designed.",
        "POST /approve returned 200; Bolt executed; status became 'completed' with a 2,042-character final deliverable.",
        "GET /download returned 200 (the .md file). History endpoint listed the run. Invalid input correctly returned 400; unknown run id correctly returned 404.",
    ])
    pdf.body("That single walkthrough exercises every architectural promise: fixed graph, generator-verifier "
             "separation, approval gate, persistence, typed handoffs and error handling.")

    # ---- 8 ----
    pdf.h1("8. The modern responsive UI, explained")
    pdf.body("The interface is a single page (no framework, no build step) styled with hand-written CSS and "
             "driven by vanilla JavaScript. Open live, it uses a dark glassmorphism theme: translucent panels "
             "with backdrop blur over an animated gradient-mesh background with drifting colour blobs and a "
             "subtle grid overlay.")
    pdf.h2("What's on screen")
    pdf.bullets([
        "Sticky top bar: brand, live-status pill, API shortcut, avatar; hamburger button on small screens.",
        "Sidebar: workspace navigation, the six team members with their colour dots, and a 'How it works' card.",
        "Hero: headline with animated gradient text, plus KPI cards whose numbers count up when the page loads.",
        "Workflow Builder: four selectable template cards, goal textarea, audience/tone selects, complexity slider (1-5), Run and Try-an-example buttons, inline validation errors.",
        "Live Pipeline: progress bar with percentage, six agent cards (idle -> pulsing 'working' -> green 'done'; Bolt shows a dashed amber approval state), and an auto-scrolling terminal log.",
        "Output tabs: Result (Markdown rendered to formatted HTML), Agent outputs (raw structured JSON per agent), Verifier (pass/fail checklist), Metrics (live canvas bar chart of ms-per-agent plus a conic-gradient quality-score ring).",
        "Run History: every past run with template, goal snippet, date, score and colour-coded status badge.",
        "Toast notifications for run started / approved / errors.",
    ])
    pdf.h2("Responsive behaviour (breakpoints)")
    pdf.table(["Breakpoint", "Layout change"],
              [["> 1100 px", "Full desktop: sidebar + content, 6 agent cards in a row, 4 template cards"],
               ["<= 1100 px", "Hero stacks; agent cards 3-up; templates 2-up"],
               ["<= 820 px", "Sidebar becomes an off-canvas drawer toggled by the hamburger; form rows stack; metrics stack"],
               ["<= 560 px", "Agent cards 2-up, templates 1-up, buttons full-width, KPI cards 2-up, history rows compress"],
               ["prefers-reduced-motion", "Animations/transitions disabled for users who request reduced motion"]],
              [42, 148])
    pdf.body("Details that make it feel premium: focus-visible outlines for keyboard users, aria-live on the log, "
             "radiogroup semantics on the template picker, smooth scrolling, hover lift on cards, animated blob "
             "background, and a live clock-free design that stays legible outdoors on a phone. The charts are drawn "
             "with the browser Canvas API - no chart library needed.")

    # ---- 9 ----
    pdf.h1("9. Backend, API and data, explained")
    pdf.table(["Endpoint", "Method", "Purpose"],
              [["/", "GET", "Serves the single-page UI"],
               ["/api/meta", "GET", "Agents + templates (the UI renders itself from this)"],
               ["/api/run", "POST", "Start a workflow: {template, goal, audience, tone, complexity}. Returns 201 + run, or 400 for a too-vague goal"],
               ["/api/runs/<id>", "GET", "Full live run record: agent states, outputs, logs, progress, score, final"],
               ["/api/runs", "GET", "Recent run history, newest first"],
               ["/api/runs/<id>/approve", "POST", "Human approval gate: unlocks and runs the Executor"],
               ["/api/runs/<id>/download", "GET", "Final deliverable as a downloadable .md (409 until ready)"]],
              [52, 20, 118])
    pdf.h2("Run lifecycle (state machine)")
    pdf.body("running (agents 1-5) -> awaiting_approval (gate, progress 83%) -> running (Bolt) -> completed (100%). "
             "Any unexpected exception lands in failed with the error in the log instead of leaving the UI hanging. "
             "Runs execute on background threads; the browser polls every 700 ms. The full run record is written to "
             "SQLite at every step (INSERT OR REPLACE), so history - and even a run paused at the gate - survives a restart.")
    pdf.body("Shared state shape: {id, template, goal, audience, tone, complexity, status, progress, agents{...}, "
             "logs[], data{planner, researcher, analyst, writer, verifier, executor}, final, score}. Each agent reads "
             "only the fields it needs - the same discipline a real multi-agent system needs.")

    # ---- 10 ----
    pdf.h1("10. Technology stack used (and why each piece)")
    pdf.table(["Technology", "Role in this project", "Why chosen"],
              [["Python 3.14", "Backend language; agents + orchestrator", "Already on this machine; fast to write, readable, huge ecosystem"],
               ["Flask 3.1", "HTTP server, routing, JSON APIs", "Tiny, dependency-light, perfect for a local tool; no build step"],
               ["SQLite (stdlib)", "Run persistence (data/runs.db)", "Zero-work database in one file; survives restarts; no server to run"],
               ["HTML + CSS (hand-written)", "Page structure and all visual design", "Full control of the modern look; responsive breakpoints by hand; nothing to install"],
               ["Vanilla JavaScript", "Live polling, tabs, charts, markdown-lite renderer, toasts", "No framework/build overhead; works offline; easy to audit"],
               ["Canvas API", "Metrics bar chart (ms per agent)", "Built into every browser; zero library weight"],
               ["Pillow", "Renders the architecture diagram in this PDF", "Already installed; precise drawing for boxes/arrows"],
               ["fpdf2", "Generates this PDF (headers, tables, cover)", "Pure-Python PDF writer; pip-installable in seconds"],
               ["Chrome headless", "Screenshot capture for verification", "Real-browser rendering proof for desktop + mobile layouts"],
               ["Threading (stdlib)", "Runs workflows in background threads", "Keeps the API responsive while agents work; no queue infra needed locally"]],
              [36, 64, 90])
    pdf.body("Deliberately NOT used, and why: no LLM API key (cost, keys on disk, network dependence - the agent "
             "contract is identical so an LLM agent can drop in later); no frontend framework such as React "
             "(a build toolchain for a single page adds friction without payoff); no LangGraph/CrewAI/AutoGen "
             "(excellent frameworks, but this project demonstrates the same fixed-graph pattern in transparent "
             "plain Python - Section 17 shows where they would slot in).")

    # ---- 11 ----
    pdf.h1("11. Security, guardrails and reliability")
    pdf.bullets([
        "Human approval gate: nothing is finalised, sent or downloaded as 'final' until a person clicks Approve - the paused state is enforced by the orchestrator, not by hoping an agent behaves.",
        "Input validation: goals under ~12 characters are rejected with HTTP 400 and a friendly message; unknown template ids fall back safely; unknown run ids return 404, premature downloads 409.",
        "Least-privilege by design: agents only read the shared state and return data - they have no shell, email or network tools in this version, so there is nothing dangerous for a prompt-injection to hijack.",
        "Bounded execution: fixed 6-step graph - loops and runaway costs are structurally impossible.",
        "Fail-loud reliability: exceptions mark the run failed with the error logged; state is persisted after every step, so a crash loses at most one step.",
        "Localhost binding: the server listens on 127.0.0.1 only - it is not exposed to your network.",
        "Production upgrades when you outgrow this: durable execution (Temporal), authenticated API, sandboxing for tool-using agents, treating all tool/web content as untrusted data, budget caps and OpenTelemetry/Langfuse tracing.",
    ])

    # ---- 12 ----
    pdf.h1("12. File-by-file map of the project")
    pdf.table(["File", "Contains"],
              [["app.py", "Flask entry point: routes for UI + all 6 API endpoints; runs on port 5100"],
               ["core/agents.py", "The 6 agents + AGENTS metadata (names, roles, icons, colours) + keyword/scoring helpers"],
               ["core/workflows.py", "4 templates, the Orchestrator (pipeline, gate, threads, timing, logs), SQLite persistence"],
               ["templates/index.html", "The single page: topbar, sidebar, hero/KPIs, builder, pipeline, output tabs, history"],
               ["static/css/style.css", "Design system: glassmorphism, animated background, agent cards, terminal, breakpoints at 1100/820/560px, reduced-motion"],
               ["static/js/app.js", "Boot, template picker, run/approve/download actions, 700 ms polling, markdown-lite renderer, canvas chart, score ring, history, toasts"],
               ["run.bat", "Double-click launcher (cd to folder, python app.py)"],
               ["requirements.txt", "Flask + fpdf2"],
               ["README.md", "Two-paragraph quick start + API table"],
               ["docs/generate_pdf.py", "This guide's generator (regenerates the PDF)"],
               ["docs/smoke_test.py", "Automated end-to-end test (run -> gate -> approve -> download)"],
               ["docs/assets/", "Architecture diagram + desktop/mobile screenshots used in this PDF"],
               ["data/runs.db", "SQLite run history (created automatically)"],
               ["Multi-Agent_Workflow_Automation_Guide.pdf", "This document"]],
              [52, 138])

    # ---- 13 ----
    pdf.h1("13. How to run it")
    pdf.bullets([
        "Open a terminal in the MultiAgentWorkflowAutomation folder.",
        "Install dependencies once:  pip install -r requirements.txt",
        "Start it:  python app.py   (or double-click run.bat)",
        "Open http://127.0.0.1:5100 in your browser. (Port 5100 is deliberate: your JobPilot app already uses 5000, so both can run side by side.)",
        "Pick a template (or press 'Try an example'), describe your goal, set audience/tone/complexity, press Run workflow.",
        "Watch the six agent cards and the terminal log. When Shield finishes, review the Result/Verifier tabs and click 'Approve & Execute'.",
        "Download the final .md, check Metrics, and see the run appear in Run History.",
    ])
    pdf.body("Stop with Ctrl+C in the terminal. No account, API key or internet connection is required at any point.")

    # ---- 14 ----
    pdf.h1("14. Testing and verification results")
    pdf.body("Verified two ways: (a) an automated in-process smoke test (docs/smoke_test.py) driving the real "
             "Flask app through its test client, and (b) real Chrome headless renders at desktop (1440px) and "
             "narrow/mobile (500px) viewport widths, screenshot-captured and visually inspected.")
    pdf.table(["Check", "Result"],
              [["GET / (page loads)", "200 OK"],
               ["GET /api/meta (agents + templates)", "200 OK - 6 agents, 4 templates"],
               ["POST /api/run (valid goal)", "201 Created, status running"],
               ["Pipeline progresses to gate", "awaiting_approval at 83%, Shield score 100/100, agents 1-5 done, Bolt idle"],
               ["POST /api/runs/<id>/approve", "200 OK - Executor unlocked"],
               ["Final state", "completed, 2,042-char deliverable, quality score present"],
               ["GET /api/runs/<id>/download", "200 OK (.md attachment)"],
               ["GET /api/runs (history persisted)", "Run listed from SQLite"],
               ["POST /api/run with vague goal 'hi'", "400 (correctly rejected)"],
               ["GET unknown run id", "404 (correctly handled)"],
               ["Desktop render 1440px", "Sidebar, hero, builder, pipeline all correct; KPI count-up animated"],
               ["Mobile render 500px", "Hamburger drawer, stacked hero/KPIs/cards, single-column templates - no clipped content"]],
              [78, 112])
    pdf.body("One honest note from testing: an earlier headless capture at 390px looked clipped on the right edge. "
             "Investigation showed that was a Chrome-headless artifact (it enforces a ~500px minimum window and "
             "crops the screenshot), not a page bug - the same page at a true 500px viewport renders perfectly, "
             "and real phones lay out at their true CSS viewport width where the <=560px rules apply.")

    # ---- 15 ----
    pdf.h1("15. Screenshots")
    pdf.h2("Desktop (1440px)")
    shots_d = ASSETS / "ui-desktop.png"
    if shots_d.exists():
        pdf.image(str(shots_d), x=10, w=190)
    pdf.body("Figure 2 - AgentFlow on desktop: sidebar team list, gradient hero, KPI cards, Workflow Builder "
             "with the four template cards, and the top of the Live Pipeline with all six agent cards.")
    pdf.h2("Mobile / narrow viewport (500px capture)")
    shots_m = ASSETS / "ui-mobile.png"
    if shots_m.exists():
        pdf.image(str(shots_m), x=55, w=100)
    pdf.body("Figure 3 - The same page at a phone-width viewport: hamburger menu, stacked hero, 2x2 KPI grid, "
             "single-column template cards. Further down the page the agent grid becomes 2-up and buttons go full-width.")

    # ---- 16 ----
    pdf.h1("16. Honest limitations of this version")
    pdf.bullets([
        "Agents are deterministic, not LLM-powered: they analyse your goal text with keyword extraction, scoring and structured templating. Output quality follows the specificity of your goal - it will not match GPT/Claude-class writing, and that trade-off is deliberate (free, offline, reproducible).",
        "Research is goal-internal: Scout works from your goal text only; it does not browse the web. Adding a search tool is a drop-in agent swap (Section 17).",
        "Single-user, localhost, dev server: Flask's built-in server and in-memory threads are for local use, not production hosting. Auth, rate limiting and a WSGI server would be needed for the public internet.",
        "Polling instead of push: the UI refreshes every 700 ms rather than using WebSockets/SSE - invisible to you, but SSE is the production choice.",
        "Runs are kept in threads + SQLite; there is no cross-machine queue (Temporal/Redis) - unnecessary on one laptop.",
    ])

    # ---- 17 ----
    pdf.h1("17. Future enhancements (roadmap)")
    pdf.bullets([
        "LLM-backed agents: swap any RUNNERS entry for an OpenAI/Anthropic call behind the same typed contract; add structured-output validation (e.g. Pydantic) at every handoff.",
        "Real tools via MCP: web search for Scout, email-finding for outreach, file/DB tools for Titan - each agent with least-privilege tool scopes.",
        "Fan-out: parallel Scouts per sub-question, merged by Titan (map-reduce) once latency matters.",
        "Durable execution: Temporal or LangGraph checkpointing so multi-hour workflows resume after crashes/deploys.",
        "Frameworks if you want them: LangGraph (graph/state-machine orchestration), CrewAI (role teams), AutoGen/AG2 (conversational agents), OpenAI Agents SDK (handoffs + guardrails) - all would sit where core/workflows.py sits today.",
        "Push updates: Server-Sent Events instead of polling; auth + per-user inboxes for the approval queue.",
        "Observability: per-step traces (Langfuse/LangSmith/OpenTelemetry), token budgets, eval suites for Shield's rubric.",
        "Template packs: per-template toolsets and output formats (PDF export, email send via your JobPilot-style Gmail flow - with the same approval gate).",
    ])

    # ---- 18 ----
    pdf.h1("18. FAQ and troubleshooting")
    pdf.table(["Question", "Answer"],
              [["Nothing loads at 127.0.0.1:5100", "Check the terminal shows 'Running on http://127.0.0.1:5100'. If port 5100 is busy, close that app or edit the port at the bottom of app.py."],
               ["It opened JobPilot instead", "JobPilot uses port 5000 - AgentFlow is on 5100. Make sure the URL says 5100."],
               ["Run button says goal too short", "Describe the goal in a full sentence (12+ characters) - agents need specifics to research and score."],
               ["Approve button is greyed out", "It only enables when Shield finishes and the run reaches awaiting_approval. Poll a second or two after the pipeline looks done."],
               ["Where are my runs stored?", "data/runs.db (SQLite). Delete the file to wipe history; the app recreates it."],
               ["Can it use a real AI model?", "Yes - replace a runner in core/agents.py with an LLM call returning the same dict shape. Nothing else changes."],
               ["pip install fails offline", "Flask is already installed on this machine; fpdf2 is only needed to regenerate this PDF, not to run the app."]],
              [52, 138])

    # ---- 19 ----
    pdf.h1("19. Glossary")
    pdf.table(["Term", "Meaning"],
              [["Agent", "A specialised worker with one role, its own instructions/tools, and typed input/output."],
               ["Orchestrator", "The deterministic controller that decides which agent runs next and enforces gates/limits."],
               ["Shared state / blackboard", "The single run record every agent reads from and writes to."],
               ["Handoff", "The structured output one agent passes to the next (here: entries in run['data'])."],
               ["Generator-Verifier", "Pairing a producer agent with an independent checker agent (Scribble + Shield)."],
               ["Approval gate", "A mandatory pause where a human must approve before execution continues."],
               ["MCP", "Model Context Protocol - the emerging standard for connecting tools to agents."],
               ["Fan-out / map-reduce", "Running many workers in parallel, then synthesising their results into one output."],
               ["Idempotency", "Designing actions so repeating them causes no duplicate side effects (safe retries)."],
               ["Durable execution", "Workflow engines (e.g. Temporal) that checkpoint and resume long runs after crashes."]],
              [42, 148])
    pdf.ln(4)
    pdf.body("End of guide. To regenerate after editing code or screenshots:  python docs/generate_pdf.py")
    pdf.body("Project folder: MultiAgentWorkflowAutomation/  |  App: http://127.0.0.1:5100  |  "
             "Stack: Python + Flask + SQLite + vanilla HTML/CSS/JS + Canvas, PDF by fpdf2 + Pillow.")

    pdf.output(str(OUT))
    print(f"Wrote {OUT} ({OUT.stat().st_size:,} bytes, {pdf.pages_count} pages)")


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    build()
