# ========================================
# SERVICE 6: NOTIFICATION SERVICE (Port 8006)
# ========================================
# File: notification_service.py

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import random
import uvicorn
from datetime import datetime

app = FastAPI(title="Notification Service", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

NOTIFICATIONS = {}
NOTIFICATION_ID_COUNTER = 1

class NotificationRequest(BaseModel):
    passenger_id: int
    channel: str  # "PUSH", "EMAIL", "SMS"
    message: str
    title: Optional[str] = None
    priority: Optional[str] = "NORMAL"  # "LOW", "NORMAL", "HIGH"

@app.get("/")
def root():
    return {"service": "Notification Service", "status": "running", "port": 8006}

@app.post("/notifications/send")
def send_notification(notif: NotificationRequest):
    global NOTIFICATION_ID_COUNTER
    
    notification_id = NOTIFICATION_ID_COUNTER
    NOTIFICATION_ID_COUNTER += 1
    
    notification = {
        "notification_id": notification_id,
        "passenger_id": notif.passenger_id,
        "channel": notif.channel,
        "title": notif.title or "TransitHub Notification",
        "message": notif.message,
        "priority": notif.priority,
        "status": "SENT",
        "sent_at": datetime.now().isoformat(),
        "read": False
    }
    
    if notification_id not in NOTIFICATIONS:
        NOTIFICATIONS[notification_id] = []
    NOTIFICATIONS[notification_id] = notification
    
    # Simulate channel-specific logic
    channel_response = {
        "PUSH": {"fcm_token": f"FCM-{random.randint(1000, 9999)}", "delivered": True},
        "EMAIL": {"email_id": f"EMAIL-{random.randint(1000, 9999)}", "delivered": True},
        "SMS": {"sms_id": f"SMS-{random.randint(1000, 9999)}", "delivered": True}
    }
    
    return {
        **notification,
        "channel_details": channel_response.get(notif.channel, {})
    }

@app.get("/notifications/{passenger_id}")
def get_passenger_notifications(passenger_id: int):
    passenger_notifs = [
        n for n in NOTIFICATIONS.values() 
        if isinstance(n, dict) and n.get("passenger_id") == passenger_id
    ]
    
    return {
        "passenger_id": passenger_id,
        "notifications": passenger_notifs,
        "count": len(passenger_notifs)
    }

@app.put("/notifications/{notification_id}/read")
def mark_as_read(notification_id: int):
    notification = NOTIFICATIONS.get(notification_id)
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    notification["read"] = True
    notification["read_at"] = datetime.now().isoformat()
    
    return notification

@app.post("/notifications/broadcast")
def broadcast_notification(notif: NotificationRequest, passenger_ids: List[int]):
    sent_notifications = []
    
    for pid in passenger_ids:
        notif.passenger_id = pid
        result = send_notification(notif)
        sent_notifications.append(result)
    
    return {
        "broadcast_id": random.randint(10000, 99999),
        "total_sent": len(sent_notifications),
        "notifications": sent_notifications
    }
