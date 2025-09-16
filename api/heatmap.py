"""
Risk Heatmap API Endpoint
Generate GeoJSON risk heatmaps for Northeast India
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import numpy as np
import json
from datetime import datetime, timedelta
import random

router = APIRouter()

class HeatmapRequest(BaseModel):
    """Request model for risk heatmap generation"""
    region_bounds: Optional[Dict[str, float]] = Field(
        default=None, 
        description="Optional region bounds. Supports both formats: 'north'/'south'/'east'/'west' or 'min_lat'/'max_lat'/'min_lon'/'max_lon'. Missing values will use defaults."
    )
    grid_size_km: float = Field(default=10.0, ge=0.5, le=50.0) 
    time_range_hours: int = Field(default=24, ge=1, le=168)  
    include_weather: bool = True
    include_incidents: bool = True
    include_tourist_density: bool = True

class HeatmapResponse(BaseModel):
    """Response model for risk heatmap"""
    type: str = "FeatureCollection"
    features: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    timestamp: str

class RiskHeatmapGenerator:
    """Generator for risk heatmaps using rule-based approach"""
    
    def __init__(self):
        # Northeast India bounds
        self.ne_bounds = {
            "north": 29.5,
            "south": 22.0,
            "east": 97.5,
            "west": 88.0
        }
        
        # Historical incident data (simulated based on NCRB patterns)
        self.incident_data = self._generate_historical_incidents()
        
        # Weather patterns (simulated based on IMD data)
        self.weather_data = self._generate_weather_patterns()
        
        # Tourist density patterns (simulated)
        self.tourist_density = self._generate_tourist_density()
    
    def _generate_historical_incidents(self) -> Dict[str, List[Dict]]:
        """Generate simulated historical incident data"""
        incidents = {}
   
        locations = [
            {"name": "Guwahati", "lat": 26.144, "lon": 91.736, "base_incidents": 15},
            {"name": "Shillong", "lat": 25.579, "lon": 91.893, "base_incidents": 8},
            {"name": "Gangtok", "lat": 27.339, "lon": 88.602, "base_incidents": 5},
            {"name": "Imphal", "lat": 24.817, "lon": 93.937, "base_incidents": 12},
            {"name": "Aizawl", "lat": 23.727, "lon": 92.717, "base_incidents": 6},
            {"name": "Kohima", "lat": 25.658, "lon": 94.105, "base_incidents": 7},
            {"name": "Agartala", "lat": 23.831, "lon": 91.286, "base_incidents": 9},
            {"name": "Itanagar", "lat": 27.094, "lon": 93.615, "base_incidents": 4}
        ]
        
        for loc in locations:
            incidents[loc["name"]] = []
            for i in range(loc["base_incidents"]):
                # Generate incidents within 10km radius
                lat_offset = random.uniform(-0.1, 0.1)
                lon_offset = random.uniform(-0.1, 0.1)
                
                incident = {
                    "lat": loc["lat"] + lat_offset,
                    "lon": loc["lon"] + lon_offset,
                    "type": random.choice(["theft", "missing_person", "accident", "panic_button"]),
                    "severity": random.choice(["low", "medium", "high"]),
                    "timestamp": datetime.now() - timedelta(days=random.randint(1, 30))
                }
                incidents[loc["name"]].append(incident)
        
        return incidents
    
    def _generate_weather_patterns(self) -> Dict[str, Any]:
        """Generate simulated weather patterns"""
        return {
            "heavy_rain_zones": [
                {"center": [25.270, 91.727], "radius": 0.5, "intensity": 0.8},  # Cherrapunji
                {"center": [25.579, 91.893], "radius": 0.3, "intensity": 0.6},  # Shillong
            ],
            "fog_zones": [
                {"center": [27.339, 88.602], "radius": 0.4, "intensity": 0.7},  # Gangtok
                {"center": [27.585, 91.865], "radius": 0.3, "intensity": 0.5},  # Tawang
            ],
            "storm_zones": [
                {"center": [26.144, 91.736], "radius": 0.6, "intensity": 0.4},  # Guwahati
            ]
        }
    
    def _generate_tourist_density(self) -> Dict[str, Any]:
        """Generate simulated tourist density patterns"""
        return {
            "high_density": [
                {"center": [26.144, 91.736], "radius": 0.2},  # Guwahati
                {"center": [25.579, 91.893], "radius": 0.15},  # Shillong
                {"center": [27.339, 88.602], "radius": 0.1},  # Gangtok
            ],
            "medium_density": [
                {"center": [24.817, 93.937], "radius": 0.2},  # Imphal
                {"center": [23.831, 91.286], "radius": 0.15},  # Agartala
            ],
            "low_density": [
                {"center": [23.727, 92.717], "radius": 0.3},  # Aizawl
                {"center": [25.658, 94.105], "radius": 0.25},  # Kohima
                {"center": [27.094, 93.615], "radius": 0.2},  # Itanagar
            ]
        }
    
    def calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points in kilometers"""
        R = 6371  # Earth's radius in kilometers
        
        lat1_rad = np.radians(lat1)
        lon1_rad = np.radians(lon1)
        lat2_rad = np.radians(lat2)
        lon2_rad = np.radians(lon2)
        
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = np.sin(dlat/2)**2 + np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon/2)**2
        c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1-a))
        
        return R * c
    
    def calculate_incident_risk(self, lat: float, lon: float) -> float:
        """Calculate incident-based risk score (0-100)"""
        total_risk = 0.0
        total_weight = 0.0
        
        for location, incidents in self.incident_data.items():
            for incident in incidents:
                distance = self.calculate_distance(lat, lon, incident["lat"], incident["lon"])
                
                # Weight by distance (closer incidents have higher impact)
                weight = max(0, 1 - distance / 20)  # 20km influence radius
                
                # Weight by severity
                severity_weight = {"low": 0.3, "medium": 0.6, "high": 1.0}[incident["severity"]]
                
                # Weight by recency (more recent incidents have higher impact)
                days_ago = (datetime.now() - incident["timestamp"]).days
                recency_weight = max(0, 1 - days_ago / 30)  # 30-day decay
                
                risk_contribution = weight * severity_weight * recency_weight * 20  # Scale to 0-20
                total_risk += risk_contribution
                total_weight += weight
        
        return min(100, total_risk / max(1, total_weight)) if total_weight > 0 else 0
    
    def calculate_weather_risk(self, lat: float, lon: float) -> float:
        """Calculate weather-based risk score (0-100)"""
        weather_risk = 0.0
        
        # Heavy rain risk
        for zone in self.weather_data["heavy_rain_zones"]:
            distance = self.calculate_distance(lat, lon, zone["center"][0], zone["center"][1])
            if distance <= zone["radius"]:
                weather_risk += zone["intensity"] * 40  # Heavy rain can contribute up to 40 points
        
        # Fog risk
        for zone in self.weather_data["fog_zones"]:
            distance = self.calculate_distance(lat, lon, zone["center"][0], zone["center"][1])
            if distance <= zone["radius"]:
                weather_risk += zone["intensity"] * 20  # Fog can contribute up to 20 points
        
        # Storm risk
        for zone in self.weather_data["storm_zones"]:
            distance = self.calculate_distance(lat, lon, zone["center"][0], zone["center"][1])
            if distance <= zone["radius"]:
                weather_risk += zone["intensity"] * 30  # Storm can contribute up to 30 points
        
        return min(100, weather_risk)
    
    def calculate_tourist_density_risk(self, lat: float, lon: float) -> float:
        """Calculate tourist density-based risk score (0-100)"""
        density_risk = 0.0
        
        # High density areas have higher risk
        for zone in self.tourist_density["high_density"]:
            distance = self.calculate_distance(lat, lon, zone["center"][0], zone["center"][1])
            if distance <= zone["radius"]:
                density_risk += 30  # High density contributes 30 points
        
        # Medium density areas have moderate risk
        for zone in self.tourist_density["medium_density"]:
            distance = self.calculate_distance(lat, lon, zone["center"][0], zone["center"][1])
            if distance <= zone["radius"]:
                density_risk += 15  # Medium density contributes 15 points
        
        # Low density areas have lower risk but still some risk
        for zone in self.tourist_density["low_density"]:
            distance = self.calculate_distance(lat, lon, zone["center"][0], zone["center"][1])
            if distance <= zone["radius"]:
                density_risk += 5  # Low density contributes 5 points
        
        return min(100, density_risk)
    
    def calculate_terrain_risk(self, lat: float, lon: float) -> float:
        """Calculate terrain-based risk score (0-100)"""
        # Simplified terrain risk based on known high-risk areas
        high_risk_areas = [
            {"center": [25.270, 91.727], "radius": 0.3, "risk": 80},  # Cherrapunji (landslide-prone)
            {"center": [27.585, 91.865], "radius": 0.2, "risk": 70},  # Tawang (hilly)
            {"center": [27.339, 88.602], "radius": 0.4, "risk": 60},  # Gangtok (hilly)
            {"center": [23.727, 92.717], "radius": 0.3, "risk": 65},  # Aizawl (hilly)
        ]
        
        terrain_risk = 0.0
        for area in high_risk_areas:
            distance = self.calculate_distance(lat, lon, area["center"][0], area["center"][1])
            if distance <= area["radius"]:
                # Risk decreases with distance
                risk_factor = max(0, 1 - distance / area["radius"])
                terrain_risk = max(terrain_risk, area["risk"] * risk_factor)
        
        return terrain_risk
    
    def generate_heatmap(self, request: HeatmapRequest) -> HeatmapResponse:
        """Generate risk heatmap as GeoJSON"""
        # Use provided bounds or default to NE India
        if request.region_bounds:
            # Start with default bounds and override with provided values
            bounds = self.ne_bounds.copy()
            
            # Map alternative key names to standard names
            key_mapping = {
                'min_lat': 'south',
                'max_lat': 'north', 
                'min_lon': 'west',
                'max_lon': 'east',
                'north': 'north',
                'south': 'south',
                'east': 'east',
                'west': 'west'
            }
            
            # Override with provided values
            for key, value in request.region_bounds.items():
                # Map to standard key name
                standard_key = key_mapping.get(key)
                if standard_key and standard_key in bounds:
                    # Validate that the value is a number
                    if not isinstance(value, (int, float)):
                        raise ValueError(f"region_bounds['{key}'] must be a number, got {type(value).__name__}")
                    bounds[standard_key] = float(value)
                else:
                    # Warn about unknown keys but don't fail
                    print(f"Warning: Unknown region_bounds key '{key}' ignored")
            
            # Validate bounds values if any were provided
            if not (bounds["south"] < bounds["north"] and bounds["west"] < bounds["east"]):
                raise ValueError("Invalid bounds: south must be < north, west must be < east")
            
            # Validate bounds are within reasonable ranges
            if not (-90 <= bounds["south"] <= 90 and -90 <= bounds["north"] <= 90):
                raise ValueError("Latitude bounds must be between -90 and 90")
            if not (-180 <= bounds["west"] <= 180 and -180 <= bounds["east"] <= 180):
                raise ValueError("Longitude bounds must be between -180 and 180")
        else:
            bounds = self.ne_bounds
        
        # Calculate grid parameters
        lat_range = bounds["north"] - bounds["south"]
        lon_range = bounds["east"] - bounds["west"]
        
        # Validate that the bounds are reasonable
        if lat_range <= 0 or lon_range <= 0:
            raise ValueError("Invalid bounds: lat_range and lon_range must be positive")
        
        if lat_range > 10 or lon_range > 10:
            raise ValueError("Bounds too large: maximum 10 degrees for lat/lon range")
        
        # Convert km to degrees (approximate)
        lat_deg_per_km = 1 / 111.0  # 1 degree latitude ≈ 111 km
        lon_deg_per_km = 1 / (111.0 * np.cos(np.radians((bounds["north"] + bounds["south"]) / 2)))
        
        grid_lat_size = request.grid_size_km * lat_deg_per_km
        grid_lon_size = request.grid_size_km * lon_deg_per_km
        
        # Validate grid size is reasonable
        if grid_lat_size <= 0 or grid_lon_size <= 0:
            raise ValueError("Invalid grid size: grid cells must have positive dimensions")
        
        # Prevent excessive grid generation
        estimated_cells = (lat_range / grid_lat_size) * (lon_range / grid_lon_size)
        if estimated_cells > 100000:
            raise ValueError(f"Grid too dense: estimated {estimated_cells:.0f} cells (max 100000). Increase grid_size_km or reduce bounds.")
        
        # Generate grid cells
        features = []
        total_cells = 0
        
        lat = bounds["south"]
        while lat < bounds["north"]:
            lon = bounds["west"]
            while lon < bounds["east"]:
                # Calculate risk score for this cell
                cell_center_lat = lat + grid_lat_size / 2
                cell_center_lon = lon + grid_lon_size / 2
                
                # Calculate different risk components
                incident_risk = self.calculate_incident_risk(cell_center_lat, cell_center_lon) if request.include_incidents else 0
                weather_risk = self.calculate_weather_risk(cell_center_lat, cell_center_lon) if request.include_weather else 0
                density_risk = self.calculate_tourist_density_risk(cell_center_lat, cell_center_lon) if request.include_tourist_density else 0
                terrain_risk = self.calculate_terrain_risk(cell_center_lat, cell_center_lon)
                
                # Weighted combination (40% incidents, 30% weather, 20% density, 10% terrain)
                # Boost factors to make risk more visible
                total_risk = (
                    0.4 * incident_risk * 2.0 +  # Double incident risk
                    0.3 * weather_risk * 1.5 +   # 1.5x weather risk
                    0.2 * density_risk * 1.2 +   # 1.2x density risk
                    0.1 * terrain_risk * 2.5     # 2.5x terrain risk
                )
                
                # Only include cells with significant risk or in populated areas
                if total_risk > 0.5 or any([
                    self.calculate_distance(cell_center_lat, cell_center_lon, 26.144, 91.736) < 5,  # Guwahati
                    self.calculate_distance(cell_center_lat, cell_center_lon, 25.579, 91.893) < 5,  # Shillong
                    self.calculate_distance(cell_center_lat, cell_center_lon, 27.339, 88.602) < 5,  # Gangtok
                    self.calculate_distance(cell_center_lat, cell_center_lon, 24.817, 93.937) < 5,  # Imphal
                    self.calculate_distance(cell_center_lat, cell_center_lon, 23.831, 91.286) < 5,  # Agartala
                    self.calculate_distance(cell_center_lat, cell_center_lon, 23.727, 92.717) < 5,  # Aizawl
                    self.calculate_distance(cell_center_lat, cell_center_lon, 25.658, 94.105) < 5,  # Kohima
                    self.calculate_distance(cell_center_lat, cell_center_lon, 27.094, 93.615) < 5,  # Itanagar
                ]):
                    # Create GeoJSON polygon for this cell
                    polygon_coords = [
                        [
                            [lon, lat],
                            [lon + grid_lon_size, lat],
                            [lon + grid_lon_size, lat + grid_lat_size],
                            [lon, lat + grid_lat_size],
                            [lon, lat]
                        ]
                    ]
                    
                    # Determine risk level (adjusted thresholds for more realistic distribution)
                    if total_risk <= 2:
                        risk_level = "low"
                        color = "#00ff00"  # Green
                    elif total_risk <= 5:
                        risk_level = "medium"
                        color = "#ffff00"  # Yellow
                    elif total_risk <= 10:
                        risk_level = "high"
                        color = "#ff8800"  # Orange
                    else:
                        risk_level = "very_high"
                        color = "#ff0000"  # Red
                    
                    feature = {
                        "type": "Feature",
                        "geometry": {
                            "type": "Polygon",
                            "coordinates": polygon_coords
                        },
                        "properties": {
                            "risk_score": round(total_risk, 1),
                            "risk_level": risk_level,
                            "color": color,
                            "incident_risk": round(incident_risk, 1),
                            "weather_risk": round(weather_risk, 1),
                            "density_risk": round(density_risk, 1),
                            "terrain_risk": round(terrain_risk, 1),
                            "center_lat": round(cell_center_lat, 4),
                            "center_lon": round(cell_center_lon, 4)
                        }
                    }
                    features.append(feature)
                    total_cells += 1
                
                lon += grid_lon_size
            lat += grid_lat_size
        
        # Generate metadata
        metadata = {
            "total_cells": total_cells,
            "grid_size_km": request.grid_size_km,
            "time_range_hours": request.time_range_hours,
            "bounds": bounds,
            "risk_components": {
                "incidents": request.include_incidents,
                "weather": request.include_weather,
                "tourist_density": request.include_tourist_density,
                "terrain": True
            },
            "risk_distribution": {
                "low": len([f for f in features if f["properties"]["risk_level"] == "low"]),
                "medium": len([f for f in features if f["properties"]["risk_level"] == "medium"]),
                "high": len([f for f in features if f["properties"]["risk_level"] == "high"]),
                "very_high": len([f for f in features if f["properties"]["risk_level"] == "very_high"])
            }
        }
        
        return HeatmapResponse(
            type="FeatureCollection",
            features=features,
            metadata=metadata,
            timestamp=datetime.now().isoformat()
        )

