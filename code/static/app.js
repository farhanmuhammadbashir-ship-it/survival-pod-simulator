/* ============================================================================
   AUREXIS HUD — front-end controller
   Talks to the FastAPI backend (server.py). Live state via WebSocket /ws,
   actions via REST /api/*. Voice in/out uses the browser Web Speech API.
   ========================================================================== */

const $ = (id) => document.getElementById(id);
const api = (path, body) =>
  fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body || {}),
  }).then((r) => r.json());

let ttsOn = true;
let lastMode = "NORMAL";

/* ─────────────────────────── WebSocket live feed ─────────────────────────── */
let wsLive = false;
function connectWS() {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  const ws = new WebSocket(`${proto}://${location.host}/ws`);

  ws.onopen = () => { wsLive = true; setConn(true); };
  ws.onclose = () => { wsLive = false; setConn(false); setTimeout(connectWS, 1500); };
  ws.onerror = () => ws.close();
  ws.onmessage = (e) => render(JSON.parse(e.data));
}
// Polling fallback — keeps telemetry live on hosts that block/proxy WebSockets.
setInterval(() => {
  if (!wsLive) fetch("/api/state").then((r) => r.json()).then(render).catch(() => {});
}, 2000);
function setConn(live) {
  $("conn-dot").className = "dot " + (live ? "live" : "dead");
  $("conn-text").textContent = live ? "live" : "reconnecting…";
}

/* ───────────────────────────── render snapshot ───────────────────────────── */
function render(s) {
  // top bar
  $("mode").textContent = s.mode;
  $("mode-pill").className = "stat mode-" + s.mode;
  $("danger").textContent = s.danger_score.toFixed(2);
  $("autonomy").textContent = s.autonomy.level.replace("_", " ");
  const brain = $("brain-badge");
  if (brain && s.ai_brain)
    brain.textContent = s.ai_brain === "gemini" ? "brain: Gemini AI ✓" : "brain: rule-based";

  // vitals
  const v = s.vitals;
  setNum("hr", v.heart_rate); setNum("spo2", v.spo2);
  setNum("temp", v.body_temp_c); setNum("rr", v.respiratory_rate);
  setBar("stress-bar", s.human.stress_level);
  setBar("fear-bar", s.human.fear_level);
  setBar("panic-bar", s.human.panic_score);
  const consc = $("consc");
  consc.className = "consc" + (s.human.conscious ? "" : " out-cold");
  consc.innerHTML = "Consciousness: <b>" +
    (s.human.conscious ? "RESPONSIVE" : "UNRESPONSIVE") +
    "</b> <span class='muted'>(" + Math.round(s.human.consciousness_confidence * 100) + "% conf)</span>";

  // environment
  const env = s.environment;
  $("env").innerHTML = [
    envRow("Oxygen", env.oxygen_percent + " %", env.oxygen_percent < 16 ? "crit" : env.oxygen_percent < 19.5 ? "warn" : "ok"),
    envRow("Temperature", env.temperature_c + " °C", env.temperature_c > 55 || env.temperature_c < 0 ? "crit" : env.temperature_c > 40 || env.temperature_c < 8 ? "warn" : "ok"),
    envRow("Radiation", env.radiation_msv + " mSv", env.radiation_msv > 100 ? "crit" : env.radiation_msv > 20 ? "warn" : "ok"),
    envRow("Pressure", env.pressure_hpa + " hPa", env.pressure_hpa > 2500 ? "crit" : env.pressure_hpa > 1500 ? "warn" : "ok"),
    envRow("Hull integrity", env.hull_integrity + " %", env.hull_integrity < 60 ? "crit" : env.hull_integrity < 85 ? "warn" : "ok"),
    envRow("CO₂", env.co2_ppm + " ppm", env.co2_ppm > 5000 ? "crit" : env.co2_ppm > 2000 ? "warn" : "ok"),
  ].join("");

  // resources
  const r = s.resources;
  $("resources").innerHTML = [
    envRow("Food rations", r.food_rations + " packs", r.food_rations <= 7 ? "crit" : r.food_rations < 15 ? "warn" : "ok"),
    envRow("Water", r.water_liters + " L", r.water_liters <= 14 ? "crit" : "ok"),
    envRow("Medkits", r.medkits, r.medkits === 0 ? "crit" : "ok"),
    envRow("Battery", r.battery_percent + " %", r.battery_percent < 20 ? "warn" : "ok"),
  ].join("");

  // threats
  const tw = $("threats");
  if (!s.threats.length) tw.innerHTML = "<span class='muted'>None — all systems nominal.</span>";
  else tw.innerHTML = s.threats.map((t) =>
    `<div class="threat t-${t.severity}"><span class="sev sev-${t.severity}">${t.severity}</span>${t.description}` +
    (t.ttc != null ? ` <span class="muted">· ~${t.ttc}s to critical</span>` : "") + `</div>`
  ).join("");
  $("reasoning").innerHTML = s.reasoning.map((x) => `<div>↳ ${x}</div>`).join("");

  // rescue
  $("rescue").innerHTML = [
    envLine(s.rescue.satellite), envLine(s.rescue.beacon),
    envLine(s.rescue.distress), envLine(s.rescue.airgap),
  ].join("");
  const ntfy = $("ntfy-line");
  if (ntfy) {
    ntfy.innerHTML = s.rescue.ntfy_topic
      ? `📲 Real phone alerts → subscribe to topic <b>${s.rescue.ntfy_topic}</b> in the ntfy app (or ${s.rescue.ntfy_server}/${s.rescue.ntfy_topic})`
      : "";
  }

  // events
  $("events").innerHTML = (s.events || []).slice().reverse().map((e) =>
    `<div class="ev ${e.level}"><span class="t">${e.t}</span><span>${e.message}</span></div>`
  ).join("");

  // zero-interaction status
  const zi = $("zi-status");
  if (s.silence.armed) {
    zi.classList.remove("muted");
    zi.innerHTML = `⏳ WATCHING · silence ${s.silence.duration}s (accel) · level <b>${s.silence.level.replace("_", " ")}</b>`;
  }

  // banner on autonomous / emergency transitions
  updateBanner(s);
  lastMode = s.mode;
}

