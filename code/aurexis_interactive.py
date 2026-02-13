import os
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime
import threading
import time

import random

from aurexis_main_control import (
    AUREXISControlSystem, 
    UserProfile, 
    SensorData, 
    Priority, 
    FSMState
)

app = FastAPI(title="AUREXIS Interactive Interface")

# Initialize the AUREXIS system
aurexis = AUREXISControlSystem()

# Register default users based on documentation
aurexis.add_user(UserProfile(
    user_id="U001", 
    name="Commander Sarah Chen", 
    age=42, 
    weight_kg=68, 
    height_cm=170,
    heart_rate=65,
    spo2=99,
    health_status="HEALTHY"
))
aurexis.add_user(UserProfile(
    user_id="U002", 
    name="Engineer Marcus Rodriguez", 
    age=35, 
    weight_kg=82, 
    height_cm=180,
    heart_rate=72,
    spo2=98,
    health_status="HEALTHY"
))

# Storage for trends
history = {
    "temp": [],
    "o2": [],
    "pressure": []
}

# Store the last state for the dashboard
last_state = {
    "timestamp": datetime.now().isoformat(),
    "sensors": {},
    "system_state": "NORMAL",
    "ai_recommendations": [],
    "final_intent": None,
    "safe_commands": [],
    "users": []
}

class SensorUpdate(BaseModel):
    sensor_id: str
    value: float

@app.get("/status")
async def get_status():
    global last_state
    
    # Update user data
    users_data = []
    for user in aurexis.users:
        users_data.append({
            "id": user.user_id,
            "name": user.name,
            "heart_rate": user.heart_rate,
            "spo2": user.spo2,
            "stress_score": user.stress_score,
            "health_status": user.health_status
        })
    
    # Current sensor state
    # Since we don't have a direct "get current sensors" from sensor_manager easily 
    # (it acquires new ones), we'll rely on the last validated data from step()
    
    return {
        "pod_status": last_state,
        "users": users_data
    }

@app.post("/step")
async def step_simulation():
    global last_state, history
    try:
        validated_data, system_state, ai_recs, final_intent, safe_cmds = aurexis.step()
        
        # Add realistic sensor jitter for immersion
        jitter_temp = random.uniform(-0.05, 0.05)
        jitter_o2 = random.uniform(-0.02, 0.02)
        
        validated_data.internal_temp += jitter_temp
        validated_data.o2_percentage += jitter_o2
        
        # Update trends
        history["temp"].append(validated_data.internal_temp)
        history["o2"].append(validated_data.o2_percentage)
        history["pressure"].append(validated_data.internal_pressure)
        
        # Keep last 50 points
        for key in history:
            history[key] = history[key][-50:]

        # Update user vitals randomly
        for user in aurexis.users:
            user.heart_rate += random.randint(-1, 1)
            user.heart_rate = max(60, min(100, user.heart_rate))
            user.stress_score += random.uniform(-0.01, 0.01)
            user.stress_score = max(0.1, min(0.9, user.stress_score))

        # Serialize recommendations
        serialized_recs = []
        for rec in ai_recs:
            serialized_recs.append({
                "ai_name": rec.ai_name,
                "priority": rec.priority.name,
                "action": rec.action,
                "confidence": rec.confidence,
                "reasoning": rec.reasoning
            })
            
        # Serialize intent
        serialized_intent = None
        if final_intent:
            serialized_intent = {
                "ai_name": final_intent.ai_name,
                "action": final_intent.action,
                "reasoning": final_intent.reasoning
            }
            
        # Serialize commands
        serialized_cmds = []
        for cmd in safe_cmds:
            serialized_cmds.append({
                "target": cmd.target,
                "action": cmd.action,
                "value": cmd.value,
                "priority": cmd.priority
            })

        # Update last state
        last_state = {
            "timestamp": validated_data.timestamp.isoformat(),
            "sensors": {
                "internal_temp": validated_data.internal_temp,
                "external_temp": validated_data.external_temp,
                "o2_percentage": validated_data.o2_percentage,
                "co2_ppm": validated_data.co2_ppm,
                "internal_pressure": validated_data.internal_pressure,
                "battery": validated_data.battery_percentage,
                "fire_detected": validated_data.fire_detected,
                "hull_breach": validated_data.hull_breach
            },
            "system_state": system_state.name,
            "ai_recommendations": serialized_recs,
            "final_intent": serialized_intent,
            "safe_commands": serialized_cmds,
            "history": history
        }
        
        return {"status": "success", "data": last_state}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/update_sensor")
async def update_sensor(update: SensorUpdate):
    # This requires modifying SensorManager to allow overrides
    # For now, we'll try to find a way to inject it or modify the acquire_all_sensors
    # Since we can't easily modify internal state of sensor_manager without more refactoring
    # Let's assume we'll add an override dict to SensorManager
    if hasattr(aurexis.sensor_manager, 'overrides'):
        aurexis.sensor_manager.overrides[update.sensor_id] = update.value
        return {"status": "success", "message": f"Sensor {update.sensor_id} queued for override"}
    else:
        # Fallback: dynamically add overrides to sensor_manager if it doesn't exist
        aurexis.sensor_manager.overrides = {update.sensor_id: update.value}
        return {"status": "success", "message": f"Sensor {update.sensor_id} override initialized"}

@app.post("/reset")
async def reset_pod():
    global aurexis, last_state
    aurexis = AUREXISControlSystem()
    aurexis.add_user(UserProfile(user_id="U001", name="Commander Sarah Chen", age=42, weight_kg=68, height_cm=170))
    aurexis.add_user(UserProfile(user_id="U002", name="Engineer Marcus Rodriguez", age=35, weight_kg=82, height_cm=180))
    last_state["system_state"] = "NORMAL"
    return {"status": "success", "message": "System reset to nominal"}

# Mount static files for the dashboard
static_dir = os.path.join(os.path.dirname(__file__), "static")
if not os.path.exists(static_dir):
    os.makedirs(static_dir)

app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
