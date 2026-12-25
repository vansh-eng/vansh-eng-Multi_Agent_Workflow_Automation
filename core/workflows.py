"""Workflow templates + the orchestrator.

Orchestration pattern used here (explained in full in the PDF):
  Router (Planner) -> parallelisable Research -> Analyst -> Writer
  -> Verifier (generator-verifier pair) -> HUMAN APPROVAL GATE -> Executor.

The orchestrator is *deterministic code*: it decides who runs next, enforces
the approval gate, records timing/logs and persists state. The agents only
do the smart work inside their own step. That combination — a fixed graph
with agentic nodes — is the production-sane pattern.
"""
from __future__ import annotations

import sqlite3
import threading
import time
import uuid
from pathlib import Path

from .agents import AGENTS, AGENT_IDS, RUNNERS

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "runs.db"

TEMPLATES = [
    {"id": "outreach", "label": "Lead Research & Outreach", "icon": "🎯",
     "desc": "Research a company/topic, score the fit, draft a personalised outreach message.",
     "example": "Find software internships at Delhi NCR startups and draft outreach emails for the best-fit companies"},
    {"id": "research", "label": "Research Report", "icon": "📚",
     "desc": "Turn a question into a structured, evidence-led report with risks and priorities.",
     "example": "Should a fresher learn Python backend or frontend first to get an internship in 3 months?"},
    {"id": "content", "label": "Content Creation", "icon": "✍️",
     "desc": "Plan, draft and verify a blog post, LinkedIn post or campaign content.",
     "example": "Write a beginner-friendly LinkedIn post about my 30-day Python project challenge"},
    {"id": "business", "label": "Business Task Automation", "icon": "💼",
     "desc": "Summarise a task or meeting, extract decisions, risks and an action checklist.",
     "example": "Plan the launch of a small online course: modules, risks, promotion and weekly milestones"},
]
TEMPLATE_MAP = {t["id"]: t for t in TEMPLATES}
PIPELINE = AGENT_IDS  # planner -> researcher -> analyst -> writer -> verifier -> executor


def init_db():
    DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB) as c:
        c.execute("""CREATE TABLE IF NOT EXISTS runs(
            id TEXT PRIMARY KEY, template TEXT, goal TEXT, audience TEXT, tone TEXT,
            complexity INT, status TEXT, progress INT, created TEXT,
            payload TEXT)""")
    return DB


def _save(run):
    import json
    with sqlite3.connect(DB) as c:
        c.execute("INSERT OR REPLACE INTO runs VALUES (?,?,?,?,?,?,?,?,?,?)",
                  (run["id"], run["template"], run["goal"], run["audience"], run["tone"],
                   run["complexity"], run["status"], run["progress"], run["created"],
                   json.dumps(run, default=str)))


def list_runs(limit=20):
    import json
    init_db()
    with sqlite3.connect(DB) as c:
        rows = c.execute("SELECT payload FROM runs ORDER BY created DESC LIMIT ?", (limit,)).fetchall()
    return [json.loads(r[0]) for r in rows]


def get_run(run_id):
    import json
    init_db()
    with sqlite3.connect(DB) as c:
        r = c.execute("SELECT payload FROM runs WHERE id=?", (run_id,)).fetchone()
    return json.loads(r[0]) if r else None


class Orchestrator:
    """Runs one workflow end-to-end (approval gate pauses before Executor)."""

    def __init__(self):
        self.runs: dict[str, dict] = {}
        # reload history so runs survive a restart
        try:
            for r in list_runs(50):
                self.runs[r["id"]] = r
        except Exception:
            pass

    # -- public ---------------------------------------------------------
    def start(self, payload: dict) -> dict:
        tpl_id = payload.get("template", "research")
        tpl = TEMPLATE_MAP.get(tpl_id, TEMPLATES[1])
        goal = (payload.get("goal") or "").strip()
        if len(goal) < 12:
            raise ValueError("Please describe your goal in a little more detail (at least ~12 characters).")
        run = {
            "id": uuid.uuid4().hex[:10],
            "template": tpl_id, "template_label": tpl["label"],
            "goal": goal,
            "audience": payload.get("audience") or "General",
            "tone": payload.get("tone") or "Professional",
            "complexity": int(payload.get("complexity") or 3),
            "status": "running", "progress": 0,
            "created": time.strftime("%Y-%m-%d %H:%M:%S"),
            "agents": {a["id"]: {"name": a["name"], "role": a["role"], "icon": a["icon"],
                                 "color": a["color"], "status": "idle", "ms": 0,
                                 "output": None, "logs": []} for a in AGENTS},
            "logs": [], "data": {}, "final": None, "score": None,
        }
        self.runs[run["id"]] = run
        _save(run)
        threading.Thread(target=self._run_pipeline, args=(run,), daemon=True).start()
        return run

    def approve(self, run_id: str) -> dict | None:
        run = self.runs.get(run_id) or get_run(run_id)
        if not run or run["status"] != "awaiting_approval":
            return run
        run["status"] = "running"
        self._log(run, "✅ Human approval received — Executor unlocked.")
        _save(run)
        threading.Thread(target=self._execute_step, args=(run,), daemon=True).start()
        return run

    # -- internals --------------------------------------------------------
    def _log(self, run, msg):
        line = f"[{time.strftime('%H:%M:%S')}] {msg}"
        run["logs"].append(line)
        run["logs"] = run["logs"][-300:]

    def _step(self, run, agent_id):
        card = run["agents"][agent_id]
        card["status"] = "running"
        self._log(run, f"▶ {card['icon']} {card['name']} ({card['role']}) started…")
        _save(run)
        time.sleep(0.55)  # visible pacing so the UI animation is readable
        state = {"goal": run["goal"], "audience": run["audience"], "tone": run["tone"],
                 "complexity": run["complexity"], "template": TEMPLATE_MAP[run["template"]],
                 "data": run["data"]}
        output, logs, ms = RUNNERS[agent_id](state)
        run["data"][agent_id] = output
        card["output"], card["logs"], card["ms"], card["status"] = output, logs, ms, "done"
        for lg in logs:
            self._log(run, f"   {lg}")
        _save(run)
        return output

    def _run_pipeline(self, run):
        try:
            n = 5  # steps before the gate (executor is step 6, after approval)
            for i, aid in enumerate(PIPELINE[:5]):
                self._step(run, aid)
                run["progress"] = round(100 * (i + 1) / 6)
                _save(run)
            run["score"] = run["data"].get("verifier", {}).get("score")
            run["status"] = "awaiting_approval"
            run["progress"] = 83
            self._log(run, "⏸️ Approval gate: review the draft, then click “Approve & Execute”.")
            _save(run)
        except Exception as e:  # never leave the UI hanging
            run["status"] = "failed"
            self._log(run, f"❌ Workflow failed: {e}")
            _save(run)

    def _execute_step(self, run):
        try:
            self._step(run, "executor")
            run["final"] = run["data"]["executor"]["final"]
            run["status"] = "completed"
            run["progress"] = 100
            _save(run)
        except Exception as e:
            run["status"] = "failed"
            self._log(run, f"❌ Executor failed: {e}")
            _save(run)


orchestrator = Orchestrator()
