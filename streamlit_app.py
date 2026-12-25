"""AgentFlow on Streamlit — ready to deploy to Streamlit Community Cloud.

Run locally:   streamlit run streamlit_app.py   ->  http://localhost:8501
Deploy:        push this folder to a public GitHub repo, then on
               cloud.streamlit.io choose this file as the main file.

How it maps to the Flask version:
  - Same 6 agents from core/agents.py (pure Python, reused unchanged).
  - No background threads / polling: Streamlit re-runs top-to-bottom on
    each interaction, so agents run sequentially with st.status spinner.
  - Approval gate = st.session_state["stage"] == "awaiting" pause, then
    your Approve click runs the Executor.
  - History is kept in session_state only (Streamlit Cloud filesystem is
    ephemeral, so runs.db is intentionally not used here).
"""
import os
import sys
from pathlib import Path

import streamlit as st

# Streamlit Cloud does not always put the app folder on sys.path, which
# breaks "from core.agents import ..." there (it works locally from the
# project folder). Anchor imports to this file's own directory.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.agents import AGENTS, AGENT_IDS, RUNNERS
from core.workflows import TEMPLATES, TEMPLATE_MAP

ROOT = Path(__file__).resolve().parent

st.set_page_config(page_title="AgentFlow — Multi-Agent Workflow Automation",
                   page_icon="🤖", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
  .stApp { background: linear-gradient(160deg, #070b16 0%, #0d1526 55%, #070b16 100%); }
  h1.title { background: linear-gradient(90deg,#8b5cf6,#06b6d4,#ec4899);
             -webkit-background-clip:text; background-clip:text; color:transparent; }
  div.stButton > button { border-radius: 12px; font-weight: 700; }
  div[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 16px; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- session
ss = st.session_state
ss.setdefault("stage", "idle")            # idle | awaiting | completed
ss.setdefault("wf_state", None)           # shared agent state dict
ss.setdefault("agent_status", {})         # id -> idle/running/done
ss.setdefault("timings", {})              # id -> ms
ss.setdefault("logs", [])
ss.setdefault("history", [])


def log(msg):
    ss.logs.append(msg)


def run_agent(agent_id):
    """Run one agent against the shared state (same contract as Flask)."""
    ss.agent_status[agent_id] = "running"
    state = ss.wf_state
    output, lines, ms = RUNNERS[agent_id](state)
    state["data"][agent_id] = output
    ss.timings[agent_id] = ms
    ss.agent_status[agent_id] = "done"
    for ln in lines:
        log(f"{AGENT_IDS.index(agent_id)+1}. {agent_id}: {ln}")
    return output


def reset_run(template_id, goal, audience, tone, complexity):
    ss.wf_state = {
        "goal": goal, "audience": audience, "tone": tone,
        "complexity": complexity, "template": TEMPLATE_MAP[template_id],
        "data": {},
    }
    ss.agent_status = {a["id"]: "idle" for a in AGENTS}
    ss.timings, ss.logs = {}, []
    ss.stage = "running"


# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.header("🤖 AgentFlow Team")
    for a in AGENTS:
        st.markdown(f"<span style='color:{a['color']}'>●</span> **{a['icon']} {a['name']}** · {a['role']}",
                    unsafe_allow_html=True)
    st.divider()
    st.markdown("**How it works**\n\nPlanner → Researcher → Analyst → Writer → "
                "Verifier → *you approve* → Executor.")
    for name in ("Multi-Agent_Workflow_Automation_Guide.pdf",
                 "Step-by-Step_Working_and_Tech-Stack_Guide.pdf"):
        p = ROOT / name
        if p.exists():
            st.download_button(f"📘 {name.replace('_', ' ').replace('.pdf', '')}",
                               data=p.read_bytes(), file_name=name,
                               mime="application/pdf", key=name)
    if ss.history:
        st.divider()
        st.subheader("🕘 This session's runs")
        for h in reversed(ss.history):
            st.caption(f"{h['template']} · score {h['score']} · {h['goal'][:70]}…")

# ------------------------------------------------------------------- main
st.markdown('<h1 class="title">One goal in. A finished deliverable out.</h1>',
            unsafe_allow_html=True)
st.write("Six specialised agents collaborate on your goal — researching, analysing, "
         "writing and independently verifying — with a human approval gate before "
         "anything is finalised.")

tpl_labels = [f"{t['icon']} {t['label']}" for t in TEMPLATES]
chosen = st.radio("Workflow template", tpl_labels, horizontal=True)
tpl = TEMPLATES[tpl_labels.index(chosen)]
st.caption(tpl["desc"])

example_key = "goal_input"
if st.button("✨ Try an example"):
    ss[example_key] = tpl["example"]

goal = st.text_area("Your goal", key=example_key,
                    placeholder="e.g. Find software internships at Delhi NCR startups and draft outreach emails…")
c1, c2, c3 = st.columns(3)
audience = c1.selectbox("Audience", ["Recruiters / Hiring managers", "General readers",
                                     "Students & freshers", "Business executives", "Customers"])
tone = c2.selectbox("Tone", ["Professional", "Friendly", "Concise", "Persuasive", "Technical"])
complexity = c3.slider("Complexity", 1, 5, 3)

if st.button("🚀 Run workflow", type="primary", disabled=ss.stage == "running"):
    if len(goal.strip()) < 12:
        st.error("Please describe your goal in a little more detail (at least ~12 characters).")
    else:
        reset_run(tpl["id"], goal.strip(), audience, tone, complexity)
        progress = st.progress(0, text="Agents working…")
        with st.status("🕸️ Live pipeline running…", expanded=True) as status:
            for i, aid in enumerate(AGENT_IDS[:5]):   # executor waits for approval
                agent = next(a for a in AGENTS if a["id"] == aid)
                st.write(f"{agent['icon']} **{agent['name']}** ({agent['role']}) — working…")
                run_agent(aid)
                progress.progress(round((i + 1) / 6 * 100), text=f"{agent['name']} done…")
            status.update(label="⏸️ Draft ready — awaiting your approval", state="complete")
            progress.progress(83, text="Awaiting your approval…")
        ss.stage = "awaiting"
        st.rerun()

# ------------------------------------------------------------ pipeline view
st.subheader("🕸️ Live Pipeline")
cols = st.columns(len(AGENTS))
for col, agent in zip(cols, AGENTS):
    status = ss.agent_status.get(agent["id"], "idle")
    if status == "done":
        label = "✅ Done"
    elif status == "running":
        label = "● Working…"
    elif agent["id"] == "executor" and ss.stage == "awaiting":
        label = "⏸️ You approve"
    else:
        label = "Idle"
    ms = ss.timings.get(agent["id"])
    with col.container(border=True):
        st.markdown(f"### {agent['icon']} {agent['name']}")
        st.caption(agent["role"])
        st.write(f"**{label}**" + (f" · {ms} ms" if ms else ""))

# ------------------------------------------------------------------- output
tab_result, tab_agents, tab_verify, tab_metrics = st.tabs(
    ["📄 Result", "🧾 Agent outputs", "🛡️ Verifier", "📊 Metrics"])

with tab_result:
    if ss.stage == "awaiting":
        st.info("Draft verified — review it, then Approve & Execute below.")
        st.markdown(ss.wf_state["data"]["writer"]["draft"])
    elif ss.stage == "completed":
        st.success("✅ Final deliverable ready")
        st.markdown(ss.wf_state["data"]["executor"]["final"])
    else:
        st.write("Run a workflow and approve it — the final deliverable will appear here.")

with tab_agents:
    if ss.wf_state and ss.wf_state.get("data"):
        for aid, out in ss.wf_state["data"].items():
            agent = next(a for a in AGENTS if a["id"] == aid)
            with st.expander(f"{agent['icon']} {agent['name']} — {agent['role']} ({ss.timings.get(aid, 0)} ms)"):
                st.json(out)
    else:
        st.write("Per-agent structured outputs will appear here.")

with tab_verify:
    v = (ss.wf_state or {}).get("data", {}).get("verifier")
    if v:
        st.write(f"**Score: {v['score']}/100 · Verdict: {v['verdict']}**")
        for chk in v["checks"]:
            (st.success if chk["passed"] else st.error)(
                f"{'✅' if chk['passed'] else '❌'} **{chk['check']}** — {chk['detail']}")
    else:
        st.write("Shield's quality checks will appear here.")

with tab_metrics:
    if ss.timings:
        st.bar_chart({f"{a['name']} ({a['id']})": ss.timings.get(a["id"], 0) for a in AGENTS})
        score = (ss.wf_state or {}).get("data", {}).get("verifier", {}).get("score")
        st.metric("Quality score", f"{score}/100" if score is not None else "—")
    else:
        st.write("Run a workflow to see per-agent timing.")
    if ss.logs:
        st.subheader("Live log")
        st.code("\n".join(ss.logs), language=None)

# ------------------------------------------------------------- approval gate
if ss.stage == "awaiting":
    if st.button("✅ Approve & Execute", type="primary"):
        with st.spinner("⚡ Bolt is packaging your deliverable…"):
            run_agent("executor")
        ss.stage = "completed"
        final = ss.wf_state["data"]["executor"]["final"]
        ss.history.append({
            "template": ss.wf_state["template"]["label"],
            "goal": ss.wf_state["goal"],
            "score": ss.wf_state["data"]["verifier"]["score"],
        })
        st.session_state["final_text"] = final
        st.rerun()
elif ss.stage == "completed":
    st.download_button("⬇ Download final deliverable (.md)",
                       data=ss.wf_state["data"]["executor"]["final"],
                       file_name="agentflow-result.md", mime="text/markdown")
