import requests
import json

try:
    response = requests.post(
        "http://127.0.0.1:8000/analyze",
        data={"text": "test message", "user_age_group": "Teenagers"}
    )
    if response.status_code == 200:
        data = response.json()
        print("Backend Response Keys:", data.keys())
        if "global_risk_data" in data:
            print("SUCCESS: global_risk_data found.")
            print("First item:", data["global_risk_data"][0])
        else:
            print("FAILURE: global_risk_data NOT found.")
    else:
        print(f"ERROR: Status code {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"EXCEPT: {e}")
