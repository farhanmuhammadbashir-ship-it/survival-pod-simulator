
import http.server
import socketserver
import json
import random
import time
import webbrowser
import os
import threading
import re
import glob

# Configuration
PORT = 8000
# Calculate paths relative to this script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(SCRIPT_DIR, "static")
DOCS_DIR = os.path.dirname(SCRIPT_DIR) # Parent directory where .md files are


# ... (Imports remain the same)

class RajputBrain:
    def __init__(self):
        self.name = "RAJPUT"
        self.user = None # Start UNKNOWN
        self.state = "AWAITING_IDENTITY" # States: AWAITING_IDENTITY, AUTHENTICATED
        
        self.systems = {"power": 98.4, "oxygen": 100, "integrity": 100}
        self.inventory = {"medkits": 2, "rations": 12, "water": "50L"}
        
        self.knowledge_base = {} 
        self.load_knowledge()

    def load_knowledge(self):
        # (Same loading logic as before)
        print("[BRAIN] Loading Neural Pathways (Documentation)...")
        pattern = os.path.join(DOCS_DIR, "*.md")
        files = glob.glob(pattern)
        for f_path in files:
            filename = os.path.basename(f_path)
            try:
                with open(f_path, 'r', encoding='utf-8') as f:
                    self.knowledge_base[filename.split('.')[0].lower()] = f.read()
            except: pass

    def process_command(self, text):
        text = text.lower()

        # STATE 1: UNKNOWN USER (The "Security Gate")
        if self.state == "AWAITING_IDENTITY":
            return self.handle_identity_challenge(text)

        # STATE 2: AUTHENTICATED (Normal Operation)
        return self.handle_authenticated_command(text)

    def handle_identity_challenge(self, text):
        # Check if user says a valid name
        if "farhan" in text:
            self.user = "Mr. Farhan"
            self.state = "AUTHENTICATED"
            return f"Voice Pattern Confirmed. Access Granted. Welcome back, {self.user}. awaiting commands."
        
        if "sarah" in text or "doctor" in text:
            self.user = "Dr. Sarah"
            self.state = "AUTHENTICATED"
            return f"Medical Officer Recognized. Welcome, {self.user}. Sickbay controls active."
            
        if "guest" in text:
             self.user = "Guest"
             self.state = "AUTHENTICATED" 
             return "Guest Access Authorized. Limited functionality available."

        return "UNAUTHORIZED USER. Please state your name for voice verification."

    def handle_authenticated_command(self, text):
        # 1. LOGOUT
        if "logout" in text or "lock" in text:
            self.state = "AWAITING_IDENTITY"
            self.user = None
            return "System Locking. Goodbye."

        # 2. INVENTORY & STOCK (Smart Regex + Typos)
        if re.search(r'(stock|stck|inventory|supplies|ration|food|water|med|kit)', text):
            return self.check_stock_smart(text)

        # 3. MEDICAL
        if re.search(r'(hurt|pain|blood|injur|doctor|wound|broken)', text):
            return self.medical_protocol()
            
        # 4. SATELLITE
        if re.search(r'(satellite|signal|uplink|call|connect)', text):
             return "Aligning dish... Satellite uplink established."

        # 5. KNOWLEDGE QUERY (Docs)
        kb_response = self.query_knowledge_base(text)
        if kb_response:
            return kb_response
            
        # 6. CONVERSATIONAL FILLER
        if "thank" in text: return f"You are welcome, {self.user}."
        if "status" in text: return "All Systems Nominal."

        return f"I heard '{text}'. I am listening, {self.user}."

    # ... (Knowledge Query and Stock methods remain same as v5.1)
    def check_stock_smart(self, text):
        if re.search(r'(food|ration|eat|hungry)', text):
            return f"Rations: {self.inventory['rations']} packs."
        if re.search(r'(med|kit|health)', text):
            return f"Medical Bay: {self.inventory['medkits']} MedKits ready."
        return f"Full Inventory: MedKits ({self.inventory['medkits']}), Rations ({self.inventory['rations']})."

    def medical_protocol(self):
        if self.inventory['medkits'] > 0:
            self.inventory['medkits'] -= 1
            return f"Deploying MedKit. ({self.inventory['medkits']} left). Stabilizing..."
        return "WARNING: MedKits Depleted."

    def query_knowledge_base(self, text):
         # (Keep existing logic)
        topic_map = {
            "sensor": "03-sensor-data-layer",
            "logic": "06-digital-logic-design",
            "evac": "07-emergency-evacuation",
            "fail": "13-failure-mode-analysis"
        }
        for keyword, file_key in topic_map.items():
            if keyword in text:
                for real_key in self.knowledge_base:
                    if file_key in real_key:
                         return f"DATABASE [{file_key.upper()}]:\n{self.knowledge_base[real_key][:150]}..."
        return None

# Global Brain
brain = RajputBrain()


class RajputHandler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/api/chat':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            user_input = data.get('message', '')
            response_text = brain.process_command(user_input)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = json.dumps({"response": response_text, "user": brain.user, "ai": brain.name})
            self.wfile.write(response.encode('utf-8'))
        else:
            self.send_error(404)

def run_server():
    # Helper to setup directories
    if not os.path.exists(STATIC_DIR):
        os.makedirs(STATIC_DIR, exist_ok=True)
    
    os.chdir(STATIC_DIR)
    
    with socketserver.TCPServer(("", PORT), RajputHandler) as httpd:
        print(f"SERVING RAJPUT AI ON PORT {PORT}")
        httpd.serve_forever()

if __name__ == "__main__":
    t = threading.Thread(target=run_server)
    t.daemon = True
    t.start()
    
    print("INITIALIZING RAJPUT AI...")
    time.sleep(1)
    webbrowser.open(f"http://localhost:{PORT}/rajput_hud.html")
    
    while True:
        time.sleep(1)
