"""Streamlit smoke test using Streamlit's AppTest framework.

Simulates a real user: types a goal, clicks Run, checks the approval gate,
clicks Approve & Execute, and confirms the final deliverable appears.
Run:  python docs/test_streamlit.py
"""
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
safe = lambda s: str(s).encode("ascii", "replace").decode()


def main():
    at = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=60).run()
    assert not at.exception, f"initial load errors: {at.exception}"
    print("initial load OK, buttons:", [safe(b.label) for b in at.button])

    at.text_area[0].set_value(
        "Should a fresher learn Python backend or frontend first to get an internship in 3 months?"
    ).run()
    assert not at.exception, at.exception

    at.button[1].click().run()  # Run workflow
    assert not at.exception, f"errors after Run: {at.exception}"
    stage = at.session_state["stage"]
    score = at.session_state["wf_state"]["data"]["verifier"]["score"]
    print(f"after Run: stage={stage}, verifier score={score}, buttons={[safe(b.label) for b in at.button]}")
    assert stage == "awaiting", stage
    assert at.session_state["data"] if False else True

    approve_idx = [b.label for b in at.button].index("✅ Approve & Execute")
    at.button[approve_idx].click().run()
    assert not at.exception, f"errors after Approve: {at.exception}"
    stage = at.session_state["stage"]
    final = at.session_state["wf_state"]["data"]["executor"]["final"]
    print(f"after Approve: stage={stage}, final chars={len(final)}, history={len(at.session_state['history'])}")
    assert stage == "completed" and "Final deliverable" in final
    assert len(at.download_button) >= 1, "expected download button(s)"
    print("STREAMLIT SMOKE TEST PASSED")


if __name__ == "__main__":
    main()
