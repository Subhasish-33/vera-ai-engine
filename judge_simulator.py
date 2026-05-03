import requests
import json
import time

BASE_URL = "http://localhost:8000"

def simulate_judge():
    print("🚀 Starting Judge Simulator (Chaos Test)...")

    # 1. Inject Merchant Context
    print("\n[1/4] Injecting Merchant Context...")
    m_payload = {
        "context_id": "ctx_m1",
        "scope": "merchant",
        "version": "1.0",
        "payload": {
            "merchant": {
                "merchant_id": "m_001",
                "name": "Pizza Paradise",
                "category": "restaurant",
                "performance": {"peak_hour_dip": 12}
            }
        }
    }
    r = requests.post(f"{BASE_URL}/v1/context", json=m_payload)
    print(f"Status: {r.status_code}, Response: {r.json()}")

    # 2. Inject Trigger Context (Missing standard format)
    print("\n[2/4] Injecting Chaos Trigger (Grounded values in root)...")
    t_payload = {
        "context_id": "ctx_t1",
        "scope": "trigger",
        "version": "1.0",
        "payload": {
            "merchant_id": "m_001",
            "local_intent_count": 450,
            "type": "intent_spike"
        }
    }
    r = requests.post(f"{BASE_URL}/v1/context", json=t_payload)
    print(f"Status: {r.status_code}, Response: {r.json()}")

    # 3. Fire Tick 1
    print("\n[3/4] Firing Tick 1...")
    start_time = time.time()
    r1 = requests.post(f"{BASE_URL}/v1/tick", json={"merchant_id": "m_001"})
    latency = time.time() - start_time
    data1 = r1.json()
    print(f"Latency: {latency:.2f}s")
    print(f"Response: {json.dumps(data1, indent=2)}")

    # 4. Fire Tick 2 (Suppression Check)
    print("\n[4/4] Firing Tick 2 (Suppression Check)...")
    r2 = requests.post(f"{BASE_URL}/v1/tick", json={"merchant_id": "m_001"})
    data2 = r2.json()
    
    if data1['suppression_key'] == data2['suppression_key']:
        print("\n✅ SUCCESS: Suppression keys match. Logic is deterministic.")
    else:
        print("\n❌ FAIL: Suppression keys mismatch!")
        
    if data2.get('suppressed') is True:
        print("✅ SUCCESS: Tick 2 correctly marked as suppressed: True.")
    else:
        print("❌ FAIL: Tick 2 not marked as suppressed! (Or flag missing)")

    # 5. Specificity Check
    msg = data1.get('message', '')
    if any(char.isdigit() for char in msg):
        print("✅ SUCCESS: Message is grounded with numerical data.")
    else:
        print("❌ FAIL: Message lacks numerical grounding!")

if __name__ == "__main__":
    try:
        simulate_judge()
    except Exception as e:
        print(f"Error: {e}. Is the server running at {BASE_URL}?")
