# ========================================
# SERVICE 2: BOOKING SERVICE (Port 8003)
# ========================================
# File: booking_service.py

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import random
import uvicorn
from datetime import datetime

app = FastAPI(title="Booking Service", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BOOKINGS = {}

class BookingRequest(BaseModel):
    passenger_id: int
    origin: str
    destination: str
    vehicle_id: Optional[int] = None

class Booking(BaseModel):
    booking_id: int
    passenger_id: int
    origin: str
    destination: str
    status: str
    ticket_qr: str
    vehicle_id: Optional[int]
    created_at: str

@app.get("/")
def root():
    return {"service": "Booking Service", "status": "running", "port": 8003}

@app.post("/bookings")
def create_booking(booking_req: BookingRequest):
    booking_id = random.randint(1000, 9999)
    booking = {
        "booking_id": booking_id,
        "passenger_id": booking_req.passenger_id,
        "origin": booking_req.origin,
        "destination": booking_req.destination,
        "status": "CONFIRMED",
        "ticket_qr": f"QR-{booking_id}-{random.randint(1000, 9999)}",
        "vehicle_id": booking_req.vehicle_id or random.randint(100, 200),
        "created_at": datetime.now().isoformat()
    }
    BOOKINGS[booking_id] = booking
    return booking

@app.get("/bookings/{booking_id}")
def get_booking(booking_id: int):
    booking = BOOKINGS.get(booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking

@app.delete("/bookings/{booking_id}")
def cancel_booking(booking_id: int):
    if booking_id not in BOOKINGS:
        raise HTTPException(status_code=404, detail="Booking not found")
    BOOKINGS[booking_id]["status"] = "CANCELLED"
    return {"message": "Booking cancelled", "booking_id": booking_id}

@app.get("/bookings/{booking_id}/ticket")
def get_ticket(booking_id: int):
    booking = BOOKINGS.get(booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return {
        "booking_id": booking_id,
        "qr_code": booking["ticket_qr"],
        "origin": booking["origin"],
        "destination": booking["destination"],
        "status": booking["status"]
    }