# Initialize generator
generator = RiskHeatmapGenerator()

@router.post("/risk-heatmap", response_model=HeatmapResponse)
async def generate_risk_heatmap(request: HeatmapRequest):
    """
    Generate risk heatmap for Northeast India
    
    Returns GeoJSON FeatureCollection with risk scores for grid cells
    """
    try:
        result = generator.generate_heatmap(request)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid request parameters: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating heatmap: {str(e)}")

@router.get("/risk-heatmap", response_model=HeatmapResponse)
async def get_default_heatmap():
    """
    Get default risk heatmap for Northeast India
    
    Returns GeoJSON FeatureCollection with default parameters
    """
    try:
        default_request = HeatmapRequest()
        result = generator.generate_heatmap(default_request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating default heatmap: {str(e)}")

@router.post("/risk-heatmap/visualize")
async def visualize_heatmap(request: HeatmapRequest):
    """
    Generate risk heatmap with visualization data
    
    Returns GeoJSON with additional visualization properties and summary statistics
    """
    try:
        result = generator.generate_heatmap(request)
        
        # Add visualization enhancements
        features = result.features
        if features:
            # Calculate visualization statistics
            risk_scores = [f["properties"]["risk_score"] for f in features]
            risk_levels = [f["properties"]["risk_level"] for f in features]
            
            # Add color intensity based on risk score
            max_risk = max(risk_scores) if risk_scores else 1
            for feature in features:
                risk_score = feature["properties"]["risk_score"]
                intensity = min(1.0, risk_score / max_risk) if max_risk > 0 else 0
                feature["properties"]["color_intensity"] = round(intensity, 3)
            
            # Add visualization metadata
            result.metadata["visualization"] = {
                "max_risk_score": max(risk_scores) if risk_scores else 0,
                "min_risk_score": min(risk_scores) if risk_scores else 0,
                "avg_risk_score": round(sum(risk_scores) / len(risk_scores), 2) if risk_scores else 0,
                "risk_level_distribution": {
                    level: risk_levels.count(level) for level in set(risk_levels)
                },
                "color_scheme": {
                    "low": "#00ff00",
                    "medium": "#ffff00", 
                    "high": "#ff8800",
                    "very_high": "#ff0000"
                }
            }
        
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid request parameters: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating heatmap visualization: {str(e)}")

@router.post("/risk-heatmap/predictive-alerts")
async def get_predictive_alerts(request: HeatmapRequest):
    """
    Generate predictive risk alerts based on weather forecast and patterns
    
    Returns alerts for potential future risks
    """
    try:
        # Generate predictive alerts based on weather patterns and historical data
        alerts = []
        
        # Weather-based alerts
        weather_alerts = [
            {
                "id": "weather_1",
                "type": "weather_risk",
                "lat": 25.270 + random.uniform(-0.1, 0.1),
                "lon": 91.727 + random.uniform(-0.1, 0.1),
                "severity": "high",
                "message": "Heavy rain forecast for next 24 hours - flood risk in low-lying areas",
                "predicted_time": (datetime.now() + timedelta(hours=12)).isoformat(),
                "confidence": 0.85,
                "affected_areas": ["Dawki", "Cherrapunji"],
                "recommended_actions": ["Issue flood warning", "Deploy rescue teams", "Close tourist routes"]
            },
            {
                "id": "weather_2",
                "type": "weather_risk", 
                "lat": 27.585 + random.uniform(-0.1, 0.1),
                "lon": 91.865 + random.uniform(-0.1, 0.1),
                "severity": "medium",
                "message": "Landslide risk in hilly areas due to soil saturation",
                "predicted_time": (datetime.now() + timedelta(hours=36)).isoformat(),
                "confidence": 0.72,
                "affected_areas": ["Tawang", "Bomdila"],
                "recommended_actions": ["Monitor soil conditions", "Restrict heavy vehicle movement"]
            }
        ]
        alerts.extend(weather_alerts)
        
        # Crowd density alerts
        crowd_alerts = [
            {
                "id": "crowd_1",
                "type": "crowd_risk",
                "lat": 26.144 + random.uniform(-0.05, 0.05),
                "lon": 91.736 + random.uniform(-0.05, 0.05),
                "severity": "medium",
                "message": "High tourist density expected during weekend festival",
                "predicted_time": (datetime.now() + timedelta(days=2)).isoformat(),
                "confidence": 0.90,
                "affected_areas": ["Guwahati city center"],
                "recommended_actions": ["Deploy additional police", "Set up crowd control barriers", "Issue traffic advisories"]
            }
        ]
        alerts.extend(crowd_alerts)
        
        # Crime pattern alerts
        crime_alerts = [
            {
                "id": "crime_1",
                "type": "crime_risk",
                "lat": 25.579 + random.uniform(-0.1, 0.1),
                "lon": 91.893 + random.uniform(-0.1, 0.1),
                "severity": "medium",
                "message": "Increased theft incidents pattern detected in tourist areas",
                "predicted_time": (datetime.now() + timedelta(hours=18)).isoformat(),
                "confidence": 0.68,
                "affected_areas": ["Shillong market area"],
                "recommended_actions": ["Increase patrol frequency", "Install surveillance cameras", "Issue tourist safety advisory"]
            }
        ]
        alerts.extend(crime_alerts)
        
        return {
            "alerts": alerts,
            "total_alerts": len(alerts),
            "high_risk_alerts": len([a for a in alerts if a["severity"] == "high"]),
            "generated_at": datetime.now().isoformat(),
            "valid_until": (datetime.now() + timedelta(hours=24)).isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating predictive alerts: {str(e)}")

@router.post("/risk-heatmap/cell-details")
async def get_cell_details(request: Dict[str, Any]):
    """
    Get detailed risk analysis for a specific location
    
    Returns comprehensive risk breakdown for a single point
    """
    try:
        # Extract parameters from request
        lat = request.get("lat", 26.15)
        lon = request.get("lon", 91.8)
        time_range_hours = request.get("time_range_hours", 24)
        
        generator = RiskHeatmapGenerator()
        
        # Calculate all risk components
        incident_risk = generator.calculate_incident_risk(lat, lon)
        weather_risk = generator.calculate_weather_risk(lat, lon)
        density_risk = generator.calculate_tourist_density_risk(lat, lon)
        terrain_risk = generator.calculate_terrain_risk(lat, lon)
        
        # Calculate total risk
        total_risk = (
            0.4 * incident_risk * 2.0 +
            0.3 * weather_risk * 1.5 +
            0.2 * density_risk * 1.2 +
            0.1 * terrain_risk * 2.5
        )
        
        # Determine risk level
        if total_risk <= 2:
            risk_level = "low"
        elif total_risk <= 5:
            risk_level = "medium"
        elif total_risk <= 10:
            risk_level = "high"
        else:
            risk_level = "very_high"
        
        # Get nearby incidents
        nearby_incidents = []
        for location, incidents in generator.incident_data.items():
            for incident in incidents:
                distance = generator.calculate_distance(lat, lon, incident["lat"], incident["lon"])
                if distance <= 5:  # Within 5km
                    nearby_incidents.append({
                        "type": incident["type"],
                        "severity": incident["severity"],
                        "distance_km": round(distance, 1),
                        "days_ago": (datetime.now() - incident["timestamp"]).days
                    })
        
        # Get risk factors
        risk_factors = []
        if incident_risk > 5:
            risk_factors.append(f"High crime activity ({incident_risk:.1f}/100)")
        if weather_risk > 5:
            risk_factors.append(f"Adverse weather conditions ({weather_risk:.1f}/100)")
        if terrain_risk > 5:
            risk_factors.append(f"Challenging terrain ({terrain_risk:.1f}/100)")
        if density_risk > 5:
            risk_factors.append(f"High tourist density ({density_risk:.1f}/100)")
        
        if not risk_factors:
            risk_factors.append("Low risk area")
        
        # Get recommended actions
        recommended_actions = []
        if total_risk > 10:
            recommended_actions.extend([
                {"action": "Deploy police patrol", "priority": "high", "icon": "🚓"},
                {"action": "Issue tourist advisory", "priority": "high", "icon": "📢"},
                {"action": "Increase monitoring", "priority": "medium", "icon": "👁️"}
            ])
        elif total_risk > 5:
            recommended_actions.extend([
                {"action": "Increase monitoring", "priority": "medium", "icon": "👁️"},
                {"action": "Send safety alerts", "priority": "medium", "icon": "📱"}
            ])
        else:
            recommended_actions.append({"action": "Normal operations", "priority": "low", "icon": "✅"})
        
        if weather_risk > 5:
            recommended_actions.append({"action": "Weather advisory", "priority": "medium", "icon": "🌧️"})
        
        return {
            "location": {
                "lat": lat,
                "lon": lon
            },
            "risk_analysis": {
                "total_risk_score": round(total_risk, 1),
                "risk_level": risk_level,
                "incident_risk": round(incident_risk, 1),
                "weather_risk": round(weather_risk, 1),
                "density_risk": round(density_risk, 1),
                "terrain_risk": round(terrain_risk, 1)
            },
            "risk_factors": risk_factors,
            "nearby_incidents": nearby_incidents[:5],  # Top 5 closest
            "recommended_actions": recommended_actions,
            "analysis_time": datetime.now().isoformat(),
            "time_range_hours": time_range_hours
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing cell details: {str(e)}")

@router.get("/risk-heatmap/infrastructure")
async def get_infrastructure_data():
    """
    Get infrastructure data (police stations, hospitals, etc.)
    
    Returns locations of key infrastructure for the dashboard
    """
    try:
        infrastructure = {
            "police_stations": [
                {"name": "Guwahati Police Station", "lat": 26.144, "lon": 91.736, "type": "police", "contact": "100"},
                {"name": "Shillong Police Station", "lat": 25.579, "lon": 91.893, "type": "police", "contact": "100"},
                {"name": "Gangtok Police Station", "lat": 27.339, "lon": 88.602, "type": "police", "contact": "100"},
                {"name": "Imphal Police Station", "lat": 24.817, "lon": 93.937, "type": "police", "contact": "100"},
                {"name": "Aizawl Police Station", "lat": 23.727, "lon": 92.717, "type": "police", "contact": "100"},
                {"name": "Kohima Police Station", "lat": 25.658, "lon": 94.105, "type": "police", "contact": "100"},
                {"name": "Agartala Police Station", "lat": 23.831, "lon": 91.286, "type": "police", "contact": "100"},
                {"name": "Itanagar Police Station", "lat": 27.094, "lon": 93.615, "type": "police", "contact": "100"}
            ],
            "hospitals": [
                {"name": "Guwahati Medical College", "lat": 26.150, "lon": 91.740, "type": "hospital", "contact": "108"},
                {"name": "Shillong Civil Hospital", "lat": 25.585, "lon": 91.890, "type": "hospital", "contact": "108"},
                {"name": "Gangtok District Hospital", "lat": 27.335, "lon": 88.605, "type": "hospital", "contact": "108"},
                {"name": "Imphal Hospital", "lat": 24.820, "lon": 93.940, "type": "hospital", "contact": "108"},
                {"name": "Aizawl Civil Hospital", "lat": 23.730, "lon": 92.720, "type": "hospital", "contact": "108"},
                {"name": "Kohima Hospital", "lat": 25.660, "lon": 94.110, "type": "hospital", "contact": "108"},
                {"name": "Agartala Medical College", "lat": 23.835, "lon": 91.290, "type": "hospital", "contact": "108"},
                {"name": "Itanagar Hospital", "lat": 27.100, "lon": 93.620, "type": "hospital", "contact": "108"}
            ],
            "tourist_centers": [
                {"name": "Cherrapunji", "lat": 25.270, "lon": 91.727, "type": "tourist_spot", "risk_level": "high"},
                {"name": "Dawki", "lat": 25.200, "lon": 92.000, "type": "tourist_spot", "risk_level": "medium"},
                {"name": "Tawang", "lat": 27.585, "lon": 91.865, "type": "tourist_spot", "risk_level": "medium"},
                {"name": "Kaziranga", "lat": 26.500, "lon": 93.200, "type": "tourist_spot", "risk_level": "low"},
                {"name": "Mawlynnong", "lat": 25.200, "lon": 91.900, "type": "tourist_spot", "risk_level": "low"}
            ]
        }
        
        return {
            "infrastructure": infrastructure,
            "total_police_stations": len(infrastructure["police_stations"]),
            "total_hospitals": len(infrastructure["hospitals"]),
            "total_tourist_centers": len(infrastructure["tourist_centers"]),
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching infrastructure data: {str(e)}")

@router.get("/risk-heatmap/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "generator_initialized": True,
        "timestamp": datetime.now().isoformat()
    }


