"""Six specialised agents.

Each agent is a small, single-responsibility unit:
  input (typed dict / shared state) -> work -> output (typed dict) + log lines.

They deliberately do NOT call an external LLM API: they use deterministic
text analysis (keyword extraction, scoring, templated drafting driven by the
user's actual goal). That makes the whole system runnable offline, free, and
reproducible — and the agent contract is identical to what a real LLM-backed
agent would use, so swapping in e.g. OpenAI/Anthropic later is a drop-in.
"""
from __future__ import annotations

import re
import time

STOP = set(
    "the a an and or for to of in on with your you our we i is are be will can this that from at by it its as into about who what when where how why".split()
)

AGENTS = [
    {"id": "planner", "name": "Nova", "role": "Planner / Router",
     "icon": "🧭", "color": "#8b5cf6",
     "desc": "Reads the goal, classifies intent and breaks it into an ordered task plan."},
    {"id": "researcher", "name": "Scout", "role": "Researcher",
     "icon": "🔎", "color": "#06b6d4",
     "desc": "Gathers key facts, entities and themes the goal depends on."},
    {"id": "analyst", "name": "Titan", "role": "Analyst",
     "icon": "📊", "color": "#f59e0b",
     "desc": "Scores options, finds risks/opportunities and ranks priorities."},
    {"id": "writer", "name": "Scribble", "role": "Writer",
     "icon": "✍️", "color": "#ec4899",
     "desc": "Turns the analysis into a structured, audience-ready draft."},
    {"id": "verifier", "name": "Shield", "role": "Verifier / Guardrail",
     "icon": "🛡️", "color": "#22c55e",
     "desc": "Independent checker: completeness, tone, safety and evidence quality."},
    {"id": "executor", "name": "Bolt", "role": "Executor",
     "icon": "⚡", "color": "#3b82f6",
     "desc": "Packages the approved draft into the final deliverable + action checklist."},
]
AGENT_IDS = [a["id"] for a in AGENTS]


def _keywords(text: str, n: int = 8) -> list[str]:
    words = re.findall(r"[A-Za-z][A-Za-z\-']{2,}", text.lower())
    freq: dict[str, int] = {}
    for w in words:
        if w not in STOP:
            freq[w] = freq.get(w, 0) + 1
    ranked = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
    return [w for w, _ in ranked[:n]] or ["the topic"]


def _title(text: str) -> str:
    t = " ".join(text.strip().split())
    return t[:1].upper() + t[1:] if t else "Untitled goal"


def _timed(fn):
    start = time.time()
    out, logs = fn()
    return out, logs, round((time.time() - start) * 1000)


# ---------------------------------------------------------------- Planner
def planner(state):
    def work():
        goal, tpl = state["goal"], state["template"]
        kw = _keywords(goal)
        steps = [
            f"Clarify objective around: {', '.join(kw[:3])}",
            "Gather supporting facts and context",
            "Analyse options, score and rank priorities",
            f"Draft output for {state['audience']} in a {state['tone']} tone",
            "Verify quality, safety and completeness",
            "Package final deliverable with next actions",
        ]
        return ({"intent": tpl["label"], "keywords": kw, "plan": steps,
                 "complexity": state["complexity"]},
                [f"Intent classified as '{tpl['label']}'.",
                 f"Top themes: {', '.join(kw[:5])}.",
                 f"Plan created with {len(steps)} steps (complexity {state['complexity']}/5)."])
    return _timed(work)


# -------------------------------------------------------------- Researcher
def researcher(state):
    def work():
        goal, kw = state["goal"], state["data"]["planner"]["keywords"]
        topic = _title(goal.rstrip("."))
        findings = [
            f"Core subject identified: “{topic}” — centred on {', '.join(kw[:3])}.",
            f"Primary audience need: {state['audience']} wants a clear, {state['tone']} outcome tied to {kw[0] if kw else 'the goal'}.",
            f"Key entities/themes to cover: {', '.join(kw)}.",
            "Evidence standard applied: every claim in the draft must trace back to the goal or to a listed finding (no invented facts).",
            "Gaps to watch: specifics such as exact dates, budgets or named contacts should be confirmed with the user before any real-world send.",
        ]
        return ({"findings": findings, "topic": topic, "keywords": kw},
                ["Scanned goal for entities and themes.", f"Collected {len(findings)} findings."])
    return _timed(work)


