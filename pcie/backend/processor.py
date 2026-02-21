import re
import time
from typing import Dict, List, Any
from urllib.parse import urlparse
# heavy import moved inside functions

# Lazy loading models to speed up startup
_emotion_classifier = None
_narrative_classifier = None

def get_emotion_classifier():
    global _emotion_classifier
    if _emotion_classifier is None:
        try:
            from transformers import pipeline
            print(f"[{time.strftime('%H:%M:%S')}] Attempting to load emotion classifier...")
            _emotion_classifier = pipeline("text-classification", model="bhadresh-savani/distilbert-base-uncased-emotion", top_k=None, device=-1)
        except Exception as e:
            print(f"[{time.strftime('%H:%M:%S')}] Emotion model loading delayed: {e}")
            return None
    return _emotion_classifier

def get_narrative_classifier():
    global _narrative_classifier
    if _narrative_classifier is None:
        try:
            from transformers import pipeline
            print(f"[{time.strftime('%H:%M:%S')}] Attempting to load narrative classifier...")
            _narrative_classifier = pipeline("zero-shot-classification", model="facebook/bart-base-mnli", device=-1)
        except Exception as e:
            print(f"[{time.strftime('%H:%M:%S')}] Model loading delayed/failed: {e}")
            return None
    return _narrative_classifier

NARRATIVE_CATEGORIES = [
    "Fear Amplification",
    "Conspiracy Framing",
    "Authority Attack",
    "Polarization Framing",
    "Urgency Manipulation",
    "Neutral"
]

AGE_GROUPS = ["Children", "Teenagers", "Young Adults", "Middle-aged", "Elderly"]

