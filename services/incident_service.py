# ========================================
# SERVICE 5: INCIDENT SERVICE (Port 8005)
# ========================================
# File: incident_service.py

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import random
import uvicorn
from datetime import datetime

app = FastAPI(title="Incident Service", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

INCIDENTS = {}

class IncidentCreate(BaseModel):
    vehicle_id: int
    incident_type: str  # "BREAKDOWN", "DELAY", "ACCIDENT"
    description: str
    severity: str  # "LOW", "MEDIUM", "HIGH"
    location: Optional[dict] = None

class IncidentUpdate(BaseModel):
    status: str  # "PENDING", "IN_PROGRESS", "RESOLVED"
    resolution_notes: Optional[str] = None

@app.get("/")
def root():
    return {"service": "Incident Service", "status": "running", "port": 8005}

@app.post("/incidents")
def create_incident(incident: IncidentCreate):
    incident_id = random.randint(2000, 9999)
    
    incident_data = {
        "incident_id": incident_id,
        "vehicle_id": incident.vehicle_id,
        "incident_type": incident.incident_type,
        "description": incident.description,
        "severity": incident.severity,
        "location": incident.location or {"latitude": 36.8065, "longitude": 10.1815},
        "status": "PENDING",
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "affected_passengers": []
    }
    
    INCIDENTS[incident_id] = incident_data
    return incident_data

@app.get("/incidents")
def get_all_incidents(status: Optional[str] = None):
    incidents = list(INCIDENTS.values())
    
    if status:
        incidents = [i for i in incidents if i["status"] == status]
    
    return {"incidents": incidents, "count": len(incidents)}

@app.get("/incidents/{incident_id}")
def get_incident(incident_id: int):
    incident = INCIDENTS.get(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident

@app.put("/incidents/{incident_id}")
def update_incident(incident_id: int, update: IncidentUpdate):
    incident = INCIDENTS.get(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    incident["status"] = update.status
    incident["updated_at"] = datetime.now().isoformat()
    
    if update.resolution_notes:
        incident["resolution_notes"] = update.resolution_notes
    
    return incident

@app.post("/incidents/{incident_id}/notify")
def notify_passengers(incident_id: int, passenger_ids: List[int]):
    incident = INCIDENTS.get(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    incident["affected_passengers"] = passenger_ids
    
    return {
        "incident_id": incident_id,
        "notified_passengers": len(passenger_ids),
        "notification_status": "SENT",
        "message": f"Incident notification sent to {len(passenger_ids)} passengers"
    }
