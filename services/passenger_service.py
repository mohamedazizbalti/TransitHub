# ========================================
# SERVICE 1: PASSENGER SERVICE (Port 8001)
# ========================================
# File: passenger_service.py

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

app = FastAPI(title="Passenger Service", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock Database
PASSENGERS = {
    1: {"id": 1, "name": "Ahmed Ben Ali", "email": "ahmed@example.com", "phone": "+216 20 123 456", "preferences": {"language": "fr"}},
    2: {"id": 2, "name": "Sara Mansour", "email": "sara@example.com", "phone": "+216 25 987 654", "preferences": {"language": "ar"}},
    3: {"id": 3, "name": "Mohamed Triki", "email": "mohamed@example.com", "phone": "+216 22 555 777", "preferences": {"language": "fr"}},
}

BOOKINGS_HISTORY = {
    1: [
        {"booking_id": 5001, "date": "2024-10-20", "route": "Tunis -> Sousse", "status": "COMPLETED"},
        {"booking_id": 5002, "date": "2024-10-22", "route": "Sousse -> Tunis", "status": "COMPLETED"},
    ],
    2: [
        {"booking_id": 5003, "date": "2024-10-21", "route": "Tunis -> Sfax", "status": "COMPLETED"},
    ],
}

class Passenger(BaseModel):
    id: int
    name: str
    email: str
    phone: str
    preferences: dict

@app.get("/")
def root():
    return {"service": "Passenger Service", "status": "running", "port": 8001}

@app.get("/passengers/{passenger_id}")
def get_passenger(passenger_id: int):
    passenger = PASSENGERS.get(passenger_id)
    if not passenger:
        raise HTTPException(status_code=404, detail="Passenger not found")
    return passenger

@app.get("/passengers/{passenger_id}/bookings")
def get_passenger_bookings(passenger_id: int):
    if passenger_id not in PASSENGERS:
        raise HTTPException(status_code=404, detail="Passenger not found")
    return {"passenger_id": passenger_id, "bookings": BOOKINGS_HISTORY.get(passenger_id, [])}

@app.post("/passengers")
def create_passenger(passenger: Passenger):
    if passenger.id in PASSENGERS:
        raise HTTPException(status_code=400, detail="Passenger already exists")
    PASSENGERS[passenger.id] = passenger.dict()
    return {"message": "Passenger created", "passenger": passenger}

@app.put("/passengers/{passenger_id}")
def update_passenger(passenger_id: int, passenger: Passenger):
    if passenger_id not in PASSENGERS:
        raise HTTPException(status_code=404, detail="Passenger not found")
    PASSENGERS[passenger_id] = passenger.dict()
    return {"message": "Passenger updated", "passenger": passenger}
