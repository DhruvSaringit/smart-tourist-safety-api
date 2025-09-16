"""
Tourist Safety Score API Endpoint
Hybrid (70% rule-based, 30% ML) risk score calculation
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import numpy as np
import pandas as pd
import joblib
import pickle
import os
from datetime import datetime

router = APIRouter()

class TouristSafetyRequest(BaseModel):
    """Request model for safety score calculation"""
    tourist_id: str
    age: int = Field(..., ge=18, le=80)
    group_size: int = Field(..., ge=1, le=10)
    with_kids: bool = False
    gender: str = Field(..., pattern="^[MF]$")
    health_flag: bool = False
    current_location: List[float] = Field(..., min_items=2, max_items=2)  # [lat, lon]
    time_of_day: str = Field(..., pattern="^(day|night)$")
    weather: str = Field(..., pattern="^(clear|fog|heavy_rain|storm)$")
    area_crime_index: float = Field(..., ge=0, le=10)
    past_incidents: int = Field(..., ge=0)
    terrain_risk: str = Field(..., pattern="^(flat|forested|hilly|landslide_prone)$")
    crowd_density: str = Field(..., pattern="^(low|medium|high)$")
    infrastructure_quality: str = Field(..., pattern="^(good|poor)$")
    battery_level: float = Field(..., ge=0, le=100)
    deviation_km: float = Field(..., ge=0)
    inactivity_minutes: float = Field(..., ge=0)
    signal_loss_minutes: float = Field(..., ge=0)
    speed_pattern: str = Field(..., pattern="^(normal|abnormal)$")

class TouristSafetyResponse(BaseModel):
    """Response model for safety score calculation"""
    tourist_id: str
    safety_score: float
    risk_level: str
    rule_based_score: float
    ml_score: float
    risk_factors: List[str]
    explanation: Dict[str, str]
    timestamp: str

class SafetyScorer:
    """Safety score calculator with hybrid approach"""
    
    def __init__(self, model_path="models/"):
        self.model_path = model_path
        self.model = None
        self.label_encoders = {}
        self.feature_columns = []
        self.load_model()
    
    def load_model(self):
        """Load the trained model and encoders"""
        try:
           
            model_file = os.path.join(self.model_path, "safety_model.pkl")
            self.model = joblib.load(model_file)
            
           
            encoders_file = os.path.join(self.model_path, "label_encoders.pkl")
            with open(encoders_file, 'rb') as f:
                self.label_encoders = pickle.load(f)
            
            
            features_file = os.path.join(self.model_path, "feature_columns.pkl")
            with open(features_file, 'rb') as f:
                self.feature_columns = pickle.load(f)
                
        except Exception as e:
            print(f"Error loading model: {e}")
            self.model = None
    
    def compute_rule_based_score(self, data: TouristSafetyRequest) -> tuple:
        """Compute rule-based safety score (0-100)"""
        score = 0.0
        risk_factors = []
        explanation_parts = []
        rule_details = []  # structured details for later formatting
        
        
        if data.time_of_day == "night":
            score += 10.0
            risk_factors.append("night travel")
            explanation_parts.append("Night travel (10%)")
            rule_details.append({"name": "Night travel", "detail": "night", "penalty": 10.0, "weight": 10.0})
        
        deviation_risk = min(data.deviation_km / 5, 1) * 8
        score += deviation_risk
        if deviation_risk > 0:
            risk_factors.append("deviation")
            explanation_parts.append(f"Deviation {data.deviation_km:.1f}km ({deviation_risk:.1f}%)")
            rule_details.append({"name": "Deviation", "detail": f"{data.deviation_km:.1f} km", "penalty": deviation_risk, "weight": 8.0})
        
        inactivity_risk = min(data.inactivity_minutes / 60, 1) * 5
        score += inactivity_risk
        if inactivity_risk > 0:
            risk_factors.append("inactivity")
            explanation_parts.append(f"Inactivity {data.inactivity_minutes:.0f}min ({inactivity_risk:.1f}%)")
            rule_details.append({"name": "Inactivity", "detail": f"{data.inactivity_minutes:.0f} min", "penalty": inactivity_risk, "weight": 5.0})
        
        if data.speed_pattern == "abnormal":
            score += 3.0
            risk_factors.append("speed anomaly")
            explanation_parts.append("Speed anomaly (3%)")
            rule_details.append({"name": "Speed anomaly", "detail": data.speed_pattern, "penalty": 3.0, "weight": 3.0})
        
        signal_risk = min(data.signal_loss_minutes / 30, 1) * 4
        score += signal_risk
        if signal_risk > 0:
            risk_factors.append("signal loss")
            explanation_parts.append(f"Signal loss {data.signal_loss_minutes:.0f}min ({signal_risk:.1f}%)")
            rule_details.append({"name": "Signal loss", "detail": f"{data.signal_loss_minutes:.0f} min", "penalty": signal_risk, "weight": 4.0})
        
        # Area Sensitivity (40%)
        crime_risk = min(data.area_crime_index / 10, 1) * 8
        score += crime_risk
        if crime_risk > 0:
            risk_factors.append("high crime area")
            explanation_parts.append(f"Crime index {data.area_crime_index:.1f} ({crime_risk:.1f}%)")
            rule_details.append({"name": "Crime index", "detail": f"{data.area_crime_index:.1f}", "penalty": crime_risk, "weight": 8.0})
        
        incident_risk = min(data.past_incidents / 10, 1) * 8
        score += incident_risk
        if incident_risk > 0:
            risk_factors.append("past incidents")
            explanation_parts.append(f"Past incidents {data.past_incidents} ({incident_risk:.1f}%)")
            rule_details.append({"name": "Past incidents", "detail": f"{data.past_incidents}", "penalty": incident_risk, "weight": 8.0})
        
        if data.weather in ["heavy_rain", "storm"]:
            score += 10.0
            risk_factors.append("bad weather")
            explanation_parts.append(f"{data.weather.replace('_', ' ')} (10%)")
            rule_details.append({"name": "Weather", "detail": data.weather.replace('_',' '), "penalty": 10.0, "weight": 10.0})
        elif data.weather == "fog":
            score += 5.0
            risk_factors.append("fog")
            explanation_parts.append("Fog (5%)")
            rule_details.append({"name": "Weather", "detail": "fog", "penalty": 5.0, "weight": 5.0})
        
        terrain_multiplier = {
            "landslide_prone": 1.0,
            "hilly": 1.0,
            "forested": 0.5,
            "flat": 0.2
        }
        terrain_risk = terrain_multiplier.get(data.terrain_risk, 0.5) * 8
        score += terrain_risk
        if terrain_risk > 0:
            risk_factors.append("risky terrain")
            explanation_parts.append(f"{data.terrain_risk.replace('_', ' ')} terrain ({terrain_risk:.1f}%)")
            rule_details.append({"name": "Terrain", "detail": data.terrain_risk.replace('_',' '), "penalty": terrain_risk, "weight": 8.0})
        
        if data.crowd_density == "high":
            score += 3.0
            risk_factors.append("crowded area")
            explanation_parts.append("High crowd density (3%)")
            rule_details.append({"name": "Crowd density", "detail": "high", "penalty": 3.0, "weight": 3.0})
        elif data.crowd_density == "medium":
            score += 1.5
            explanation_parts.append("Medium crowd density (1.5%)")
            rule_details.append({"name": "Crowd density", "detail": "medium", "penalty": 1.5, "weight": 1.5})
        
        if data.infrastructure_quality == "poor":
            score += 3.0
            risk_factors.append("poor infrastructure")
            explanation_parts.append("Poor infrastructure (3%)")
            rule_details.append({"name": "Infrastructure", "detail": "poor", "penalty": 3.0, "weight": 3.0})
        
      
        if data.group_size == 1:
            score += 6.0
            risk_factors.append("solo travel")
            explanation_parts.append("Solo travel (6%)")
            rule_details.append({"name": "Group", "detail": "solo", "penalty": 6.0, "weight": 6.0})
        
        if data.age > 60:
            score += 5.0
            risk_factors.append("elderly")
            explanation_parts.append("Elderly traveler (5%)")
            rule_details.append({"name": "Age", "detail": ">60", "penalty": 5.0, "weight": 5.0})
        elif data.age < 18:
            score += 5.0
            risk_factors.append("young")
            explanation_parts.append("Young traveler (5%)")
            rule_details.append({"name": "Age", "detail": "<18", "penalty": 5.0, "weight": 5.0})
        elif data.age > 50:
            score += 1.5
            explanation_parts.append("Middle-aged traveler (1.5%)")
            rule_details.append({"name": "Age", "detail": ">50", "penalty": 1.5, "weight": 1.5})
        
        if data.with_kids:
            score += 3.0
            risk_factors.append("with kids")
            explanation_parts.append("Traveling with kids (3%)")
            rule_details.append({"name": "With kids", "detail": "yes", "penalty": 3.0, "weight": 3.0})
        
        if data.gender == "F" and data.time_of_day == "night":
            score += 2.1
            risk_factors.append("female night travel")
            explanation_parts.append("Female night travel (2.1%)")
            rule_details.append({"name": "Gender x time", "detail": "female at night", "penalty": 2.1, "weight": 2.1})
        elif data.gender == "F":
            score += 0.9
            explanation_parts.append("Female traveler (0.9%)")
            rule_details.append({"name": "Gender", "detail": "female", "penalty": 0.9, "weight": 0.9})
        
        if data.health_flag:
            score += 3.0
            risk_factors.append("health issues")
            explanation_parts.append("Health issues (3%)")
            rule_details.append({"name": "Health", "detail": "flagged", "penalty": 3.0, "weight": 3.0})
        
      
        if data.battery_level < 10:
            score += 3.0
            risk_factors.append("low battery")
            explanation_parts.append(f"Low battery {data.battery_level:.0f}% (3%)")
            rule_details.append({"name": "Battery", "detail": f"{data.battery_level:.0f}%", "penalty": 3.0, "weight": 3.0})
        elif data.battery_level < 20:
            score += 1.5
            risk_factors.append("low battery")
            explanation_parts.append(f"Low battery {data.battery_level:.0f}% (1.5%)")
            rule_details.append({"name": "Battery", "detail": f"{data.battery_level:.0f}%", "penalty": 1.5, "weight": 1.5})
        
      
        score = min(100.0, max(0.0, score))
        
        explanation = " + ".join(explanation_parts) if explanation_parts else "No significant risk factors"
        
        return score, risk_factors, explanation, rule_details
    
    def compute_ml_score(self, data: TouristSafetyRequest) -> float:
        """Compute ML-based safety score"""
        if self.model is None:
          
            return self.compute_rule_based_score(data)[0]
        
        try:
           
            features = self._prepare_ml_features(data)
            ml_score = self.model.predict([features])[0]
            
            ml_score = min(100.0, max(0.0, ml_score))
            
            return ml_score
            
        except Exception as e:
            print(f"Error in ML prediction: {e}")
            
            return self.compute_rule_based_score(data)[0]
    
    def _prepare_ml_features(self, data: TouristSafetyRequest) -> List[float]:
        """Prepare features for ML model prediction"""
        features = []
        
      
        categorical_mapping = {
            'time_of_day': data.time_of_day,
            'weather': data.weather,
            'terrain_risk': data.terrain_risk,
            'crowd_density': data.crowd_density,
            'infrastructure_quality': data.infrastructure_quality,
            'speed_pattern': data.speed_pattern,
            'gender': data.gender
        }
        
        for col, value in categorical_mapping.items():
            if col in self.label_encoders:
                encoded_value = self.label_encoders[col].transform([value])[0]
                features.append(encoded_value)
        
        numerical_features = [
            data.current_location[0], 
            data.current_location[1],  
            data.area_crime_index,
            data.past_incidents,
            data.battery_level,
            data.deviation_km,
            data.inactivity_minutes,
            data.signal_loss_minutes,
            data.age,
            data.group_size
        ]
        features.extend(numerical_features)
        
      
        boolean_features = [
            int(data.with_kids),
            int(data.health_flag)
        ]
        features.extend(boolean_features)
        
        state_features = [0] * 7  
        state_features[1] = 1  
        features.extend(state_features)
        
        
        derived_features = [
            int(data.group_size == 1),  # is_solo
            int(data.age > 60),  # is_elderly
            int(data.age < 18),  # is_young
            int(data.gender == 'F'),  # is_female
            int(data.time_of_day == 'night'),  # is_night
            int(data.area_crime_index > 5),  # is_high_crime
            int(data.terrain_risk in ['landslide_prone', 'hilly']),  # is_risky_terrain
            int(data.weather in ['heavy_rain', 'storm']),  # is_bad_weather
            int(data.battery_level < 20),  # is_low_battery
            int(data.infrastructure_quality == 'poor')  # is_poor_infrastructure
        ]
        features.extend(derived_features)
        
        return features
    
    def assign_risk_level(self, score: float) -> str:
        """Assign risk level based on safety score mapped to Safe/Medium/High"""
        if score <= 33:
            return "Safe"
        elif score <= 66:
            return "Medium"
        else:
            return "High"
    
    def calculate_safety_score(self, data: TouristSafetyRequest) -> TouristSafetyResponse:
        """Calculate hybrid safety score"""
        
        rule_score, risk_factors, rule_explanation, rule_details = self.compute_rule_based_score(data)
        
        
        ml_score = self.compute_ml_score(data)
        
        
        hybrid_score = 0.7 * rule_score + 0.3 * ml_score
        
       
        risk_level = self.assign_risk_level(hybrid_score)
        
        
        # Build ML contribution message with relation to rule-based score
        ml_risk_text = "High" if ml_score > 66 else "Medium" if ml_score > 33 else "Low"
        rule_risk_text = "High" if rule_score > 66 else "Medium" if rule_score > 33 else "Low"
        if (ml_score - rule_score) > 3:
            adjustment_text = "slightly increases the estimated risk compared to the rules"
        elif (rule_score - ml_score) > 3:
            adjustment_text = "slightly lowers the estimated risk compared to the rules"
        else:
            adjustment_text = "confirms the rule-based assessment"
        ml_contribution = (
            f"ML model predicts {ml_risk_text.lower()} risk and {adjustment_text}, "
            f"based on outcomes of similar trips in historical data."
        )

        # Format rule-based details into requested plain text
        def fmt_num(n: float) -> str:
            return f"{n:.1f}".rstrip('0').rstrip('.')

        rule_based_plain = ", ".join(
            [
                f"{d['name']} ({d['detail']}, -{fmt_num(d['penalty'])}, w={fmt_num(d['weight'])})"
                for d in rule_details
                if d["penalty"] > 0
            ]
        ) or "No penalties applied"

        # Human-readable summary and final reasoning
        level_text = risk_level
        if level_text == "Safe":
            summary = "Tourist is safe. Minor risks present but no major threats."
        elif level_text == "Medium":
            summary = "Tourist faces moderate risk. Some conditions may need attention."
        else:
            summary = "Tourist faces high risk. Immediate caution is advised."

        final_reasoning = (
            "Both methods agree: tourist remains in a safe condition with only minor risks."
            if level_text == "Safe" and abs(ml_score - rule_score) <= 3
            else (
                "ML and rules both indicate moderate risk; monitor and mitigate key factors."
                if level_text == "Medium"
                else "Both methods indicate high risk; take protective actions now."
            )
        )
        
        return TouristSafetyResponse(
            tourist_id=data.tourist_id,
            safety_score=round(hybrid_score, 1),
            risk_level=risk_level,
            rule_based_score=round(rule_score, 1),
            ml_score=round(ml_score, 1),
            risk_factors=risk_factors,
            explanation={
                "summary": summary,
                "rule_based": rule_based_plain,
                "ml_contribution": ml_contribution,
                "final_reasoning": final_reasoning
            },
            timestamp=datetime.now().isoformat()
        )

scorer = SafetyScorer()

@router.post("/safety-score", response_model=TouristSafetyResponse)
async def calculate_safety_score(request: TouristSafetyRequest):
    """
    Calculate hybrid safety score for a tourist
    
    Returns a safety score (0-100) with risk level and explanations
    """
    try:
        result = scorer.calculate_safety_score(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating safety score: {str(e)}")

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": scorer.model is not None,
        "timestamp": datetime.now().isoformat()
    }
