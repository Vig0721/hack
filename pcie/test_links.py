import requests

url = "http://127.0.0.1:8000/analyze"
data = {
    "text": "Click here http://paypal-secure-login.xyz/verify/account to verify your account URGENT! Also try http://192.168.1.1/setup.exe",
    "user_age_group": "Elderly"
}

r = requests.post(url, data=data)
d = r.json()

print("link_threats count:", len(d.get("link_threats", [])))
for x in d.get("link_threats", []):
    print(f"  URL: {x['url'][:60]}")
    print(f"  Type: {x['threat_type']}, Level: {x['threat_level']}, Score: {x['risk_score']}")
    print(f"  Verdict: {x['verdict'][:70]}")
    print()