function updateBanner(s) {
  const b = $("banner");
  if (s.mode === "AUTONOMOUS") {
    b.className = "banner crit";
    b.textContent = s.human.conscious
      ? "⚠ AUTONOMOUS MODE — AI has assumed control of life-critical systems"
      : "⚠ OCCUPANT UNRESPONSIVE — AI operating pod autonomously & broadcasting distress";
    if (lastMode !== "AUTONOMOUS") speak("Autonomous mode engaged. I have control.");
  } else if (s.mode === "EMERGENCY") {
    b.className = "banner warn"; b.textContent = "▲ EMERGENCY — elevated threat, safety protocols active";
  } else {
    b.className = "banner hidden"; b.textContent = "";
  }
}

const setNum = (id, val) => { $(id).textContent = val == null ? "—" : val; };
const setBar = (id, frac) => { $(id).style.width = Math.round((frac || 0) * 100) + "%"; };
const envRow = (label, val, cls) =>
  `<li class="${cls || ""}"><span>${label}</span><b>${val}</b></li>`;
const envLine = (text) => `<li><span>${text}</span></li>`;

/* ────────────────────────────── interaction ──────────────────────────────── */
function pushMsg(text, who, emg) {
  const d = document.createElement("div");
  d.className = "msg " + who + (emg ? " emg" : "");
  d.innerHTML = `<b>${who === "ai" ? "AUREXIS" : "YOU"}</b>${text}`;
  $("chat").appendChild(d);
  $("chat").scrollTop = $("chat").scrollHeight;
}

async function sendChat() {
  const input = $("chat-input");
  const text = input.value.trim();
  if (!text) return;
  input.value = "";
  pushMsg(text, "user");
  const res = await api("/api/interact", { text, source: "text" });
  handleResponse(res);
}

function handleResponse(res) {
  pushMsg(res.response, "ai", res.is_emergency);
  $("intent-strip").innerHTML =
    `intent <b>${res.intent}</b> · conf ${res.confidence} · ${res.reasoning}` +
    (res.is_screaming ? " · <b>screaming</b>" : "") +
    (res.language && res.language !== "en" ? ` · lang <b>${res.language}</b>` : "");
  speak(res.response);
}

/* ─────────────────────────── voice (Web Speech API) ──────────────────────── */
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
let recog = null, listening = false;

if (SR) {
  recog = new SR();
  recog.lang = "en-US";
  recog.interimResults = false;
  recog.maxAlternatives = 1;
  recog.onresult = async (e) => {
    const text = e.results[0][0].transcript;
    pushMsg(text, "user");
    const res = await api("/api/interact", { text, source: "voice" });
    handleResponse(res);
  };
  recog.onend = () => { listening = false; $("mic-btn").classList.remove("rec"); };
  recog.onerror = () => { listening = false; $("mic-btn").classList.remove("rec"); };
} else {
  $("voice-badge").textContent = "voice: type (browser has no Web Speech)";
}

