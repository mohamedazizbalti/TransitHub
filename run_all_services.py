import subprocess
import time
import sys
import os

# Service configurations
SERVICES = [
    {"name": "passenger_service", "port": 8001, "file": "services/passenger_service.py"},
    {"name": "payment_service", "port": 8002, "file": "services/payment_service.py"},
    {"name": "booking_service", "port": 8003, "file": "services/booking_service.py"},
    {"name": "gps_tracking_service", "port": 8004, "file": "services/gps-tracking_service.py"},
    {"name": "incident_service", "port": 8005, "file": "services/incident_service.py"},
    {"name": "notification_service", "port": 8006, "file": "services/notification_service.py"},
]

def main():
    processes = []
    
    print("Starting all FastAPI services...\n")
    
    # Start each service
    for service in SERVICES:
        print(f"Starting {service['name']} on port {service['port']}...")
        
        try:
            # Convert file path to module format
            module_path = service['file'].replace('/', '.').replace('\\', '.').replace('.py', '')
            
            # Start uvicorn for each service with detached output
            process = subprocess.Popen(
                [
                    sys.executable, "-m", "uvicorn",
                    f"{module_path}:app",
                    "--host", "0.0.0.0",
                    "--port", str(service['port']),
                    "--reload"
                ],
                stdout=subprocess.DEVNULL,  # Suppress output to prevent blocking
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == 'win32' else 0
            )
            processes.append({
                "name": service['name'], 
                "process": process, 
                "port": service['port']
            })
            print(f"✓ {service['name']} started (PID: {process.pid})\n")
            time.sleep(0.5)  # Small delay between starts
            
        except Exception as e:
            print(f"✗ Failed to start {service['name']}: {e}\n")
    
    # Give services time to fully start
    print("Waiting for services to initialize...")
    time.sleep(3)
    
    print("\n" + "=" * 60)
    print("All services started successfully!")
    print("=" * 60)
    for p in processes:
        print(f"- {p['name']}: http://localhost:{p['port']} (PID: {p['process'].pid})")
    print("\nPress Ctrl+C to stop all services...")
    print("=" * 60 + "\n")
    
    try:
        # Keep the script running and monitor processes
        while True:
            time.sleep(2)
            # Check if any process has died
            for p in processes:
                if p['process'].poll() is not None:
                    print(f"\n⚠ Warning: {p['name']} has stopped (exit code: {p['process'].poll()})!")
                    
    except KeyboardInterrupt:
        print("\n\nStopping all services...")
        for p in processes:
            print(f"Stopping {p['name']} (PID: {p['process'].pid})...")
            try:
                p['process'].terminate()
            except:
                pass
        
        # Wait for graceful shutdown
        time.sleep(2)
        
        # Force kill if still running
        for p in processes:
            try:
                if p['process'].poll() is None:
                    p['process'].kill()
                    print(f"Force killed {p['name']}")
            except:
                pass
        
        print("\nAll services stopped.")

if __name__ == "__main__":
    main()