"""
================================================================================
AUREXIS — Hugging Face "Gradio" Space entry point
================================================================================
Hugging Face's *Docker* SDK is now paid, but the *Gradio* SDK is free. Gradio is
built on FastAPI, so we mount a tiny Gradio page and then serve our real AUREXIS
FastAPI app (HUD + REST + WebSocket) as the primary application on the same port.

HF runs `python app.py`; we bind uvicorn to $PORT (7860 on HF). Everything —
the console at `/`, the API at `/api/*`, and the live feed at `/ws` — is served
by our own app; Gradio just lives at `/gradio` so the free Gradio SDK is satisfied.

Local test:  python code/app.py   → http://localhost:7860
================================================================================
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import uvicorn
from server import app  # the real AUREXIS FastAPI app (routes + static + /ws)

try:
    import gradio as gr

    with gr.Blocks(title="AUREXIS") as demo:
        gr.Markdown(
            "## ◈ AUREXIS — Autonomous Survival Console\n"
            "The live console is served at the site **root** — "
            "open **[/](/)** if you are not redirected."
        )
    # mount Gradio at /gradio; our FastAPI app keeps serving everything at root
    app = gr.mount_gradio_app(app, demo, path="/gradio")
except Exception as e:  # gradio missing locally is fine — the FastAPI app still runs
    print(f"[app] Gradio not mounted ({e}); serving FastAPI only.")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "7860"))
    print(f"\n  AUREXIS (HF entry) → http://0.0.0.0:{port}\n")
    uvicorn.run(app, host="0.0.0.0", port=port)
