# WSO2 ESB Microservices POC

## Setup

### 1. Download WSO2 Micro Integrator
1. Go to https://wso2.com/integrator/mi/
2. Sign up with your university email
3. Download and extract to your preferred location

### 2. Install Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Start Microservices
```bash
python start_all_services.py
```

Verify all services are running:
- Passenger: http://localhost:8001
- Payment: http://localhost:8002
- Booking: http://localhost:8003
- GPS: http://localhost:8004
- Incident: http://localhost:8005
- Notification: http://localhost:8006

### 3. Deploy WSO2 ESB APIs

Copy the BookTripAPI.xml file into the extracted wso2 folder into this folder exactly
wso2/repository/deployment/server/synapse-configs/default/api/

### 4. Start WSO2 ESB
```bash
cd path-to-wso2/wso2/bin
./micro-integrator.sh
```

## Test

```bash
curl -X POST http://localhost:8290/book-trip/ \
  -H "Content-Type: application/json" \
  -d '{"passenger_id": 1, "origin": "Tunis", "destination": "Sousse"}'
```

## Architecture

**Book Trip Flow (Orchestrated by WSO2 ESB):**
1. Verify passenger → Passenger Service (8001)
2. Check vehicle → GPS Service (8004)
3. Process payment → Payment Service (8002)
4. Create booking → Booking Service (8003)
5. Send notification → Notification Service (8006)