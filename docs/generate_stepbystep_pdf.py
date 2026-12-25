"""Generate Step-by-Step_Working_and_Tech-Stack_Guide.pdf.

Companion to Multi-Agent_Workflow_Automation_Guide.pdf: this one focuses on
  (A) what YOU do, step by step, (B) what the SYSTEM does internally,
  step by step, (C) each agent's internal working, and (D) the tech stack.

Run:  python docs/generate_stepbystep_pdf.py
Requires: fpdf2, Pillow.  Text is ASCII/cp1252-safe for core PDF fonts.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from fpdf import FPDF

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "docs" / "assets"
OUT = ROOT / "Step-by-Step_Working_and_Tech-Stack_Guide.pdf"


# ---------------------------------------------------------------- diagrams
def _fonts():
    try:
        return (ImageFont.truetype("arialbd.ttf", 34), ImageFont.truetype("arialbd.ttf", 26),
                ImageFont.truetype("arial.ttf", 23), ImageFont.truetype("arial.ttf", 20))
    except Exception:
        f = ImageFont.load_default()
        return f, f, f, f


def journey_diagram(path):
    """User journey, steps 1-8 left to right (two rows of four)."""
    W, H = 1700, 760
    img = Image.new("RGB", (W, H), (10, 15, 30))
    d = ImageDraw.Draw(img)
    f_t, f_h, f_b, f_s = _fonts()
    d.text((W / 2, 24), "Your journey - 8 steps, about 30 seconds", font=f_t, fill=(255, 255, 255), anchor="ma")
    steps = [
        ("1 OPEN", "app + pick a", "template card"),
        ("2 WRITE", "your goal in", "the text box"),
        ("3 SET", "audience, tone,", "complexity 1-5"),
        ("4 RUN", "press Run", "workflow"),
        ("5 WATCH", "6 agent cards", "light up live"),
        ("6 READ", "draft + Shield's", "7 checks/score"),
        ("7 APPROVE", "click Approve", "& Execute"),
        ("8 GET", "final file -", "read / download"),
    ]
    cols = [(109, 72, 180), (8, 120, 140), (150, 98, 8), (170, 35, 95),
            (35, 80, 170), (16, 120, 60), (190, 130, 10), (20, 140, 110)]
    for i, (t, l1, l2) in enumerate(steps):
        row, col = divmod(i, 4)
        x = 55 + col * 415
        y = 120 + row * 320
        fill = cols[i]
        d.rounded_rectangle([x, y, x + 350, y + 230], radius=26, fill=fill, outline=(255, 255, 255), width=2)
        d.ellipse([x + 130, y + 18, x + 220, y + 108], fill=(255, 255, 255))
        d.text((x + 175, y + 38), str(i + 1) if False else t.split()[0], font=f_h, fill=fill, anchor="ma")
        d.text((x + 175, y + 126), t, font=f_h, fill=(255, 255, 255), anchor="ma")
        d.text((x + 175, y + 166), l1, font=f_b, fill=(235, 240, 255), anchor="ma")
        d.text((x + 175, y + 198), l2, font=f_b, fill=(235, 240, 255), anchor="ma")
        if col < 3:
            d.line([x + 355, y + 115, x + 408, y + 115], fill=(148, 197, 255), width=6)
            d.polygon([(x + 414, y + 115), (x + 396, y + 104), (x + 396, y + 126)], fill=(148, 197, 255))
        if i == 3:
            d.line([x + 500, y + 240, x + 500, y + 305], fill=(148, 197, 255), width=6)
            d.polygon([(x + 500, y + 315), (x + 489, y + 297), (x + 511, y + 297)], fill=(148, 197, 255))
    d.text((W / 2, 712), "Steps 1-4 take seconds. Step 5 runs itself (~3s). Steps 6-8 are yours.", font=f_s, fill=(148, 163, 184), anchor="ma")
    img.save(path)
    return path


def flow_diagram(path):
    """Internal request flow, top to bottom."""
    W, H = 1500, 1050
    img = Image.new("RGB", (W, H), (10, 15, 30))
    d = ImageDraw.Draw(img)
    f_t, f_h, f_b, f_s = _fonts()
    d.text((W / 2, 24), "Inside the system - one Run click, end to end", font=f_t, fill=(255, 255, 255), anchor="ma")
    rows = [
        ("BROWSER (JS)", "fetch POST /api/run  {template, goal, audience, tone, complexity}", (38, 48, 110)),
        ("FLASK API", "validate goal (>= ~12 chars)  ->  create run record (id, status=running)", (14, 92, 110)),
        ("ORCHESTRATOR THREAD", "fixed graph: planner -> researcher -> analyst -> writer -> verifier", (120, 45, 110)),
        ("EACH AGENT STEP", "run agent -> store output + logs + ms timing -> save to SQLite", (16, 120, 60)),
        ("DB SAVED + UI POLLS", "every 700 ms the page GETs /api/runs/<id> and re-renders live", (150, 98, 8)),
        ("APPROVAL GATE", "83% - Shield score shown - WAITS for your click (by design)", (140, 95, 10)),
        ("YOU CLICK APPROVE", "POST /api/runs/<id>/approve  ->  Bolt (Executor) packages final", (35, 80, 170)),
        ("DONE 100%", "/download serves the .md  |  run stays in history (SQLite)", (16, 120, 60)),
    ]
    y = 105
    for title, line, col in rows:
        d.rounded_rectangle([220, y, 1280, y + 92], radius=18, fill=col, outline=(255, 255, 255), width=2)
        d.text((750, y + 12), title, font=f_h, fill=(255, 255, 255), anchor="ma")
        d.text((750, y + 52), line, font=f_b, fill=(225, 232, 255), anchor="ma")
        if y + 92 < 985:
            d.line([750, y + 96, 750, y + 124], fill=(148, 197, 255), width=5)
            d.polygon([(750, y + 132), (739, y + 114), (761, y + 114)], fill=(148, 197, 255))
        y += 122
    img.save(path)
    return path


# -------------------------------------------------------------------- PDF
class Guide(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("helvetica", "I", 9); self.set_text_color(110, 120, 145)
        self.cell(0, 8, "AgentFlow - Step-by-Step Working & Tech Stack", align="L"); self.ln(10)
        self.set_draw_color(200, 205, 220); self.line(10, self.get_y(), 200, self.get_y()); self.ln(4)

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-15); self.set_font("helvetica", "", 9); self.set_text_color(110, 120, 145)
        self.cell(0, 8, f"Page {self.page_no()}", align="C")

    def h1(self, txt):
        self.set_font("helvetica", "B", 16); self.set_text_color(30, 35, 70)
        self.ln(3); self.multi_cell(0, 8.5, txt); self.ln(1)
        self.set_draw_color(99, 102, 241); self.set_line_width(0.8)
        self.line(10, self.get_y(), 88, self.get_y()); self.ln(4)

    def h2(self, txt):
        self.check_page_break(14)
        self.set_font("helvetica", "B", 12.5); self.set_text_color(55, 48, 140)
        self.multi_cell(0, 7, txt); self.ln(1)

    def body(self, txt):
        self.set_font("helvetica", "", 11); self.set_text_color(35, 40, 55)
        self.multi_cell(0, 6.2, txt); self.ln(2)

    def bullets(self, items):
        self.set_font("helvetica", "", 11); self.set_text_color(35, 40, 55)
        for it in items:
            self.set_x(10)
            self.set_font("helvetica", "B", 11); self.cell(6, 6.2, "-")
            self.set_font("helvetica", "", 11)
            self.multi_cell(177, 6.2, it, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def numbered(self, items):
        self.set_font("helvetica", "", 11); self.set_text_color(35, 40, 55)
        for i, it in enumerate(items, 1):
            self.set_x(10)
            self.set_font("helvetica", "B", 11); self.set_text_color(55, 48, 140)
            self.cell(9, 6.2, f"{i}.")
            self.set_font("helvetica", "", 11); self.set_text_color(35, 40, 55)
            self.multi_cell(174, 6.2, it, new_x="LMARGIN", new_y="NEXT")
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
        self.set_font("helvetica", "", 10); self.set_text_color(35, 40, 55)
        self.set_draw_color(120, 125, 150)
        fill = False
        for row in rows:
            rh = max(self._cell_height(w - 2, c) for w, c in zip(widths, row)) + 2.4
            self.check_page_break(rh + 2)
            y0 = self.get_y()
            self.set_fill_color(238, 240, 250) if fill else self.set_fill_color(255, 255, 255)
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
    journey = journey_diagram(ASSETS / "journey.png")
    flow = flow_diagram(ASSETS / "internal-flow.png")

    pdf = Guide(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(True, margin=22)
    pdf.set_margins(10, 12, 10)

    # ---- cover ----
    pdf.add_page()
    pdf.set_fill_color(14, 18, 38); pdf.rect(0, 0, 210, 297, "F")
    pdf.set_fill_color(99, 102, 241); pdf.rect(0, 118, 210, 3, "F")
    pdf.set_fill_color(6, 182, 212); pdf.rect(0, 121, 210, 3, "F")
    pdf.ln(50)
    pdf.set_font("helvetica", "B", 29); pdf.set_text_color(255, 255, 255)
    pdf.multi_cell(0, 13, "How AgentFlow Works\nStep by Step", align="C")
    pdf.ln(3)
    pdf.set_font("helvetica", "", 14); pdf.set_text_color(165, 243, 252)
    pdf.multi_cell(0, 8, "Your clicks, the codepath, each agent's brain,\nand the complete tech stack - explained simply", align="C")
    pdf.ln(18)
    pdf.set_font("helvetica", "", 12); pdf.set_text_color(200, 210, 235)
    pdf.multi_cell(0, 7,
        "Part A  What you do, step by step (the demo)\n"
        "Part B  What the system does inside, step by step\n"
        "Part C  How each of the 6 agents actually works\n"
        "Part D  The tech stack - every tool, why, and where\n\n"
        "App: http://127.0.0.1:5100   |   Full guide: Multi-Agent_Workflow_Automation_Guide.pdf", align="C")
    pdf.ln(24)
    pdf.set_font("helvetica", "", 11); pdf.set_text_color(148, 163, 184)
    pdf.cell(0, 7, "Step-by-Step Working & Tech Stack  |  Companion PDF", align="C")
    pdf.add_page()

    pdf.h1("Contents")
    pdf.set_font("helvetica", "", 12); pdf.set_text_color(35, 40, 55)
    for t in ["Part A - What you do, step by step (your demo script)",
              "Part B - What happens inside, step by step (click -> code -> output)",
              "Part C - How each agent works inside (Nova to Bolt)",
              "Part D - Tech stack: every technology, its role, why it was chosen, where it lives",
              "Part E - File map: which file uses which technology",
              "Part F - API reference with a real example",
              "Part G - Key concepts in plain words",
              "Part H - How to run it + troubleshooting + demo prompts"]:
        pdf.cell(0, 8, t); pdf.ln()
    pdf.body("Read Part A if you only need to present a demo. Read Part B if a teacher/examiner asks 'what "
             "happens when I click Run?' Read Part D if asked 'what tech stack did you use?'")

    # ---- Part A ----
    pdf.h1("Part A - What you do, step by step")
    pdf.image(str(journey), x=10, w=190)
    pdf.body("Figure 1 - Your journey in 8 steps.")
    pdf.numbered([
        "Open the app: http://127.0.0.1:5100 (or double-click run.bat in the project folder). You see the AgentFlow page: sidebar team list, hero, Workflow Builder.",
        "Pick a template card: Lead Research & Outreach / Research Report / Content Creation / Business Task Automation. Clicking one highlights it (violet border). You can also press 'Try an example' to auto-fill a sample goal.",
        "Write your goal in the big text box: one clear sentence is enough, e.g. 'Should a fresher learn Python backend or frontend first to get an internship in 3 months?'",
        "Set Audience (who will read it), Tone (Professional/Friendly/Concise/Persuasive/Technical) and Complexity (slider 1-5).",
        "Press 'Run workflow'. The button disables while the team works; validation errors (goal too vague) appear in red next to the button.",
        "Watch the Live Pipeline: the progress bar fills, agent cards light up one by one (Nova -> Scout -> Titan -> Scribble -> Shield), and the dark terminal log streams what each agent did.",
        "At 83% the workflow PAUSES. Read the draft in the Output > Result tab, check Shield's marks in the Verifier tab, and glance at Metrics if you like.",
        "Click the green 'Approve & Execute'. Bolt packages the final document; the Result now shows the finished deliverable with quality score + next-actions checklist.",
        "Download: 'Download .md' saves the final document to your computer. Your run also appears in Run History at the bottom, saved even if you restart the app.",
    ])
    pdf.body("Demo tip (under a minute): use the Try-an-example button so you cannot mistype, narrate each card "
             "lighting up, pause on the approval gate to explain 'nothing is finalised without a human', then approve and download live.")

    # ---- Part B ----
    pdf.h1("Part B - What happens inside, step by step")
    pdf.image(str(flow), x=28, w=154)
    pdf.body("Figure 2 - One click on Run, end to end, inside the system.")
    pdf.h2("B1. Your click leaves the browser")
    pdf.body("app.js collects {template, goal, audience, tone, complexity} and sends fetch POST /api/run as JSON. "
             "While you wait, the page disables buttons so you cannot start two runs by double-clicking.")
    pdf.h2("B2. Flask validates and creates the run")
    pdf.body("app.py checks the goal is at least ~12 characters; anything vaguer returns HTTP 400 with a friendly "
             "error (you saw this as the red text). A valid request creates a run record: a 10-character id, status "
             "'running', progress 0, six agent cards all 'idle', empty logs - and immediately starts a background "
             "thread so the page never freezes. The API replies HTTP 201 with the run record.")
    pdf.h2("B3. The orchestrator runs the fixed graph")
    pdf.body("core/workflows.py Orchestrator walks the pipeline in order: planner, researcher, analyst, writer, "
             "verifier. For each step it: marks the card 'running' in the UI data, sleeps 0.55s (so you can actually "
             "see each agent work - the demo pacing), calls that agent's function with the shared state, stores its "
             "output + log lines + measured milliseconds, bumps progress (17/33/50/67/83%), and SAVES the whole run "
             "to SQLite. If any step throws, the run is marked 'failed' with the error in the log - the UI never hangs.")
    pdf.h2("B4. The page updates itself (polling)")
    pdf.body("Every 700 ms, app.js GETs /api/runs/<id>. On each reply it re-renders: progress bar %, agent card "
             "states/colours, any NEW log lines appended to the terminal (tracked by a counter so lines never "
             "duplicate), the Result/Verifier/Metrics tabs, and whether Approve/Download should be enabled.")
    pdf.h2("B5. The approval gate (the safety core)")
    pdf.body("After Shield, the orchestrator deliberately stops: status becomes 'awaiting_approval', the Executor "
             "card shows a dashed amber 'you approve' state, and the green Approve button enables. Nothing is "
             "finalised, and no download is offered, until a human clicks. This pause is enforced by plain Python "
             "code - it cannot be talked past by a prompt.")
    pdf.h2("B6. Approval -> Executor -> done")
    pdf.body("Your click sends POST /api/runs/<id>/approve. The orchestrator logs 'human approval received', runs "
             "Bolt, which appends the quality score + next-actions checklist to the draft, sets progress 100% and "
             "status 'completed', and saves again. The page stops polling, refreshes Run History, and enables "
             "Download - GET /api/runs/<id>/download streams the final Markdown file.")
    pdf.h2("B7. Why restarting the app loses nothing")
    pdf.body("Because the full run (goal, every agent output, logs, status) is written to SQLite after EVERY step "
             "(INSERT OR REPLACE), history - and even a run paused at the gate - survives a restart. On startup the "
             "orchestrator reloads recent runs from the database.")

    # ---- Part C ----
    pdf.h1("Part C - How each agent works inside")
    pdf.body("All six agents live in core/agents.py and share one contract: input = shared state (goal, audience, "
             "tone, complexity, template, and previous outputs in state['data']); output = (structured dict saved on "
             "the run, human log lines, measured ms). They are deterministic - no LLM API key, no internet - so the "
             "same goal always gives the same result. An LLM version would keep this exact contract.")
    pdf.table(["Agent", "How it works (its algorithm)", "Output it hands on"],
              [["1 NOVA\nPlanner", "Regex-extracts words, removes stop-words (the, and, your...), ranks by frequency -> top themes. Builds the 6-step plan.", "intent (template label), keywords list, plan steps"],
               ["2 SCOUT\nResearcher", "Turns Nova's themes into 5 evidence-led findings: core subject, audience need, entities to cover, evidence standard, gaps to confirm.", "findings[5], topic (your goal as title)"],
               ["3 TITAN\nAnalyst", "Scores top 5 themes: score = max(45, 92 - rank*9 - len mod 5); sorts descending; picks top_priority; lists 3 risks + opportunities.", "scored themes /100, risks, top_priority"],
               ["4 SCRIBBLE\nWriter", "Assembles a Markdown document from Scout+Titan outputs: Objective, Key findings, scored Analysis, Recommended approach, Risks, Conclusion - in your audience/tone.", "draft (Markdown), word_count"],
               ["5 SHIELD\nVerifier", "Runs 7 independent checks on the draft (objective present, grounded in goal, findings covered, analysis shown, no lorem/TBD, tone matched, usable length). Score = passed/7 x 100; >=70 PASS.", "checks[7] pass/fail + detail, score, verdict"],
               ["6 BOLT\nExecutor", "Runs ONLY after your approval. Appends score, approval note and a 4-step next-actions checklist to the draft.", "final deliverable text, ready=True"]],
              [28, 84, 78])
    pdf.body("Notice the safety pattern: Scribble (maker) and Shield (checker) are different functions with fresh "
             "eyes on the draft - Shield never sees Scribble's reasoning, only its output and the original goal. "
             "That separation is what catches missing sections, wrong tone or placeholder text.")

    # ---- Part D ----
    pdf.h1("Part D - The tech stack")
    pdf.body("Everything used to build and run this project, where it is used, and why it was chosen. Versions are "
             "what is installed on this machine.")
    pdf.table(["Technology (version)", "Used for", "Why chosen / where it lives"],
              [["Python 3.14.7", "Backend language: all server + agent logic", "Readable, fast to develop, huge ecosystem. core/agents.py, core/workflows.py, app.py"],
               ["Flask 3.1.3", "Web server + REST API routing/JSON", "Micro-framework: tiny, no build step, perfect for a local app. app.py routes"],
               ["SQLite (Python stdlib sqlite3)", "Run persistence: data/runs.db", "Zero-setup database in one file; survives restarts; no server process needed"],
               ["Python threading (stdlib)", "Runs each workflow on a background thread", "Page stays responsive while agents work; no queue infrastructure needed locally"],
               ["HTML5 (Jinja2-powered Flask templates)", "Page structure: templates/index.html", "Single page, semantic + accessible markup; rendered by Flask's Jinja2"],
               ["CSS3 (hand-written, ~13 KB)", "All visual design: glassmorphism, animations, breakpoints 1100/820/560px, reduced-motion", "Full design control, works offline, nothing to install. static/css/style.css"],
               ["Vanilla JavaScript (no framework)", "Live polling (700 ms), tabs, toasts, markdown-lite renderer, canvas chart, score ring", "No React/build toolchain needed for one page; easy to audit. static/js/app.js"],
               ["Canvas API (browser built-in)", "Metrics bar chart: time per agent", "Built into every browser - zero chart-library weight"],
               ["fetch API (browser built-in)", "All browser<->server communication", "Modern native AJAX; no jQuery needed"],
               ["Pillow 13.0.0", "Draws this PDF's architecture/journey/flow diagrams", "Precise programmatic drawing; already installed"],
               ["fpdf2", "Generates both PDF guides (cover, tables, headers/footers, embedded diagrams/screenshots)", "Pure-Python PDF writer; pip-installable. docs/generate_pdf.py + this file"],
               ["Chrome headless", "Screenshot-based verification at 1440px desktop and 500px mobile widths", "Proves responsive rendering in a real browser engine"],
               ["PyMuPDF (fitz)", "Rendering generated PDF pages back to images for visual QA", "Catches table/layout breaks before delivery"],
               ["PowerShell + batch (run.bat)", "Double-click launcher + dev tooling on Windows", "One-click start for non-coders: run.bat -> python app.py"]],
              [38, 56, 96])
    pdf.h2("Deliberately NOT used (and why)")
    pdf.bullets([
        "No LLM API (OpenAI/Claude): would cost money, need keys on disk and internet. The agent contract is identical, so an LLM agent can drop into core/agents.py later without touching anything else.",
        "No React/Vue/Tailwind build step: one page does not justify a toolchain; vanilla HTML/CSS/JS runs offline forever.",
        "No LangGraph/CrewAI/AutoGen: excellent frameworks, but this project demonstrates the same fixed-graph + agentic-steps pattern in transparent plain Python (see Part G). They would replace core/workflows.py if wanted.",
        "No PostgreSQL/Redis/Temporal: a single-user local app with SQLite + threads is simpler and sufficient; they become relevant only for multi-machine production.",
    ])

    # ---- Part E ----
    pdf.h1("Part E - File map: technology in each file")
    pdf.table(["File", "Technologies inside", "Size / role"],
              [["app.py", "Python, Flask, send_file", "~2.6 KB - entry point, 9 routes (UI, API x6, /guide.pdf, /step-by-step.pdf)"],
               ["core/agents.py", "Python (re, time)", "~9.7 KB - the 6 agents + keyword/scoring algorithms"],
               ["core/workflows.py", "Python, threading, sqlite3, uuid", "~7.6 KB - templates, orchestrator, approval gate, persistence"],
               ["templates/index.html", "HTML5, Jinja2", "~7.5 KB - the single page (builder, pipeline, output, history)"],
               ["static/css/style.css", "CSS3", "~14 KB - design system + responsive breakpoints"],
               ["static/js/app.js", "Vanilla JS, fetch, Canvas", "~11.7 KB - polling, rendering, charts, markdown-lite"],
               ["docs/generate_pdf.py", "fpdf2, Pillow", "Generates the main 15-page guide PDF"],
               ["docs/generate_stepbystep_pdf.py", "fpdf2, Pillow", "Generates THIS step-by-step PDF"],
               ["docs/smoke_test.py", "Flask test client (Python)", "Automated end-to-end test: run -> gate -> approve -> download"],
               ["run.bat", "Windows batch", "Double-click launcher"],
               ["requirements.txt", "pip manifest", "Flask + fpdf2"],
               ["README.md", "Markdown", "Quick start + API table"],
               ["data/runs.db", "SQLite database file", "Your run history (created automatically)"],
               ["*.pdf (x2)", "PDF (fpdf2 output)", "Main guide + this step-by-step guide"]],
              [52, 52, 86])

    # ---- Part F ----
    pdf.h1("Part F - API reference (with a real example)")
    pdf.table(["Endpoint", "What it does"],
              [["GET /", "Serves the web page"],
               ["GET /api/meta", "Returns agents + templates (the page builds itself from this)"],
               ["POST /api/run", "Start a workflow. Body: {template, goal, audience, tone, complexity}"],
               ["GET /api/runs/<id>", "Poll one run: statuses, outputs, logs, progress, score, final"],
               ["GET /api/runs", "Run history (newest first) from SQLite"],
               ["POST /api/runs/<id>/approve", "Human gate: unlocks + runs the Executor"],
               ["GET /api/runs/<id>/download", "Final .md file (409 until completed)"],
               ["GET /guide.pdf", "Downloads the main 15-page guide PDF"],
               ["GET /step-by-step.pdf", "Downloads THIS step-by-step PDF"]],
              [52, 138])
    pdf.body("Example request:\n"
             "POST /api/run\n"
             "{\"template\": \"research\", \"goal\": \"Should a fresher learn Python backend or frontend first "
             "to get an internship in 3 months?\", \"audience\": \"Students & freshers\", \"tone\": \"Professional\", "
             "\"complexity\": 3}\n\n"
             "Example response (201): {\"id\": \"80b8d76777\", \"status\": \"running\", \"progress\": 0, "
             "\"agents\": {\"planner\": {\"status\": \"idle\", ...}, ...}, \"logs\": [], ...}\n\n"
             "Lifecycle: running -> awaiting_approval (83%, score present) -> running (Bolt) -> completed (100%). "
             "Errors: vague goal 400, unknown run 404, early download 409, failed step -> status 'failed' + log.")

    # ---- Part G ----
    pdf.h1("Part G - Key concepts in plain words")
    pdf.table(["Concept", "Plain-words meaning", "Where you see it here"],
              [["Deterministic orchestration", "The ORDER of steps is fixed reliable code; only the work inside each step is 'smart'.", "core/workflows.py PIPELINE order; gate cannot be skipped"],
               ["Shared state", "One run record every agent reads/writes - the single source of truth.", "run['data'][agent] outputs; saved to SQLite each step"],
               ["Generator-Verifier pair", "Maker and checker are separate; the checker judges only the output.", "Scribble writes, Shield scores (7 checks)"],
               ["Human-in-the-loop gate", "Pause before finalising so a person stays in control of irreversible steps.", "awaiting_approval at 83%; green Approve button"],
               ["Polling", "Page asks the server 'any update?' every 700 ms instead of the server pushing.", "setInterval in app.js -> GET /api/runs/<id>"],
               ["Typed handoff", "Each agent hands the next a structured dict, not free chat text - mistakes surface immediately.", "planner.keywords -> researcher; analyst.scores -> writer"],
               ["Idempotent persistence", "Saving with INSERT OR REPLACE means re-saves/retries can never duplicate a run.", "SQLite _save() after every step"],
               ["Responsive design", "Layout adapts by screen width via breakpoints, not separate mobile code.", "1100/820/560px CSS breakpoints; off-canvas sidebar"]],
              [38, 74, 78])

    # ---- Part H ----
    pdf.h1("Part H - Run it, demo it, fix it")
    pdf.h2("How to run (step by step)")
    pdf.numbered([
        "Open the folder MultiAgentWorkflowAutomation.",
        "First time only: pip install -r requirements.txt",
        "Start: python app.py  (or double-click run.bat).",
        "Open http://127.0.0.1:5100 (port 5100 avoids clashing with JobPilot on 5000).",
        "Use it: pick template -> write goal -> Run -> read draft -> Approve -> Download.",
        "Stop: Ctrl+C in the terminal window.",
    ])
    pdf.h2("Verified test results")
    pdf.body("Automated smoke test (docs/smoke_test.py) against the real app: GET / 200, GET /api/meta 200, "
             "POST /api/run 201, pipeline reaches awaiting_approval at 83% with score 100/100 and Bolt idle, "
             "POST approve 200, final status completed (2,042-char deliverable), download 200, history persisted, "
             "vague goal correctly 400, unknown run 404. UI additionally screenshot-verified in Chrome at desktop "
             "1440px and mobile 500px (no overflow; textarea fixed inside its card; sidebar PDF link verified).")
    pdf.h2("Demo prompts to copy-paste")
    pdf.bullets([
        "Research Report: 'Should a fresher learn Python backend or frontend first to get an internship in 3 months?' (Audience: Students & freshers, Tone: Professional)",
        "Lead Research & Outreach: 'Find software internships at Delhi NCR startups and draft outreach emails for the best-fit companies' (Audience: Recruiters / Hiring managers)",
        "Content Creation: 'Write a beginner-friendly LinkedIn post about my 30-day Python project challenge' (Audience: Students & freshers, Tone: Friendly)",
        "Business Task: 'Plan the launch of a small online course: modules, risks, promotion and weekly milestones' (Audience: Business executives, Tone: Concise)",
    ])
    pdf.h2("Troubleshooting")
    pdf.table(["Problem", "Fix"],
              [["Page does not open", "Terminal must show Running on http://127.0.0.1:5100; check the URL says 5100, not 5000 (5000 is JobPilot)"],
               ["Old layout/text", "Hard refresh Ctrl+F5 (browser cached old CSS)"],
               ["Red error on Run", "Goal too vague - write a full sentence (12+ characters)"],
               ["Approve button grey", "Wait for Shield: it enables only at awaiting_approval (83%)"],
               ["PDF link fails", "Server must be the updated app.py; GET /guide.pdf and /step-by-step.pdf both serve from the project root"],
               ["Start fresh", "Delete data/runs.db to wipe history; it recreates automatically"]],
              [48, 142])
    pdf.body("End of guide. Project folder: MultiAgentWorkflowAutomation/ | App: http://127.0.0.1:5100 | "
             "PDFs: Multi-Agent_Workflow_Automation_Guide.pdf (concepts/architecture) + this file (step-by-step + tech stack).")

    pdf.output(str(OUT))
    print(f"Wrote {OUT} ({OUT.stat().st_size:,} bytes, {pdf.pages_count} pages)")


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    build()