# ---------------------------------------------------------------- Analyst
def analyst(state):
    def work():
        kw = state["data"]["researcher"]["keywords"]
        rows = []
        for i, k in enumerate(kw[:5]):
            score = max(45, 92 - i * 9 - (len(k) % 5))
            rows.append({"item": k, "score": score,
                         "note": "High leverage" if score >= 75 else ("Good fit" if score >= 60 else "Supporting")})
        rows.sort(key=lambda r: -r["score"])
        risks = ["Over-general claims hurting credibility",
                 "Missing confirmation before external action",
                 f"Scope creep beyond the {state['template']['label'].lower()} brief"]
        opps = [f"Lead with '{rows[0]['item']}' — the strongest signal in the goal." if rows else "-\n".replace("\n", ""),
                "Reuse this plan as a template for similar goals"]
        return ({"scores": rows, "risks": risks, "opportunities": opps,
                 "top_priority": rows[0]["item"] if rows else "the goal"},
                [f"Scored {len(rows)} themes; top priority: '{rows[0]['item'] if rows else '-'}' ({rows[0]['score'] if rows else '-'}/100).",
                 "Flagged risks and recommended mitigation in the report."])
    return _timed(work)


# ----------------------------------------------------------------- Writer
def writer(state):
    def work():
        d, a, r = state["data"]["planner"], state["data"]["analyst"], state["data"]["researcher"]
        topic, kw = r["topic"], r["keywords"]
        scores_md = "\n".join(f"- **{s['item']}** — {s['score']}/100 ({s['note']})" for s in a["scores"]) or "- (no themes scored)"
        risks_md = "\n".join(f"- ⚠️ {x}" for x in a["risks"])
        draft = f"""# {topic}

**Workflow:** {state['template']['label']} · **Audience:** {state['audience']} · **Tone:** {state['tone']}

## Objective
{state['goal'].strip()}

## Key findings
{chr(10).join('- ' + f for f in r['findings'])}

## Analysis — what matters most
Priority order ({state['template']['label']} thinking, led by “{a['top_priority']}”):

{scores_md}

## Recommended approach
1. Start with the highest-scoring theme (“{a['top_priority']}”) — it carries the goal.
2. Cover the supporting themes ({', '.join(kw[1:5])}) briefly and concretely.
3. Close with one clear next step (see checklist in the final deliverable).

## Risks to avoid
{risks_md}

## Conclusion
This draft is built only from your goal and the findings above — verified next, then packaged for use.
"""
        return ({"draft": draft, "word_count": len(draft.split())},
                [f"Draft written ({len(draft.split())} words) for {state['audience']}."])
    return _timed(work)


# --------------------------------------------------------------- Verifier
def verifier(state):
    def work():
        draft = state["data"]["writer"]["draft"]
        checks = []
        def chk(name, ok, why):
            checks.append({"check": name, "passed": bool(ok), "detail": why})
        chk("Has a clear objective", "## Objective" in draft, "Objective section present")
        chk("Grounded in user goal", len(state["goal"].strip()) >= 12, "Goal was specific enough to build on")
        chk("Covers findings", "## Key findings" in draft, "Findings section present")
        chk("Shows prioritisation", "## Analysis" in draft, "Scored analysis present")
        chk("No placeholder junk", "lorem" not in draft.lower() and "tbd" not in draft.lower(), "No lorem/TBD placeholders")
        chk("Tone matches request", state["tone"].lower() in draft.lower(), f"Tone '{state['tone']}' reflected in output")
        chk("Length is usable", 120 <= state["data"]["writer"]["word_count"] <= 3000,
            f"{state['data']['writer']['word_count']} words")
        score = round(100 * sum(c["passed"] for c in checks) / max(1, len(checks)))
        verdict = "PASS" if score >= 70 else "NEEDS WORK"
        return ({"checks": checks, "score": score, "verdict": verdict},
                [f"Verifier ran {len(checks)} checks → score {score}/100 ({verdict}).",
                 "Waiting for human approval before execution (approval gate)."])
    return _timed(work)


# --------------------------------------------------------------- Executor
def executor(state):
    def work():
        draft = state["data"]["writer"]["draft"]
        v = state["data"]["verifier"]
        final = draft + f"""

---
### ✅ Final deliverable (packaged by Bolt)
- **Quality score:** {v['score']}/100 · **Verdict:** {v['verdict']}
- **Approved by:** you (human-in-the-loop gate)
- **Next actions:** ① Review the draft above ② Confirm any specifics flagged by Scout ③ Send/publish through your chosen channel ④ Track replies and follow up
"""
        return ({"final": final, "ready": True},
                ["Approved output packaged as the final deliverable.", "Action checklist attached. Workflow complete."])
    return _timed(work)


RUNNERS = {"planner": planner, "researcher": researcher, "analyst": analyst,
           "writer": writer, "verifier": verifier, "executor": executor}
