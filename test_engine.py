import httpx
import json
import time

BASE_URL = "http://localhost:8000"

def test_vera_flow():
    # 1. Health Check
    response = httpx.get(f"{BASE_URL}/v1/healthz")
    print(f"Healthz: {response.json()}")

    # 2. Store Context
    context_payload = {
        "context_id": "ctx_123",
        "category": "Restaurant",
        "merchant": {
            "merchant_id": "m_456",
            "name": "The Spice Garden",
            "location": "Indiranagar, Bangalore",
            "category": "Restaurant",
            "performance": [
                {"metric": "searches", "value": 190, "trend": "up"},
                {"metric": "orders", "value": 45, "trend": "down"}
            ],
            "offers": [
                {"offer_id": "off_1", "title": "Buy 1 Get 1", "status": "active", "performance": {"redemptions": 12}}
            ]
        },
        "trigger": {
            "type": "recall",
            "description": "High search volume but low order conversion"
        }
    }
    
    response = httpx.post(f"{BASE_URL}/v1/context", json=context_payload)
    print(f"Post Context: {response.json()}")

    # 3. Tick (Message Generation)
    response = httpx.post(f"{BASE_URL}/v1/tick?context_id=ctx_123")
    print(f"Tick Response:\n{json.dumps(response.json(), indent=2)}")

if __name__ == "__main__":
    # Note: main.py must be running for this to work
    try:
        test_vera_flow()
    except Exception as e:
        print(f"Error connecting to server: {e}")
        print("Make sure to run 'uvicorn main:app --reload' first.")
