import sys, time
sys.path.insert(0, r"C:\Users\MSI INDIA\MultiAgentWorkflowAutomation")
from app import app

c = app.test_client()
print("GET / ->", c.get("/").status_code)
print("GET /api/meta ->", c.get("/api/meta").status_code)
r = c.post("/api/run", json={
    "template": "research",
    "goal": "Should a fresher learn Python backend or frontend first to get an internship in 3 months?",
    "audience": "Students & freshers", "tone": "Professional", "complexity": 3})
print("POST /api/run ->", r.status_code)
run = r.get_json()
print("run id:", run["id"], "status:", run["status"])
for _ in range(40):
    time.sleep(0.5)
    run = c.get(f"/api/runs/{run['id']}").get_json()
    if run["status"] == "awaiting_approval":
        break
print("after pipeline:", run["status"], "progress:", run["progress"], "score:", run["score"])
print("agents:", {k: v["status"] for k, v in run["agents"].items()})
r2 = c.post(f"/api/runs/{run['id']}/approve")
print("approve ->", r2.status_code, r2.get_json()["status"])
for _ in range(30):
    time.sleep(0.5)
    run = c.get(f"/api/runs/{run['id']}").get_json()
    if run["status"] == "completed":
        break
print("final:", run["status"], "final len:", len(run.get("final") or ""))
print("download ->", c.get(f"/api/runs/{run['id']}/download").status_code)
print("history count:", len(c.get("/api/runs").get_json()))
print("bad goal ->", c.post("/api/run", json={"goal": "hi"}).status_code)
print("unknown run ->", c.get("/api/runs/nope1234").status_code)
assert run["status"] == "completed" and run["score"] is not None
print("SMOKE TEST PASSED")
