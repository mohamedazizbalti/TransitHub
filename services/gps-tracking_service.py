# ========================================
# SERVICE 3: GPS TRACKING SERVICE (Port 8004)
# ========================================
# File: gps_service.py

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import random
import uvicorn
from datetime import datetime, timedelta

app = FastAPI(title="GPS Tracking Service", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock GPS Data
VEHICLES = {
    101: {
        "vehicle_id": 101,
        "type": "BUS",
        "line": "Ligne 1",
        "route": "Tunis -> Sousse",
        "latitude": 36.8065,
        "longitude": 10.1815,
        "speed": 45.5,
        "status": "ACTIVE",
        "last_update": datetime.now().isoformat()
    },
    102: {
        "vehicle_id": 102,
        "type": "METRO",
        "line": "Metro 1",
        "route": "Tunis Centre -> Ariana",
        "latitude": 36.8500,
        "longitude": 10.1900,
        "speed": 60.0,
        "status": "ACTIVE",
        "last_update": datetime.now().isoformat()
    },
    103: {
        "vehicle_id": 103,
        "type": "BUS",
        "line": "Ligne 5",
        "route": "La Marsa -> Tunis",
        "latitude": 36.8770,
        "longitude": 10.3250,
        "speed": 0.0,
        "status": "STOPPED",
        "last_update": datetime.now().isoformat()
    }
}

class VehicleLocation(BaseModel):
    vehicle_id: int
    latitude: float
    longitude: float
    speed: float
    status: str

@app.get("/")
def root():
    return {"service": "GPS Tracking Service", "status": "running", "port": 8004}

@app.get("/vehicles")
def get_all_vehicles():
    return {"vehicles": list(VEHICLES.values()), "count": len(VEHICLES)}

@app.get("/vehicles/{vehicle_id}/location")
def get_vehicle_location(vehicle_id: int):
    vehicle = VEHICLES.get(vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    
    # Simulate slight movement
    vehicle["latitude"] += random.uniform(-0.001, 0.001)
    vehicle["longitude"] += random.uniform(-0.001, 0.001)
    vehicle["last_update"] = datetime.now().isoformat()
    
    return {
        "vehicle_id": vehicle_id,
        "location": {
            "latitude": vehicle["latitude"],
            "longitude": vehicle["longitude"]
        },
        "speed": vehicle["speed"],
        "status": vehicle["status"],
        "last_update": vehicle["last_update"]
    }

@app.get("/vehicles/{vehicle_id}/eta")
def get_vehicle_eta(vehicle_id: int, destination: str):
    vehicle = VEHICLES.get(vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    
    # Mock ETA calculation (random 5-30 minutes)
    eta_minutes = random.randint(5, 30)
    eta_time = datetime.now() + timedelta(minutes=eta_minutes)
    
    return {
        "vehicle_id": vehicle_id,
        "destination": destination,
        "eta": eta_time.isoformat(),
        "eta_minutes": eta_minutes,
        "current_location": {
            "latitude": vehicle["latitude"],
            "longitude": vehicle["longitude"]
        }
    }

@app.post("/vehicles/{vehicle_id}/alert")
def create_geofence_alert(vehicle_id: int):
    if vehicle_id not in VEHICLES:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return {
        "vehicle_id": vehicle_id,
        "alert": "Geofence alert created",
        "status": "ACTIVE"
    }