function toggleMic() {
  if (!recog) { alert("Your browser doesn't support the Web Speech API. Use Chrome or Edge, or type instead."); return; }
  if (listening) { recog.stop(); return; }
  listening = true; $("mic-btn").classList.add("rec"); recog.start();
}

function speak(text) {
  if (!ttsOn || !window.speechSynthesis) return;
  const u = new SpeechSynthesisUtterance(text.replace(/[⚠🚨📡◈]/g, ""));
  u.rate = 1.02; u.pitch = 0.95;
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(u);
}
function toggleTTS() {
  ttsOn = !ttsOn;
  $("tts-toggle").textContent = ttsOn ? "🔊 Voice on" : "🔇 Voice off";
  if (!ttsOn && window.speechSynthesis) window.speechSynthesis.cancel();
}

/* ───────────────────────────── feature actions ───────────────────────────── */
async function reportInjury() {
  const inp = $("injury-input");
  const description = inp.value.trim();
  if (!description) return;
  const d = await api("/api/emergency/injury", { description });
  $("injury-out").innerHTML =
    `<b>${d.injury_type.replace(/_/g, " ")}</b> · triage <b class="tri-${d.triage}">${d.triage}</b> ` +
    `(${d.triage_desc}) · bleeding ${d.bleeding_rate}` +
    (d.immobilize ? " · <b>immobilise</b>" : "") +
    `<ol class="steps">${d.treatment_steps.map((s) => `<li>${s}</li>`).join("")}</ol>` +
    `<span class="muted">Medkits used: ${d.medkits_used} · remaining: ${d.medkits_remaining}</span>`;
}

let inGame = false;
async function startGame(type) {
  const g = await api("/api/game/start", { game_type: type });
  inGame = true;
  $("game-q").innerHTML = `<b>${g.game_type}</b> · difficulty ${g.difficulty}/5<br>${g.question}` +
    (g.hint ? `<br><span class="muted">hint: ${g.hint}</span>` : "");
  $("game-answer-row").classList.remove("hidden");
  $("game-stats").textContent = g.stats;
  $("game-input").focus();
}
async function answerGame() {
  const a = $("game-input").value.trim();
  if (!a || !inGame) return;
  const r = await api("/api/game/answer", { answer: a });
  $("game-input").value = "";
  $("game-q").innerHTML += `<br>${r.message}`;
  $("game-stats").textContent = r.stats;
}

async function scenario(name) {
  const r = await api("/api/scenario", { name });
  if (name !== "reset")
    pushMsg(`Scenario injected: <b>${name}</b> → mode ${r.mode}, danger ${r.danger_score}`, "ai", r.mode === "AUTONOMOUS");
  else pushMsg("Environment reset to nominal.", "ai");
}

async function rescue(priority) {
  const r = await api("/api/rescue", { priority });
  pushMsg(`${priority} broadcast. ${r.satellite}` +
    (r.phone_alert ? `<br>📲 Real phone alert pushed → ${r.phone_alert}` : ""), "ai", true);
  speak(`${priority} broadcast. ${r.satellite}`);
}

async function testAlert() {
  const r = await api("/api/notify/test", {});
  if (r.sent)
    pushMsg(`Test alert pushed to ntfy topic <b>${r.topic}</b>. Subscribe to that topic in the ntfy app (phone) or open ${r.server}/${r.topic} — you should see it appear.`, "ai");
  else
    pushMsg("Phone alerts are disabled (no ntfy topic configured).", "ai");
}

async function armZI() {
  const r = await api("/api/zero-interaction/arm", {});
  $("zi-status").classList.remove("muted");
  $("zi-status").innerHTML = `⏳ ARMED — occupant unresponsive. Watching for autonomous takeover… (accel ${r.speedup}×)`;
  pushMsg("Simulating occupant unresponsive. Watch the event log — I will act with no input from you.", "ai");
}
async function disarmZI() {
  await api("/api/zero-interaction/disarm", {});
  $("zi-status").className = "out muted";
  $("zi-status").textContent = "Standby.";
}

/* ─────────────────────────────── boot ────────────────────────────────────── */
// populate immediately via REST so the HUD is never blank, then stream via WS
fetch("/api/state").then((r) => r.json()).then(render).catch(() => {});
connectWS();
// prime speech synthesis voices (some browsers load them async)
if (window.speechSynthesis) window.speechSynthesis.getVoices();
