from pydantic import BaseModel
from typing import List, Dict, Optional, Any

class AnalysisRequest(BaseModel):
    text: Optional[str] = None
    media_path: Optional[str] = None
    user_age_group: str

class DemographicRisk(BaseModel):
    age_group: str
    risk_score: float

class GlobalRiskData(BaseModel):
    iso_code: str
    risk_score: float

class LinkThreatData(BaseModel):
    url: str
    threat_type: str
    threat_level: str
    risk_score: float
    indicators: List[str]
    verdict: str

class AnalysisResponse(BaseModel):
    authenticity_score: float
    authenticity_label: str
    emotion_score: float
    top_emotions: Dict[str, float]
    narrative_type: str
    narrative_confidence: float
    demographic_risks: List[DemographicRisk]
    individual_impact_score: float
    individual_impact_label: str
    individual_impact_explanation: str
    societal_destabilization_score: float
    societal_destabilization_label: str
    societal_destabilization_explanation: str
    cognitive_threat_score: float
    cognitive_threat_label: str
    manipulation_phrases: List[str]
    psychological_strategy: str
    counter_response: str
    global_risk_data: List[GlobalRiskData]
    link_threats: List[LinkThreatData]