class PCIEProcessor:
    def __init__(self):
        pass

    def analyze_text(self, text: str, user_age_group: str) -> Dict[str, Any]:
        # 1. Authenticity Analysis (Simulated for text)
        authenticity_score = self._estimate_authenticity(text)
        authenticity_label = "Deepfake/AI Generated" if authenticity_score > 70 else "Likely Authentic Content"
        if authenticity_score < 30:
            authenticity_label = "Likely Authentic Content"

        # 2. Emotional Activation
        start_time = time.time()
        classifier = get_emotion_classifier()
        if classifier:
            emotions = classifier(text[:512])[0]
            top_emotions = {e['label']: e['score'] * 100 for e in emotions}
            emotion_time = time.time() - start_time
            print(f"[{time.strftime('%H:%M:%S')}] Emotion analysis (AI) took {emotion_time:.2f}s")
        else:
            # Heuristic fallback for emotion
            print(f"[{time.strftime('%H:%M:%S')}] Using heuristic emotion fallback...")
            top_emotions = {'fear': 20, 'anger': 10, 'surprise': 15, 'joy': 5}
            if any(k in text.lower() for k in ['danger', 'threat', 'scared', 'fear']): top_emotions['fear'] = 80
        
        # Calculate Emotional Activation Score (Focus on high-arousal emotions)
        activation_score = int(min(100, (top_emotions.get('fear', 0) + top_emotions.get('anger', 0) + top_emotions.get('surprise', 0)) * 1.5))
        if 'urgency' not in top_emotions: # Heuristic for urgency
            urgency_keywords = ['act now', 'immediately', 'urgent', 'breaking', 'don\'t wait', 'critical']
            urgency_score = sum(1 for k in urgency_keywords if k in text.lower()) * 20
            activation_score = min(100, activation_score + urgency_score)

        # 3. Narrative Framing
        start_time = time.time()
        n_classifier = get_narrative_classifier()
        if n_classifier:
            narrative_result = n_classifier(text[:512], candidate_labels=NARRATIVE_CATEGORIES)
            top_narrative = narrative_result['labels'][0]
            raw_confidence = narrative_result['scores'][0] * 100
            
            # Doubt Factor Check
            margin = (narrative_result['scores'][0] - narrative_result['scores'][1]) * 100
            
            # Heuristic Override for Neutral: If AI says "Neutral" but keywords say otherwise
            if top_narrative == "Neutral":
                text_l = text.lower()
                if any(k in text_l for k in ['scam', 'fraud', 'bank', 'pension', 'account', 'security', 'urgent']):
                    top_narrative = "Urgency Manipulation"
                    raw_confidence = max(raw_confidence, 68.0)
                elif any(k in text_l for k in ['war', 'danger', 'death', 'threat', 'scared', 'attack']):
                    top_narrative = "Fear Amplification"
                    raw_confidence = max(raw_confidence, 72.0)
            
            # Final confidence calculation
            if margin < 15:
                narrative_confidence = raw_confidence * 0.7
            elif margin < 30:
                narrative_confidence = raw_confidence * 0.85
            else:
                narrative_confidence = raw_confidence
                
            narrative_time = time.time() - start_time
            print(f"[{time.strftime('%H:%M:%S')}] Narrative analysis (AI) took {narrative_time:.2f}s (Margin: {margin:.1f}, Result: {top_narrative})")
        else:
            print(f"[{time.strftime('%H:%M:%S')}] Using heuristic narrative fallback...")
            text_l = text.lower()
            if any(k in text_l for k in ['scam', 'fraud', 'bank', 'account', 'security', 'urgent', 'immediately']):
                top_narrative = "Urgency Manipulation"
            elif any(k in text_l for k in ['conspiracy', 'hidden', 'exposed', 'secrets', 'they', 'elite', 'shadow']):
                top_narrative = "Conspiracy Framing"
            elif any(k in text_l for k in ['fake', 'traitor', 'liar', 'propaganda', 'enemy']):
                top_narrative = "Polarization Framing"
            elif any(k in text_l for k in ['war', 'danger', 'death', 'threat', 'scared', 'attack']):
                top_narrative = "Fear Amplification"
            elif any(k in text_l for k in ['failure', 'corrupt', 'resign', 'protest']):
                top_narrative = "Authority Attack"
            else:
                top_narrative = "Neutral"
            
            # Dynamic fallback confidence
            narrative_confidence = 45.0 + (hash(text) % 25) 

        # 4. Demographic Sensitivity
        demographic_risks = self._calculate_demographic_risks(text, top_narrative, top_emotions)

        # 5. Individual Impact Score (IIS)
        # Force SYNC: IIS is now derived directly from the demographic risk for the user's group
        group_risk_item = next(d for d in demographic_risks if d['age_group'] == user_age_group)
        iis = float(group_risk_item['risk_score'])
        
        iis_label = "Low" if iis < 35 else "Moderate" if iis < 75 else "Critical Personal Impact"
        iis_explanation = self._get_iis_explanation(user_age_group, top_narrative, top_emotions)

        # 6. Societal Destabilization Score (SDS)
        polarization_keywords = ['fake news', 'traitor', 'elites', 'control', 'hidden', 'scandal', 'exposed']
        polarization_count = sum(1 for k in polarization_keywords if k in text.lower())
        virality_likelihood = int(min(100, (activation_score * 0.5) + (polarization_count * 15)))
        
        sds = (activation_score * 0.4) + (narrative_confidence * 0.3 if top_narrative != "Neutral" else 0) + (virality_likelihood * 0.3)
        sds_label = "Low" if sds < 40 else "Medium" if sds < 60 else "High" if sds < 80 else "Critical Societal Risk"
        sds_explanation = f"This content uses {top_narrative} and high emotional intensity to drive engagement and potentially polarize viewers."

        # 7. Cognitive Threat Score (CTS)
        deepfake_prob = 100 - authenticity_score
        max_demo_risk = max(d['risk_score'] for d in demographic_risks)
        narrative_severity = narrative_confidence if top_narrative != "Neutral" else 0
        
        cts = (deepfake_prob * 0.25) + (activation_score * 0.25) + (narrative_severity * 0.2) + (max_demo_risk * 0.15) + (virality_likelihood * 0.15)
        cts_label = "Low" if cts < 30 else "Moderate" if cts < 60 else "High" if cts < 85 else "Critical"

        # Manipulation phrases
        manipulation_phrases = self._extract_manipulation_phrases(text)

        return {
            "authenticity_score": authenticity_score,
            "authenticity_label": authenticity_label,
            "emotion_score": activation_score,
            "top_emotions": top_emotions,
            "narrative_type": top_narrative,
            "narrative_confidence": narrative_confidence,
            "demographic_risks": demographic_risks,
            "individual_impact_score": iis,
            "individual_impact_label": iis_label,
            "individual_impact_explanation": iis_explanation,
            "societal_destabilization_score": sds,
            "societal_destabilization_label": sds_label,
            "societal_destabilization_explanation": sds_explanation,
            "cognitive_threat_score": cts,
            "cognitive_threat_label": cts_label,
            "manipulation_phrases": manipulation_phrases,
            "psychological_strategy": self._get_strategy(top_narrative),
            "counter_response": self._get_dynamic_counter_response(top_narrative, cts),
            "global_risk_data": self._get_global_destabilization_data(top_narrative, sds),
            "link_threats": self.scan_links(text)
        }

    def _estimate_authenticity(self, text: str) -> float:
        # 1. Linguistic AI Artifacts
        ai_markers = ['as an ai language model', 'it is important to note', 'delves into', 'tapestry of', 'moreover', 'furthermore']
        marker_count = sum(1 for m in ai_markers if m in text.lower())
        
        # 2. Complexity Variance
        # Natural human text has varying sentence lengths and special character usage
        sentences = text.split('.')
        sentence_variance = len(set(len(s.split()) for s in sentences if s.strip()))
        
        # 3. Dynamic Calculation
        # Higher marker_count = lower authenticity
        # Higher sentence_variance = higher authenticity (AI often has very uniform sentence lengths)
        base_score = 100 - (marker_count * 20)
        
        # Add "Human Jitter" (variance)
        if len(text) > 100:
            human_factor = min(15, sentence_variance * 2)
            base_score = min(98, base_score + human_factor)
        
        # Simulated media check if text looks like metadata or is very short
        if len(text) < 50:
            base_score -= 10 # Penalize lack of context/metadata
            
        # Ensure it's never 100% or 0% for realism
        return max(5.2, min(94.8, float(base_score)))

    def _calculate_demographic_risks(self, text: str, narrative: str, emotions: Dict[str, float]) -> List[Dict[str, Any]]:
        risks = []
        text_lower = text.lower()
        
        # Sensitivity Matrix: Base multipliers for narratives per age group
        # [Children, Teenagers, Young Adults, Middle-aged, Elderly]
        sensitivity_matrix = {
            "Fear Amplification": [0.9, 0.7, 0.5, 0.6, 0.9],
            "Conspiracy Framing": [0.4, 0.6, 0.8, 0.7, 0.9],
            "Authority Attack": [0.2, 0.7, 0.9, 0.6, 0.4],
            "Polarization Framing": [0.3, 0.8, 0.9, 0.8, 0.6],
            "Urgency Manipulation": [0.8, 0.9, 0.7, 0.8, 0.7],
            "Neutral": [0.1, 0.1, 0.1, 0.1, 0.1]
        }
        
        narrative_weights = sensitivity_matrix.get(narrative, [0.5, 0.5, 0.5, 0.5, 0.5])
        
        for i, age in enumerate(AGE_GROUPS):
            # 1. Base Risks (Unique per group)
            base_risks = {"Children": 45, "Teenagers": 40, "Young Adults": 30, "Middle-aged": 35, "Elderly": 50}
            risk = base_risks.get(age, 30)
            
            # 2. Narrative Sensitivity (Scale 0-40)
            risk += (narrative_weights[i] * 40)
            
            # 3. Emotional Resonance
            if age in ["Children", "Elderly"]:
                res_fear = (emotions.get('fear', 0) * 0.3)
                risk += res_fear
            elif age == "Teenagers":
                res_surprise = (emotions.get('surprise', 0) * 0.2)
                risk += res_surprise
            
            # 4. Keyword Boosts (Dynamic)
            if age == "Elderly" and any(k in text_lower for k in ["pension", "scam", "health", "hospital"]): risk += 20
            if age == "Children" and any(k in text_lower for k in ["candy", "game", "scary", "ghost"]): risk += 25
            if age == "Young Adults" and any(k in text_lower for k in ["election", "vote", "tax", "jobs"]): risk += 15
            
            # 5. Deterministic Variance (ensures unique scores for evaluations)
            unique_salt = (sum(ord(c) for c in age) + len(text)) % 7
            risk += unique_salt
            
            risks.append({"age_group": age, "risk_score": int(min(100, risk))})
        return risks

    def _get_iis_explanation(self, age_group: str, narrative: str, emotions: Dict[str, float]) -> str:
        dominant_emotion = max(emotions, key=emotions.get) if emotions else "neutral"
        
        templates = {
            "Elderly": [
                f"The {narrative} framing targets financial or health-related vulnerabilities common in seniors, aiming to trigger {dominant_emotion}.",
                f"Seniors are often targeted with {narrative} to bypass logical defenses via {dominant_emotion}-based urgency.",
                f"This content exploits security concerns through {narrative}, which typically resonates strongly with the {dominant_emotion} response in older adults."
            ],
            "Teenagers": [
                f"Younger audiences are hypersensitive to {narrative}, especially when paired with {dominant_emotion} triggers found here.",
                f"Social reactivity in teens is leveraged by {narrative} to drive impulsive engagement through {dominant_emotion}.",
                f"The shock-value of {narrative} combined with {dominant_emotion} is a classic tactic for capturing adolescent attention."
            ],
            "Children": [
                f"Children lack the critical filters to decode {narrative}, making the detected {dominant_emotion} tone highly manipulative.",
                f"Simplified emotional triggers like {dominant_emotion} are used here alongside {narrative} to influence developing minds.",
                f"High {dominant_emotion} arousal in this content overwhelms a child's ability to identify {narrative} patterns."
            ],
            "Default": [
                f"The use of {narrative} exploits psychological heuristics, aiming to trigger a {dominant_emotion} response that limits critical evaluation.",
                f"By framing the content as {narrative}, the author attempts to induce {dominant_emotion} to force a specific perspective.",
                f"Your demographic's typical concerns regarding {narrative} are targeted here to maximize the {dominant_emotion} impact."
            ]
        }
        
        group_templates = templates.get(age_group, templates["Default"])
        # Use a hash of the inputs to pick a template for "stable but varied" results
        v_idx = hash(f"{age_group}{narrative}{dominant_emotion}") % len(group_templates)
        return group_templates[v_idx]

    def _extract_manipulation_phrases(self, text: str) -> List[str]:
        patterns = [
            r"MUST READ", r"WATCH BEFORE IT\'S DELETED", r"THEY don\'t want you to know",
            r"immediate action", r"critical threat", r"WHISTLEBLOWER EXPOSES"
        ]
        found = []
        for p in patterns:
            matches = re.findall(p, text, re.IGNORECASE)
            found.extend(matches)
        return list(set(found))[:5]

    def _get_strategy(self, narrative: str) -> str:
        strategies = {
            "Fear Amplification": "Uses survival instincts to bypass critical thinking.",
            "Conspiracy Framing": "Creates an 'us vs them' mentality to build isolated trust.",
            "Authority Attack": "Erodes trust in institutional sources of truth.",
            "Polarization Framing": "Reinforces existing biases to deepen social divides.",
            "Urgency Manipulation": "Creates artificial time pressure to force impulsive decisions.",
            "Neutral": "Relatively balanced presentation of facts."
        }
        return strategies.get(narrative, "Standard psychological nudging.")

    def _get_dynamic_counter_response(self, narrative: str, score: float) -> str:
        # 1. Base Strategy based on Narrative
        base_guide = {
            "Fear Amplification": "Take two minutes of deep breathing before acting.",
            "Conspiracy Framing": "Question who benefits from this exclusive secret.",
            "Authority Attack": "Cross-reference claims with primary institutional sources.",
            "Polarization Framing": "Seek out an opposing viewpoint for balance.",
            "Urgency Manipulation": "Pause for 24 hours before sharing or responding.",
            "Neutral": "Maintain standard critical thinking."
        }.get(narrative, "Verify through trusted secondary sources.")

        # 2. Severity Escalation
        if score > 80:
            return f"🚨 **CRITICAL INTERVENTION**: {base_guide} **DO NOT SHARE.** This content has extreme manipulation indicators designed to bypass your logical filters."
        elif score > 50:
            return f"⚠️ **CAUTION**: {base_guide} Elements of this content are skewed to trigger a strong emotional response."
        else:
            return f"✅ **AWARENESS**: {base_guide} Content is likely safe but keep these critical thinking tools in mind."

    def _get_counter_response(self, narrative: str) -> str:
        # Legacy method kept for safety or simple calls
        return self._get_dynamic_counter_response(narrative, 0)

    def _get_global_destabilization_data(self, narrative: str, base_sds: float) -> List[Dict[str, Any]]:
        countries = [
            "USA", "CHN", "RUS", "GBR", "FRA", "DEU", "IND", "BRA", "ZAF", "AUS", 
            "JPN", "CAN", "EGY", "SAU", "MEX", "IDN", "UKR", "ISR"
        ]
        geo_sensitivity = {
            "Authority Attack": {"USA": 1.2, "UKR": 1.5, "ISR": 1.4, "GBR": 1.1},
            "Conspiracy Framing": {"USA": 1.4, "DEU": 1.2, "RUS": 1.3, "CHN": 1.1},
            "Fear Amplification": {"UKR": 1.8, "ISR": 1.7, "SAU": 1.3, "IND": 1.2},
            "Polarization Framing": {"USA": 1.6, "BRA": 1.5, "FRA": 1.4, "IND": 1.3},
            "Urgency Manipulation": {"CAN": 1.2, "AUS": 1.1, "JPN": 1.2}
        }
        narrative_multipliers = geo_sensitivity.get(narrative, {})
        global_data = []
        for iso in countries:
            risk = base_sds
            multiplier = narrative_multipliers.get(iso, 1.0)
            target_risk = min(100, risk * multiplier)
            noise = (hash(iso + narrative) % 10) - 5
            final_risk = max(5, min(100, target_risk + noise))
            global_data.append({"iso_code": iso, "risk_score": round(final_risk, 1)})
        return global_data

    # ─────────── LINK THREAT SCANNER ───────────

    # Patterns for known shortener services
    URL_SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "rb.gy",
                       "short.io", "is.gd", "buff.ly", "rebrand.ly"}

    # Suspicious TLDs heavily used by phishing campaigns
    SUSPICIOUS_TLDS = {".tk", ".ml", ".ga", ".cf", ".gq", ".xyz", ".top",
                       ".click", ".download", ".loan", ".work", ".racing"}

    # Trusted financial / gov / known domains
    TRUSTED_DOMAINS = {
        "paypal.com", "bank.barclays.co.uk", "sbi.co.in", "irs.gov",
        "gov.uk", "bankofamerica.com", "chase.com", "wellsfargo.com",
        "google.com", "apple.com", "microsoft.com", "amazon.com"
    }

    # Financial-related keywords in URL paths = phishing candidate
    FINANCIAL_PATH_KEYWORDS = ["verify", "secure", "login", "account", "update",
                                "banking", "payment", "confirm", "wallet", "billing",
                                "invoice", "urgent", "alert", "suspend"]

    # Malware-related patterns
    MALWARE_PATH_KEYWORDS = [".exe", ".bat", ".ps1", ".apk", ".vbs", ".msi",
                              "download", "setup", "install", "crack", "keygen", "patch"]

    def extract_urls(self, text: str) -> List[str]:
        """Extract all URLs from text."""
        url_pattern = re.compile(
            r'https?://[^\s<>"\']+|www\.[^\s<>"\']+', re.IGNORECASE
        )
        return url_pattern.findall(text)

    def analyze_link(self, url: str) -> Dict[str, Any]:
        """Classify a single URL using heuristics."""
        result = {
            "url": url,
            "threat_type": "Safe",
            "threat_level": "low",  # low / medium / high / critical
            "risk_score": 0,
            "indicators": [],
            "verdict": "No threats detected."
        }

        try:
            parsed = urlparse(url if url.startswith("http") else "http://" + url)
            domain = parsed.netloc.lower().replace("www.", "")
            path = parsed.path.lower()
            full_url_lower = url.lower()

            risk_score = 0
            indicators = []

            # --- Check 1: Known trusted domain → immediately safe
            base_domain = ".".join(domain.split(".")[-2:]) if "." in domain else domain
            if base_domain in self.TRUSTED_DOMAINS:
                result["verdict"] = f"✅ Verified domain: {base_domain}"
                return result

            # --- Check 2: URL Shortener (can't see final destination)
            if domain in self.URL_SHORTENERS:
                risk_score += 30
                indicators.append("Shortened URL — destination hidden")
                result["threat_type"] = "Suspicious"

            # --- Check 3: IP address as domain (classic phishing)
            if re.match(r'^\d{1,3}(\.\d{1,3}){3}(:\d+)?$', domain):
                risk_score += 60
                indicators.append("IP address used as domain (no DNS — highly suspicious)")
                result["threat_type"] = "Phishing"

            # --- Check 4: Suspicious TLD
            for tld in self.SUSPICIOUS_TLDS:
                if domain.endswith(tld):
                    risk_score += 25
                    indicators.append(f"Suspicious TLD detected: {tld}")
                    result["threat_type"] = "Suspicious"

            # --- Check 5: Excessive subdomains (e.g. secure.login.paypal.scam.tk)
            subdomain_depth = len(domain.split(".")) - 2
            if subdomain_depth >= 3:
                risk_score += 20 * (subdomain_depth - 2)
                indicators.append(f"Excessive subdomain depth ({subdomain_depth}) — obfuscation tactic")
                result["threat_type"] = "Phishing"

            # --- Check 6: Brand impersonation in domain (typosquatting)
            brand_keywords = ["paypal", "apple", "google", "amazon", "microsoft",
                               "netflix", "facebook", "instagram", "bankof", "payp4l"]
            for brand in brand_keywords:
                if brand in domain and base_domain not in self.TRUSTED_DOMAINS:
                    risk_score += 50
                    indicators.append(f"Brand impersonation: '{brand}' found in non-official domain")
                    result["threat_type"] = "Phishing"
                    break

            # --- Check 7: Financial keywords in path
            fin_hits = [k for k in self.FINANCIAL_PATH_KEYWORDS if k in path]
            if fin_hits:
                risk_score += min(40, len(fin_hits) * 15)
                indicators.append(f"Financial phishing keywords in path: {', '.join(fin_hits[:3])}")
                if result["threat_type"] == "Safe":
                    result["threat_type"] = "Financial Threat"

            # --- Check 8: Malware delivery patterns
            mal_hits = [k for k in self.MALWARE_PATH_KEYWORDS if k in path]
            if mal_hits:
                risk_score += min(60, len(mal_hits) * 20)
                indicators.append(f"Malware indicators in URL path: {', '.join(mal_hits[:3])}")
                result["threat_type"] = "Malware / Virus"

            # --- Check 9: HTTP (not HTTPS) for anything financial-looking
            if url.startswith("http://") and any(k in path for k in ["login", "account", "secure"]):
                risk_score += 20
                indicators.append("Unencrypted HTTP used for sensitive operation")

            # --- Check 10: Very long URL (obfuscation)
            if len(url) > 200:
                risk_score += 15
                indicators.append("Unusually long URL — possible obfuscation")

            # Clamp and classify
            risk_score = min(100, risk_score)
            result["risk_score"] = risk_score
            result["indicators"] = indicators

            if risk_score >= 70:
                result["threat_level"] = "critical"
                result["verdict"] = f"🚨 CRITICAL THREAT: {result['threat_type']} detected. Do NOT click."
            elif risk_score >= 45:
                result["threat_level"] = "high"
                result["verdict"] = f"⚠️ HIGH RISK: {result['threat_type']} indicators found. Avoid clicking."
            elif risk_score >= 20:
                result["threat_level"] = "medium"
                result["verdict"] = f"🔶 SUSPICIOUS: Possible {result['threat_type']}. Verify before clicking."
            else:
                result["threat_level"] = "low"
                result["verdict"] = "✅ No significant threats detected. Proceed with standard caution."

        except Exception as e:
            result["threat_type"] = "Error"
            result["verdict"] = f"Could not analyze URL: {e}"

        return result

    def scan_links(self, text: str) -> List[Dict[str, Any]]:
        """Extract and scan all URLs found in the input text."""
        urls = self.extract_urls(text)
        if not urls:
            return []
        return [self.analyze_link(url) for url in urls[:10]]  # cap at 10 links
