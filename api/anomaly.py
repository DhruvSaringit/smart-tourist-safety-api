"""
Anomaly Detection API Endpoint
Rule-based behavior monitoring for tourist safety
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
import numpy as np

router = APIRouter()

class AnomalyDetectionRequest(BaseModel):
    """Request model for anomaly detection"""
    tourist_id: str
    current_location: List[float] = Field(..., min_items=2, max_items=2) 
    planned_route: Optional[List[List[float]]] = None  
    signal_strength: float = Field(..., ge=0, le=100)  
    last_movement_time: str  
    current_time: str  
    panic_button_presses: int = Field(..., ge=0)
    battery_level: float = Field(..., ge=0, le=100)
    speed: float = Field(..., ge=0)  
    area_crime_index: float = Field(..., ge=0, le=10)
    terrain_risk: str = Field(..., pattern="^(flat|forested|hilly|landslide_prone)$")
    weather: str = Field(..., pattern="^(clear|fog|heavy_rain|storm)$")
    restricted_zones: Optional[List[Dict[str, Any]]] = None  

class AnomalyResponse(BaseModel):
    """Response model for anomaly detection"""
    tourist_id: str
    anomalies: List[Dict[str, Any]]
    timestamp: str

class AnomalyDetector:
    """Rule-based anomaly detector for tourist behavior monitoring"""
    
    def __init__(self):
        self.restricted_zones = [
            {
                "name": "Indo-China Border",
                "type": "border",
                "center": [28.0, 88.0],
                "radius_km": 50,
                "severity": "high"
            },
            {
                "name": "Indo-Myanmar Border",
                "type": "border", 
                "center": [24.0, 94.0],
                "radius_km": 30,
                "severity": "high"
            },
            {
                "name": "Indo-Bangladesh Border",
                "type": "border",
                "center": [24.0, 91.0],
                "radius_km": 20,
                "severity": "medium"
            }
        ]
        
      
        self.landslide_zones = [
            {"name": "Cherrapunji", "center": [25.270, 91.727], "radius_km": 15},
            {"name": "Tawang", "center": [27.585, 91.865], "radius_km": 20},
            {"name": "Gangtok", "center": [27.339, 88.602], "radius_km": 25},
            {"name": "Aizawl", "center": [23.727, 92.717], "radius_km": 20}
        ]
    
    def calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points in kilometers"""
        R = 6371  
        
        lat1_rad = np.radians(lat1)
        lon1_rad = np.radians(lon1)
        lat2_rad = np.radians(lat2)
        lon2_rad = np.radians(lon2)
        
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = np.sin(dlat/2)**2 + np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon/2)**2
        c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1-a))
        
        return R * c
    
    def detect_weak_signal(self, signal_strength: float) -> Optional[Dict[str, Any]]:
        """Detect weak signal strength"""
        if signal_strength < 30:  
            severity = "high" if signal_strength < 15 else "medium"
            return {
                "anomaly_type": "weak_signal",
                "severity_level": severity,
                "recommendation": "Alert nearest base station",
                "details": f"Signal strength {signal_strength}%"
            }
        return None
    
    def detect_low_battery(self, battery_level: float) -> Optional[Dict[str, Any]]:
        """Detect low battery level"""
        if battery_level < 20:  
            severity = "high" if battery_level < 10 else "medium"
            return {
                "anomaly_type": "low_battery",
                "severity_level": severity,
                "recommendation": "Advise charging",
                "details": f"Battery at {battery_level}%"
            }
        return None
    
    def detect_prolonged_inactivity(self, last_movement: str, current_time: str, 
                                  area_crime_index: float, terrain_risk: str) -> Optional[Dict[str, Any]]:
        """Detect prolonged inactivity in risky areas"""
        try:
            last_time = datetime.fromisoformat(last_movement.replace('Z', '+00:00'))
            current_time_dt = datetime.fromisoformat(current_time.replace('Z', '+00:00'))
            inactivity_minutes = (current_time_dt - last_time).total_seconds() / 60
            
            
            if terrain_risk in ["landslide_prone", "hilly"] and area_crime_index > 5:
                threshold = 15  
            elif area_crime_index > 5 or terrain_risk in ["landslide_prone", "hilly"]:
                threshold = 20  
            else:
                threshold = 30  
            
            if inactivity_minutes > threshold:
                severity = "high" if inactivity_minutes > threshold * 1.5 else "medium"
                return {
                    "anomaly_type": "prolonged_inactivity",
                    "severity_level": severity,
                    "recommendation": "Check tourist status, send ping",
                    "details": f"No movement for {inactivity_minutes:.0f} minutes"
                }
        except Exception as e:
            print(f"Error in inactivity detection: {e}")
        
        return None
    
    def detect_route_deviation(self, current_location: List[float], planned_route: List[List[float]]) -> Optional[Dict[str, Any]]:
        """Detect significant deviation from planned route"""
        if not planned_route or len(planned_route) < 2:
            return None
        
        current_lat, current_lon = current_location
        
        min_distance = float('inf')
        closest_waypoint = None
        
        for waypoint in planned_route:
            if len(waypoint) >= 2:
                distance = self.calculate_distance(current_lat, current_lon, waypoint[0], waypoint[1])
                if distance < min_distance:
                    min_distance = distance
                    closest_waypoint = waypoint
        
        # Check for significant deviation
        deviation_threshold = 2.0  # 2km threshold
        if min_distance > deviation_threshold:
            severity = "high" if min_distance > deviation_threshold * 2 else "medium"
            return {
                "anomaly_type": "route_deviation",
                "severity_level": severity,
                "description": f"Deviated {min_distance:.1f}km from planned route",
                "confidence": 0.7,
                "details": {
                    "deviation_km": min_distance,
                    "threshold_km": deviation_threshold,
                    "closest_waypoint": closest_waypoint
                },
                "recommendations": [
                    "Verify current location",
                    "Check if deviation is intentional",
                    "Provide navigation assistance"
                ]
            }
        
        return None
    
    def detect_panic_trigger(self, panic_presses: int, current_location: List[float]) -> Optional[Dict[str, Any]]:
        """Detect panic button presses indicating distress"""
        if panic_presses >= 1: 
            severity = "high" if panic_presses >= 2 else "high"  
            return {
                "anomaly_type": "panic_trigger",
                "severity_level": severity,
                "recommendation": "Dispatch emergency response",
                "details": f"{panic_presses} panic button press(es)"
            }
        return None
    
    def point_in_polygon(self, point: List[float], polygon: List[List[float]]) -> bool:
        """Check if a point is inside a polygon using ray casting algorithm"""
        x, y = point[1], point[0]  
        n = len(polygon)
        inside = False
        
        p1x, p1y = polygon[0][1], polygon[0][0]
        for i in range(1, n + 1):
            p2x, p2y = polygon[i % n][1], polygon[i % n][0]
            if y > min(p1y, p2y):
                if y <= max(p1y, p2y):
                    if x <= max(p1x, p2x):
                        if p1y != p2y:
                            xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                        if p1x == p2x or x <= xinters:
                            inside = not inside
            p1x, p1y = p2x, p2y
        return inside
    
    def detect_restricted_zone_violation(self, current_location: List[float], restricted_zones: List[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """Detect entry into restricted or high-risk zones"""
        current_lat, current_lon = current_location
        
        if restricted_zones:
            for zone in restricted_zones:
                if zone.get("type") == "Polygon" and "coordinates" in zone:
                   
                    coords = zone["coordinates"]
                    if isinstance(coords[0][0], list):  
                        coords = coords[0]
                    
                    if self.point_in_polygon(current_location, coords):
                        return {
                            "anomaly_type": "restricted_zone_violation",
                            "severity_level": "high",
                            "recommendation": "Immediate evacuation required",
                            "details": "Entered restricted zone area"
                        }
        
      
        zones_to_check = self.restricted_zones.copy()
        for zone in zones_to_check:
            if "center" in zone and "radius_km" in zone:
                zone_lat, zone_lon = zone["center"]
                distance = self.calculate_distance(current_lat, current_lon, zone_lat, zone_lon)
                
                if distance <= zone["radius_km"]:
                    return {
                        "anomaly_type": "restricted_zone_violation",
                        "severity_level": zone.get("severity", "high"),
                        "recommendation": "Immediate evacuation required",
                        "details": f"Entered restricted zone: {zone.get('name', 'Unknown')}"
                    }
        
      
        for zone in self.landslide_zones:
            distance = self.calculate_distance(current_lat, current_lon, zone["center"][0], zone["center"][1])
            if distance <= zone["radius_km"]:
                return {
                    "anomaly_type": "landslide_risk_zone",
                    "severity_level": "medium",
                    "recommendation": "Exercise extreme caution",
                    "details": f"Entered landslide-prone area: {zone['name']}"
                }
        
        return None
    
    def detect_movement_anomaly(self, speed: float, terrain_risk: str, weather: str) -> Optional[Dict[str, Any]]:
        """Detect abnormal movement patterns (too fast or too slow)"""
      
        if terrain_risk in ["hilly", "landslide_prone"]:
            max_safe_speed = 30  
        elif terrain_risk == "forested":
            max_safe_speed = 40  
        else:
            max_safe_speed = 60 
        
    
        if weather in ["heavy_rain", "storm"]:
            max_safe_speed *= 0.7
        elif weather == "fog":
            max_safe_speed *= 0.8
        
        if speed > max_safe_speed:
            severity = "high" if speed > max_safe_speed * 1.5 else "medium"
            return {
                "anomaly_type": "excessive_speed",
                "severity_level": severity,
                "recommendation": "Reduce speed immediately",
                "details": f"Speed {speed:.1f} km/h exceeds safe limit for conditions"
            }
      
        if speed < 2 and weather in ["heavy_rain", "storm"] and terrain_risk in ["hilly", "landslide_prone"]:
            return {
                "anomaly_type": "movement_anomaly",
                "severity_level": "medium",
                "recommendation": "Check if tourist is stuck or needs assistance",
                "details": f"Very slow movement ({speed:.1f} km/h) in hazardous conditions"
            }
        
        return None
    
    def detect_weather_terrain_risk(self, terrain_risk: str, weather: str) -> Optional[Dict[str, Any]]:
        """Detect combined weather and terrain risk"""
        if terrain_risk == "landslide_prone" and weather in ["heavy_rain", "storm"]:
            return {
                "anomaly_type": "risky_terrain_weather",
                "severity_level": "high",
                "recommendation": "Evacuate to safe zone",
                "details": "Landslide-prone area with heavy rain"
            }
        elif terrain_risk in ["hilly", "landslide_prone"] and weather in ["heavy_rain", "storm"]:
            return {
                "anomaly_type": "risky_terrain_weather",
                "severity_level": "medium",
                "recommendation": "Exercise extreme caution",
                "details": f"{terrain_risk} terrain with {weather}"
            }
        return None
    
    def detect_anomalies(self, request: AnomalyDetectionRequest) -> AnomalyResponse:
        """Detect all types of anomalies for a tourist"""
        anomalies = []
        
      
        weak_signal_anomaly = self.detect_weak_signal(request.signal_strength)
        if weak_signal_anomaly:
            anomalies.append(weak_signal_anomaly)

        low_battery_anomaly = self.detect_low_battery(request.battery_level)
        if low_battery_anomaly:
            anomalies.append(low_battery_anomaly)
        
      
        inactivity_anomaly = self.detect_prolonged_inactivity(
            request.last_movement_time, request.current_time,
            request.area_crime_index, request.terrain_risk
        )
        if inactivity_anomaly:
            anomalies.append(inactivity_anomaly)
     
        panic_anomaly = self.detect_panic_trigger(request.panic_button_presses, request.current_location)
        if panic_anomaly:
            anomalies.append(panic_anomaly)
     
        restricted_zone_anomaly = self.detect_restricted_zone_violation(request.current_location, request.restricted_zones)
        if restricted_zone_anomaly:
            anomalies.append(restricted_zone_anomaly)
    
        weather_terrain_anomaly = self.detect_weather_terrain_risk(request.terrain_risk, request.weather)
        if weather_terrain_anomaly:
            anomalies.append(weather_terrain_anomaly)
  
        movement_anomaly = self.detect_movement_anomaly(request.speed, request.terrain_risk, request.weather)
        if movement_anomaly:
            anomalies.append(movement_anomaly)
        
       
        if request.planned_route:
            deviation_anomaly = self.detect_route_deviation(request.current_location, request.planned_route)
            if deviation_anomaly:
                anomalies.append(deviation_anomaly)
        
        return AnomalyResponse(
            tourist_id=request.tourist_id,
            anomalies=anomalies,
            timestamp=request.current_time
        )


detector = AnomalyDetector()

@router.post("/detect-anomalies", response_model=AnomalyResponse)
async def detect_anomalies(request: AnomalyDetectionRequest):
    """
    Detect anomalies in tourist behavior and location
    
    Returns list of detected anomalies with severity levels and recommendations
    """
    try:
        result = detector.detect_anomalies(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error detecting anomalies: {str(e)}")

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "detector_initialized": True,
        "timestamp": datetime.now().isoformat()
    }
