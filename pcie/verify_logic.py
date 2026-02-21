import requests

texts = [
    "Breaking: Hospital scam exposed affecting millions of elderly people and their pensions.",
    "Just a normal day at the park with the kids.",
    "As an AI language model, I cannot provide medical advice but it is important to note the tapestry of human health."
]

print("--- VERIFICATION START ---")
for t in texts:
    try:
        r = requests.post('http://127.0.0.1:8000/analyze', data={'text': t, 'user_age_group': 'Elderly'})
        j = r.json()
        print(f"Text Snippet: {t[:30]}...")
        print(f"Narrative: {j['narrative_type']} | Confidence: {j['narrative_confidence']:.2f}%")
        
        # Check alignment
        group_risk = next(d['risk_score'] for d in j['demographic_risks'] if d['age_group'] == 'Elderly')
        print(f"Group Risk (Elderly): {group_risk}")
        print(f"Personal Impact (IIS): {j['individual_impact_score']:.2f}")
        
        # Verify IIS mapping (100% Sync)
        print(f"Is IIS Perfectly Synced? {'YES' if j['individual_impact_score'] == group_risk else 'NO'}")
        print("---")
    except Exception as e:
        print(f"Error: {e}")
print("--- VERIFICATION END ---")
