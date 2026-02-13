let isVoiceEnabled = false;
let currentCam = 'interior';
let thermalMode = false;
let synth = window.speechSynthesis;
let currentUser = null;

// Dynamic Login Sequence
window.onload = () => {
    const input = document.getElementById('user-id-input');
    input.focus();
    input.onkeypress = (e) => { if (e.key === 'Enter') dynamicLogin(); };

    // Voice prompt after 2 seconds
    setTimeout(() => {
        if (!isVoiceEnabled) {
            // Force a small prompt even if voice not enabled yet to guide user
            // but usually needs interaction first, so we'll wait for first click.
        }
    }, 2000);
};

function toggleVoice() {
    isVoiceEnabled = !isVoiceEnabled;
    const btn = document.getElementById('voice-toggle');
    btn.innerText = `VOICE: ${isVoiceEnabled ? 'ON' : 'OFF'}`;
    btn.classList.toggle('active', isVoiceEnabled);
    if (isVoiceEnabled) speak("Voice core initialized. Identify yourself for the manifest.");
}

async function dynamicLogin() {
    const name = document.getElementById('user-id-input').value.trim();
    if (!name) return;

    const status = document.getElementById('login-status');
    status.innerText = "VERIFYING IDENTITY...";

    speak(`Analyzing biometric signature for ${name}.`);

    await new Promise(r => setTimeout(r, 2000));

    let role = "REFUGEE";
    if (name.toLowerCase().includes("chen") || name.toLowerCase().includes("sarah")) role = "COMMANDER";
    if (name.toLowerCase().includes("marcus") || name.toLowerCase().includes("rodriguez")) role = "CHIEF ENGINEER";

    status.innerText = `IDENTITY CONFIRMED: ${role}`;
    speak(`Authorization granted. Welcome aboard, ${role} ${name}. Emergency protocols are now at your disposal.`);

    await new Promise(r => setTimeout(r, 1000));

    document.getElementById('user-display').innerText = name.toUpperCase();
    document.getElementById('login-overlay').classList.add('hidden');

    currentUser = name;
    addLogLine(`Logged in: ${name} (${role})`, 'info');
    renderCamera();
    updateUI();
}

function speak(text) {
    if (!isVoiceEnabled || !synth) return;
    synth.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    const voices = synth.getVoices();
    utter.voice = voices.find(v => v.name.includes('Google US English')) || voices[0];
    utter.pitch = 0.85;
    utter.rate = 1.05;
    synth.speak(utter);
}

// Visual Camera Feed (Detailed SVG)
function renderCamera() {
    const viewport = document.getElementById('camera-viewport');
    const existingSvg = viewport.querySelector('svg');
    if (existingSvg) existingSvg.remove();

    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", "0 0 200 120");

    if (currentCam === 'interior') {
        svg.innerHTML = `
            <rect x="0" y="0" width="200" height="120" fill="#050505"/>
            <!-- Pod Hull Outline -->
            <path d="M20 20 L180 20 Q190 20 190 30 L190 90 Q190 100 180 100 L20 100 Q10 100 10 90 L10 30 Q10 20 20 20" fill="none" stroke="var(--primary-dim)" stroke-width="0.5"/>
            <!-- Core Life Support -->
            <circle cx="100" cy="60" r="15" fill="rgba(0,255,0,0.1)" stroke="var(--primary)"/>
            <rect x="95" y="55" width="10" height="10" fill="var(--primary)">
                <animate attributeName="opacity" values="0.1;1;0.1" dur="2s" repeatCount="indefinite"/>
            </rect>
            <!-- Air Ducts -->
            <path d="M115 60 H180 M85 60 H20 M100 45 V20 M100 75 V100" stroke="var(--primary-dim)" stroke-dasharray="2,2"/>
            <text x="100" y="40" text-anchor="middle" font-size="4" fill="var(--primary-dim)">LIFE CORE 01</text>
        `;
    } else {
        svg.innerHTML = `
            <rect x="0" y="0" width="200" height="120" fill="#000"/>
            <!-- Stars -->
            <circle cx="20" cy="20" r="0.5" fill="#fff"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></circle>
            <circle cx="160" cy="80" r="0.5" fill="#fff"><animate attributeName="opacity" values="0;1;0" dur="1.5s" repeatCount="indefinite"/></circle>
            <!-- Distant Planet -->
            <circle cx="40" cy="70" r="20" fill="none" stroke="var(--primary-dim)" stroke-width="0.3"/>
            <path d="M20 70 Q40 50 60 70" fill="none" stroke="var(--primary-dim)" stroke-width="0.2"/>
            <!-- Pod Exterior Detail -->
            <rect x="80" y="100" width="40" height="15" fill="rgba(0,255,0,0.2)" stroke="var(--primary)"/>
            <text x="100" y="112" text-anchor="middle" font-size="5" fill="var(--primary)">AUREXIS HULL</text>
        `;
    }
    viewport.prepend(svg);
}

