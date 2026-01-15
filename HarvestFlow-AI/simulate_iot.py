import requests
import random
import time
from datetime import datetime

# Configuration
API_URL = "http://localhost:8000/graphql"
# In a real scenario, you would authenticate first to get a token
# HEADERS = {"Authorization": "Bearer ..."} 

FIELD_IDS = ["00000000-0000-0000-0000-000000000001", "00000000-0000-0000-0000-000000000002"] # Replace with real UUIDs from DB if known, using dummy for now

MUTATION = """
mutation RecordSensor($fieldId: String!, $sensorId: String!, $moisture: Float!, $temp: Float!, $nitro: Float!) {
  recordSensorReading(fieldId: $fieldId, sensorId: $sensorId, moisture: $moisture, temp: $temp, nitrogen: $nitro)
}
"""

def generate_telemetry(field_id):
    return {
        "fieldId": field_id, # The backend expects a UUID, but our resolver might handle strings.
        "sensorId": f"sensor-{random.randint(1, 5)}",
        "moisture": round(random.uniform(20.0, 45.0), 1),
        "temp": round(random.uniform(18.0, 32.0), 1),
        "nitro": round(random.uniform(0.5, 2.0), 2)
    }

def simulate():
    print(f" 🌱 Starting IoT Simulation sending to {API_URL}...")
    try:
        while True:
            for fid in FIELD_IDS:
                payload = generate_telemetry(fid)
                response = requests.post(API_URL, json={
                    "query": MUTATION,
                    "variables": payload
                })
                
                if response.status_code == 200 and "errors" not in response.json():
                    print(f" [Field {fid}] ✅ Sent: Moisture={payload['moisture']}% Temp={payload['temp']}C")
                else:
                    print(f" ❌ Error: {response.text}")
            
            time.sleep(2) # Send every 2 seconds
    except KeyboardInterrupt:
        print("\n 🛑 Simulation stopped.")

if __name__ == "__main__":
    simulate()
