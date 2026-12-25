"""Multi-Agent Workflow Automation — Flask entry point.

Run:  python app.py   ->  http://127.0.0.1:5100
(port 5100 avoids clashing with JobPilot on 5000)
"""
from pathlib import Path
from flask import Flask, jsonify, render_template, request, Response, send_file

from core.agents import AGENTS
from core.workflows import TEMPLATES, orchestrator, list_runs

ROOT = Path(__file__).resolve().parent
app = Flask(__name__, template_folder=str(ROOT / "templates"),
            static_folder=str(ROOT / "static"))


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/guide.pdf")
def guide():
    """Serve the full explanatory guide as a downloadable PDF."""
    pdf_path = ROOT / "Multi-Agent_Workflow_Automation_Guide.pdf"
    if not pdf_path.exists():
        return jsonify({"error": "guide PDF not found — regenerate with: python docs/generate_pdf.py"}), 404
    return send_file(pdf_path, mimetype="application/pdf", as_attachment=True,
                     download_name="Multi-Agent_Workflow_Automation_Guide.pdf")


@app.get("/step-by-step.pdf")
def step_by_step():
    """Serve the step-by-step working + tech-stack PDF."""
    pdf_path = ROOT / "Step-by-Step_Working_and_Tech-Stack_Guide.pdf"
    if not pdf_path.exists():
        return jsonify({"error": "step-by-step PDF not found — regenerate with: python docs/generate_stepbystep_pdf.py"}), 404
    return send_file(pdf_path, mimetype="application/pdf", as_attachment=True,
                     download_name="Step-by-Step_Working_and_Tech-Stack_Guide.pdf")


@app.get("/api/meta")
def meta():
    return jsonify({"agents": AGENTS, "templates": TEMPLATES})


@app.post("/api/run")
def start_run():
    payload = request.get_json(silent=True) or {}
    try:
        run = orchestrator.start(payload)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify(run), 201


@app.get("/api/runs/<run_id>")
def get_run(run_id):
    run = orchestrator.runs.get(run_id)
    if not run:
        return jsonify({"error": "run not found"}), 404
    return jsonify(run)


@app.get("/api/runs")
def runs():
    return jsonify(list_runs(20))


@app.post("/api/runs/<run_id>/approve")
def approve(run_id):
    run = orchestrator.approve(run_id)
    if not run:
        return jsonify({"error": "run not found"}), 404
    return jsonify(run)


@app.get("/api/runs/<run_id>/download")
def download(run_id):
    run = orchestrator.runs.get(run_id)
    if not run or not run.get("final"):
        return jsonify({"error": "final output not ready yet"}), 409
    return Response(run["final"], mimetype="text/markdown",
                    headers={"Content-Disposition": f'attachment; filename="workflow-{run_id}.md"'})


if __name__ == "__main__":
    print("\n  Multi-Agent Workflow Automation")
    print("  Open http://127.0.0.1:5100 in your browser (Ctrl+C to stop)\n")
    app.run(host="127.0.0.1", port=5100, debug=False)