function switchCam(type) {
    currentCam = type;
    document.getElementById('cam-label').innerText = `CAM 01: ${type.toUpperCase()}`;
    renderCamera();
    speak(`Switching to ${type} camera feed.`);
}

function toggleThermal() {
    thermalMode = !thermalMode;
    document.getElementById('camera-viewport').classList.toggle('thermal-mode', thermalMode);
    speak(thermalMode ? "Thermal imaging active." : "Thermal imaging deactivated.");
}

// Core App Functional Logic
async function updateUI() {
    try {
        const response = await fetch('/status');
        const data = await response.json();
        const pod = data.pod_status;

        if (pod.sensors.internal_temp) {
            document.getElementById('val-temp').innerText = pod.sensors.internal_temp.toFixed(1) + '°C';
            document.getElementById('val-o2').innerText = pod.sensors.o2_percentage.toFixed(1) + '%';
            document.getElementById('val-pressure').innerText = (pod.sensors.internal_pressure || 101.3).toFixed(1) + ' kPa';
            document.getElementById('val-battery').innerText = pod.sensors.battery.toFixed(0) + '%';
            document.getElementById('val-battery-bar').style.width = pod.sensors.battery + '%';
            document.getElementById('val-co2').innerText = pod.sensors.co2_ppm.toFixed(0) + ' ppm';
        }

        const badge = document.getElementById('status-badge');
        badge.innerText = pod.system_state;
        badge.className = 'badge ' + pod.system_state.toLowerCase();

        // Crew Injection
        const crewList = document.getElementById('crew-list');
        crewList.innerHTML = '';
        data.users.forEach(user => {
            const div = document.createElement('div');
            div.className = 'crew-item';
            div.innerHTML = `
                <div class="crew-info">
                    <h4>${user.name}</h4>
                    <p>${user.health_status}</p>
                </div>
                <div class="vital-grid">
                    <div class="vital"><label>HR</label><span>${user.heart_rate}</span></div>
                    <div class="vital"><label>SpO2</label><span>${user.spo2}%</span></div>
                </div>
            `;
            crewList.appendChild(div);
        });

        // Log and Voice Alerts
        if (pod.ai_recommendations.length > 0) {
            const latest = pod.ai_recommendations[0];
            if (latest.priority === 'EMERGENCY') {
                speak(`CRITICAL: ${latest.reasoning}`);
            }
            pod.ai_recommendations.forEach(rec => {
                addLogLine(`[${rec.ai_name}] ${rec.action}`, rec.priority.toLowerCase());
            });
        }

    } catch (err) { }
}

async function step() {
    const btn = document.querySelector('.step-btn');
    btn.disabled = true;
    try {
        await fetch('/step', { method: 'POST' });
        await updateUI();
    } finally {
        btn.disabled = false;
    }
}

async function override(sensor, value) {
    try {
        await fetch('/update_sensor', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ sensor_id: sensor, value: value })
        });
        speak(`Manual override detected on ${sensor.replace('_', ' ')} sensors.`);
        addLogLine(`OVERRIDE: ${sensor} set to ${value}`, 'emergency');
    } catch (err) { }
}

function addLogLine(text, type) {
    const logContainer = document.getElementById('log-container');
    const div = document.createElement('div');
    div.className = 'log-line ' + type;
    div.innerText = `[${new Date().toLocaleTimeString()}] ${text}`;
    logContainer.prepend(div);
}

function resetSystem() {
    if (confirm('Initiate hard reset?')) {
        fetch('/reset', { method: 'POST' }).then(() => location.reload());
    }
}

setInterval(() => {
    document.getElementById('current-time').innerText = new Date().toLocaleTimeString();
}, 1000);
