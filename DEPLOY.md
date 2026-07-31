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

**1. Create the Space** (30 seconds)
- Go to <https://huggingface.co/new-space>
- Owner: you · Space name: `aurexis` · License: MIT
- **SDK: Docker** → **Blank** template
- Visibility: **Public** · Create Space

**2. Push this repo to it** (from `aurexis-core/`)
```bash
git remote add space https://huggingface.co/spaces/<your-hf-username>/aurexis
git push space main
```
When prompted:
- Username = your HF username
- Password = a **HF access token** with *write* scope
  (create at <https://huggingface.co/settings/tokens>)

> Token tip: don't paste the token anywhere public. If you prefer not to be
> prompted, use `git push https://<user>:<token>@huggingface.co/spaces/<user>/aurexis main`
> once, then remove it from your shell history.

**3. Watch it build**
- The Space page shows a build log. When it finishes (~2–4 min), the HUD is live
  at `https://huggingface.co/spaces/<your-hf-username>/aurexis`.
- The `README.md` frontmatter (`sdk: docker`, `app_port: 8000`) tells HF how to run it.

**Notes**
- Free Spaces sleep after inactivity and wake on the next visit (~20 s cold start).
- Voice input needs Chrome/Edge (Web Speech API) — works fine over the HF https URL.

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

## After deploying

Share the URL. The 30-second demo:
1. 🎤 say *"I can't breathe"* → intent-classified emergency + spoken reply
2. bottom bar → 🔥 **Fire** → watch MODE flip to AUTONOMOUS live
3. **"Simulate occupant unresponsive"** → do nothing → autonomous MAYDAY
4. **"Reset all"**
