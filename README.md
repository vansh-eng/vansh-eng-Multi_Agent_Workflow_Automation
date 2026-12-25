# AgentFlow — Multi-Agent Workflow Automation

Six specialised agents collaborate on your goal through a live, transparent
pipeline — with a human approval gate before anything is finalised.

**Planner (Nova) → Researcher (Scout) → Analyst (Titan) → Writer (Scribble)
→ Verifier (Shield) → YOU approve → Executor (Bolt)**

## Run it

```
pip install -r requirements.txt
python app.py
```
Then open http://127.0.0.1:5100  (or double-click `run.bat`) — port 5100 so it
never clashes with JobPilot on 5000.

## Run it in VS Code (one-click F5)

1. **Open the folder:** in VS Code choose **File → Open Folder…** and select
   `C:\Users\MSI INDIA\MultiAgentWorkflowAutomation` — or simply double-click
   **`MultiAgentWorkflowAutomation.code-workspace`** in this folder.
2. **Install once:** press `Ctrl+Shift+P` → **Tasks: Run Task** →
   *AgentFlow: Install dependencies* (installs Flask + fpdf2).
3. **Launch:** press **F5** (or Run and Debug panel → green ▶
   *AgentFlow: Run App (F5)*). The server starts in VS Code's Debug Console
   with breakpoints enabled — open http://127.0.0.1:5100 in your browser.
4. **Other ready tasks** (`Ctrl+Shift+P` → *Tasks: Run Task*): *Run app*
   (no-debug server), *Smoke test* (end-to-end check), *Regenerate PDFs*.

Launch/task/settings live in `.vscode/` (`launch.json`, `tasks.json`,
`settings.json`), so the project is ready to open and run as-is.

No API key, no internet and no build step are required — the agents run on
deterministic text analysis so the demo is free and reproducible. The full
explanation of everything (architecture, agents, patterns, tech stack, UI,
security, testing) is in **`Multi-Agent_Workflow_Automation_Guide.pdf`** in
this folder.

## Streamlit version (deploy free to Streamlit Cloud)

`streamlit_app.py` is a native Streamlit version reusing the same six agents
from `core/agents.py` (approval gate via `st.session_state`).

**Run locally:**
```
pip install -r requirements.txt
streamlit run streamlit_app.py
```
Open http://localhost:8501  (or in VS Code: *Tasks: Run Task → Streamlit: Run app*)

**Deploy to Streamlit Community Cloud:**
1. Push this folder to a **public** GitHub repository.
2. Go to https://cloud.streamlit.io → sign in with GitHub → **New app**.
3. Select your repo/branch, set main file to **`streamlit_app.py`** → **Deploy**.
4. You get a shareable `*.streamlit.app` URL in ~2 minutes. No secrets/API keys needed.

Note: Streamlit Cloud's filesystem is ephemeral, so run history is kept in
session state only (not the Flask app's SQLite `runs.db`).

## Structure

```
app.py                  Flask entry point + REST API
streamlit_app.py        Streamlit version (Streamlit Cloud-ready)
core/agents.py          The six agents (single-responsibility, typed I/O)
core/workflows.py       Templates + deterministic orchestrator + SQLite store
templates/index.html    Page
static/css/style.css    Modern responsive UI (glass, gradients, animations)
static/js/app.js        Live polling, markdown rendering, canvas chart
docs/generate_pdf.py    Regenerates the PDF guide
.vscode/                VS Code launch (F5), tasks, settings, extensions
*.code-workspace        Double-click to open everything in VS Code
data/runs.db            Run history (created automatically)
```

## API

| Endpoint | Description |
|---|---|
| `GET /api/meta` | Agents + workflow templates |
| `POST /api/run` | Start a workflow `{template, goal, audience, tone, complexity}` |
| `GET /api/runs/<id>` | Poll live status/logs/outputs |
| `GET /api/runs` | Run history |
| `POST /api/runs/<id>/approve` | Human approval gate → Executor |
| `GET /api/runs/<id>/download` | Final deliverable as `.md` |
