# ========================================
# SERVICE 4: PAYMENT SERVICE (Port 8002)
# ========================================
# File: payment_service.py

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import random
import uvicorn
from datetime import datetime

app = FastAPI(title="Payment Service", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PAYMENTS = {}

class PaymentRequest(BaseModel):
    amount: float
    method: str  # "CARD", "FLOUCI", "CASH"
    passenger_id: Optional[int] = None

class RefundRequest(BaseModel):
    reason: str

@app.get("/")
def root():
    return {"service": "Payment Service", "status": "running", "port": 8002}

@app.post("/payments")
def process_payment(payment_req: PaymentRequest):
    payment_id = random.randint(1000, 9999)
    
    # Simulate payment processing
    success = random.random() > 0.1  # 90% success rate
    
    payment = {
        "payment_id": payment_id,
        "amount": payment_req.amount,
        "method": payment_req.method,
        "status": "SUCCESS" if success else "FAILED",
        "transaction_id": f"TXN-{payment_id}-{random.randint(10000, 99999)}",
        "timestamp": datetime.now().isoformat(),
        "passenger_id": payment_req.passenger_id
    }
    
    PAYMENTS[payment_id] = payment
    
    if not success:
        raise HTTPException(status_code=402, detail="Payment failed")
    
    return payment

@app.get("/payments/{payment_id}")
def get_payment(payment_id: int):
    payment = PAYMENTS.get(payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment

@app.post("/payments/{payment_id}/refund")
def refund_payment(payment_id: int, refund_req: RefundRequest):
    payment = PAYMENTS.get(payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    if payment["status"] != "SUCCESS":
        raise HTTPException(status_code=400, detail="Cannot refund unsuccessful payment")
    
    refund = {
        "refund_id": random.randint(5000, 9999),
        "payment_id": payment_id,
        "amount": payment["amount"],
        "status": "REFUNDED",
        "reason": refund_req.reason,
        "timestamp": datetime.now().isoformat()
    }
    
    payment["status"] = "REFUNDED"
    
    return refund

@app.get("/invoices/{payment_id}")
def get_invoice(payment_id: int):
    payment = PAYMENTS.get(payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    return {
        "invoice_id": f"INV-{payment_id}",
        "payment_id": payment_id,
        "amount": payment["amount"],
        "status": payment["status"],
        "issued_date": payment["timestamp"],
        "download_url": f"/invoices/{payment_id}/download"
    }
