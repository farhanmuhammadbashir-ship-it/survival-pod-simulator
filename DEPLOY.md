# Deploying AUREXIS

The app is a persistent FastAPI server with a **WebSocket** live feed and a
**background autonomy loop**. That rules out serverless hosts. Use a platform
that runs a long-lived container or Python process.

| Platform | Works? | Why |
|----------|--------|-----|
| **Hugging Face Spaces (Docker)** | ✅ Best | Free, persistent container, WebSockets, builds your Dockerfile server-side |
| **Render (Docker web service)** | ✅ | Free tier, `render.yaml` included |
| **Railway / Fly.io / Google Cloud Run** | ✅ | Any host that runs the Dockerfile and injects `$PORT` |
| **Vercel / Netlify** | ❌ | Serverless only — no persistent WebSocket, no background loop, no in-memory state. Would break the live telemetry and Zero-Interaction features. |

You do **not** need a working local Docker — HF and Render build the image for you.

---

## Option A — Hugging Face Space (recommended)

> Hugging Face's **Docker** SDK is now **Paid**. But the **Gradio** SDK is free, and
> Gradio is built on FastAPI — so `code/app.py` mounts a tiny Gradio page and serves the
> real AUREXIS FastAPI app (HUD + REST + WebSocket) at the site root. No card needed.

**1. Create the Space** (30 seconds)
- Go to <https://huggingface.co/new-space>
- Owner: you · Space name: `aurexis` · License: MIT
- **SDK: Gradio** → **Blank** template  ← the free one (NOT Docker)
- Hardware: leave on **CPU basic · FREE**
- Visibility: **Public** · Create Space

**2. Push this repo to it** (from `aurexis-core/`)
```bash
git remote add space https://huggingface.co/spaces/<your-hf-username>/aurexis
git push space main
```
When prompted:
- Username = your HF username
- Password = a **HF access token** with *write* scope (<https://huggingface.co/settings/tokens>)

> Token tip: never paste the token in public. To avoid the prompt:
> `git push https://<user>:<token>@huggingface.co/spaces/<user>/aurexis main`
> then clear it from your shell history.

**3. Watch it build**
- The Space shows a build log; when it finishes (~2–4 min) the HUD is live at
  `https://huggingface.co/spaces/<your-hf-username>/aurexis`.
- The `README.md` frontmatter (`sdk: gradio`, `app_file: code/app.py`) + root
  `requirements.txt` tell HF how to run it. The live feed uses a polling fallback,
  so telemetry works even if a host proxies WebSockets.

**Optional — real AI answers (free, no card):** get a Gemini key at
<https://aistudio.google.com/apikey>, then in the Space **Settings → Variables and
secrets** add secret `GEMINI_API_KEY`. General questions ("tell me a joke",
"explain radiation") then get real answers; without it they get an honest "I don't
know that" reply. Weather always works (live, no key).

**Notes**
- Free Spaces sleep after inactivity and wake on the next visit (~20 s cold start).
- Voice input needs Chrome/Edge (Web Speech API) — works over the HF https URL.
- If the build errors on the Gradio SDK, tell me the log line — this wrapper pattern
  sometimes needs a one-line tweak per HF version.

---

## Option B — Render

1. Push this repo to **GitHub**.
2. <https://dashboard.render.com> → **New +** → **Blueprint** → pick the repo.
3. Render reads `render.yaml`, builds the Dockerfile, and gives you a public URL.
4. Health check `/api/health` is already configured.

---

## Option C — any Docker host (once your local Docker works, or on a VM)

```bash
docker build -t aurexis .
docker run -p 8000:8000 aurexis      # → http://localhost:8000
```

---

## Real phone alerts (ntfy.sh) — free, no account

The rescue panel sends a **real push notification** to your phone when a MAYDAY
fires (manual or autonomous). It uses the free [ntfy.sh](https://ntfy.sh) relay.

**To receive alerts on your phone:**
1. Install the **ntfy** app (Android / iOS) or open <https://ntfy.sh> in a browser.
2. **Subscribe** to a topic name of your choice, e.g. `my-aurexis-pod-7431`
   (pick something unique — topics are public to anyone who knows the name).
3. Set that same name as the `NTFY_TOPIC` environment variable on your host
   (already wired in `render.yaml`; for local runs: `NTFY_TOPIC=my-aurexis-pod-7431 python server.py`).
4. In the HUD, click **📲 Test phone alert** — it should buzz your phone.

Environment variables:
| Var | Default | Meaning |
|-----|---------|---------|
| `NTFY_TOPIC` | `aurexis-sahara-01` | topic to publish alerts to (set your own) |
| `NTFY_SERVER` | `https://ntfy.sh` | self-host ntfy and point here for privacy |
| `NTFY_ENABLED` | `1` | set `0` to disable push entirely |

> Honest scope: this is an **internet push**, not satellite RF. It reaches a phone
> with connectivity. Real off-grid 406 MHz distress needs certified hardware.

---

## After deploying

Share the URL. The 30-second demo:
1. 🎤 say *"I can't breathe"* → intent-classified emergency + spoken reply
2. bottom bar → 🔥 **Fire** → watch MODE flip to AUTONOMOUS live
3. **"Simulate occupant unresponsive"** → do nothing → autonomous MAYDAY (buzzes your phone)
4. **"Reset all"**
