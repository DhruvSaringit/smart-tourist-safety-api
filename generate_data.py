"""
Synthetic Data Generator for Smart Tourist Safety Monitoring System
Generates realistic dataset for Northeast India with 20,000 rows
"""

import pandas as pd
import numpy as np
import random
import os


ne_locations = [
    # Assam (flat/riverine, urban higher crime ~4-6/10, floods)
    {"name": "Guwahati", "state": "Assam", "lat": 26.144, "lon": 91.736, "terrain": "flat", "base_crime_rate": 5.0, "is_urban": True},
    {"name": "Kaziranga National Park", "state": "Assam", "lat": 26.620, "lon": 93.533, "terrain": "forested", "base_crime_rate": 2.5, "is_urban": False},
    {"name": "Majuli", "state": "Assam", "lat": 26.950, "lon": 94.167, "terrain": "flat", "base_crime_rate": 1.5, "is_urban": False},
    {"name": "Tezpur", "state": "Assam", "lat": 26.650, "lon": 92.783, "terrain": "flat", "base_crime_rate": 3.0, "is_urban": True},
    # Arunachal Pradesh (hilly/landslide-prone, low crime ~1-3)
    {"name": "Itanagar", "state": "Arunachal Pradesh", "lat": 27.094, "lon": 93.615, "terrain": "hilly", "base_crime_rate": 2.0, "is_urban": True},
    {"name": "Tawang Monastery", "state": "Arunachal Pradesh", "lat": 27.585, "lon": 91.865, "terrain": "landslide_prone", "base_crime_rate": 1.0, "is_urban": False},
    {"name": "Ziro Valley", "state": "Arunachal Pradesh", "lat": 27.583, "lon": 93.833, "terrain": "hilly", "base_crime_rate": 1.5, "is_urban": False},
    {"name": "Bomdila", "state": "Arunachal Pradesh", "lat": 27.250, "lon": 92.400, "terrain": "hilly", "base_crime_rate": 1.2, "is_urban": False},
    # Manipur (hilly, moderate crime ~3-5 urban)
    {"name": "Imphal", "state": "Manipur", "lat": 24.817, "lon": 93.937, "terrain": "hilly", "base_crime_rate": 4.0, "is_urban": True},
    {"name": "Ukhrul", "state": "Manipur", "lat": 25.100, "lon": 94.167, "terrain": "forested", "base_crime_rate": 2.0, "is_urban": False},
    {"name": "Loktak Lake", "state": "Manipur", "lat": 24.520, "lon": 93.770, "terrain": "flat", "base_crime_rate": 2.5, "is_urban": False},
    # Meghalaya (hilly/landslide-prone, high rainfall, low crime ~1-3)
    {"name": "Shillong", "state": "Meghalaya", "lat": 25.579, "lon": 91.893, "terrain": "hilly", "base_crime_rate": 2.5, "is_urban": True},
    {"name": "Cherrapunji", "state": "Meghalaya", "lat": 25.270, "lon": 91.727, "terrain": "landslide_prone", "base_crime_rate": 1.0, "is_urban": False},
    {"name": "Garo Hills", "state": "Meghalaya", "lat": 25.333, "lon": 90.000, "terrain": "forested", "base_crime_rate": 1.5, "is_urban": False},
    {"name": "Dawki", "state": "Meghalaya", "lat": 25.367, "lon": 92.000, "terrain": "hilly", "base_crime_rate": 1.2, "is_urban": False},
    # Mizoram (hilly/landslide-prone, low crime ~1-2)
    {"name": "Aizawl", "state": "Mizoram", "lat": 23.727, "lon": 92.717, "terrain": "hilly", "base_crime_rate": 1.5, "is_urban": True},
    {"name": "Champhai", "state": "Mizoram", "lat": 23.467, "lon": 93.283, "terrain": "landslide_prone", "base_crime_rate": 1.0, "is_urban": False},
    {"name": "Reiek", "state": "Mizoram", "lat": 23.667, "lon": 92.517, "terrain": "hilly", "base_crime_rate": 1.2, "is_urban": False},
    # Nagaland (hilly, low crime ~1-3)
    {"name": "Kohima", "state": "Nagaland", "lat": 25.658, "lon": 94.105, "terrain": "hilly", "base_crime_rate": 2.0, "is_urban": True},
    {"name": "Mokokchung", "state": "Nagaland", "lat": 26.333, "lon": 94.500, "terrain": "forested", "base_crime_rate": 1.5, "is_urban": False},
    {"name": "Dzukou Valley", "state": "Nagaland", "lat": 25.670, "lon": 94.170, "terrain": "hilly", "base_crime_rate": 1.0, "is_urban": False},
    # Sikkim (hilly, safest/low crime ~1)
    {"name": "Gangtok", "state": "Sikkim", "lat": 27.339, "lon": 88.602, "terrain": "hilly", "base_crime_rate": 1.0, "is_urban": True},
    {"name": "Pelling", "state": "Sikkim", "lat": 27.317, "lon": 88.233, "terrain": "landslide_prone", "base_crime_rate": 0.5, "is_urban": False},
    {"name": "Tsomgo Lake", "state": "Sikkim", "lat": 27.360, "lon": 88.760, "terrain": "hilly", "base_crime_rate": 0.8, "is_urban": False},
    {"name": "Yumthang Valley", "state": "Sikkim", "lat": 27.880, "lon": 88.430, "terrain": "hilly", "base_crime_rate": 0.7, "is_urban": False},
    {"name": "Nathula Pass", "state": "Sikkim", "lat": 27.380, "lon": 88.700, "terrain": "hilly", "base_crime_rate": 0.6, "is_urban": False},
    {"name": "Gurudongmar Lake", "state": "Sikkim", "lat": 28.250, "lon": 88.670, "terrain": "hilly", "base_crime_rate": 0.5, "is_urban": False},
    # Tripura (hilly/flat mix, moderate crime ~3-4)
    {"name": "Agartala", "state": "Tripura", "lat": 23.831, "lon": 91.286, "terrain": "hilly", "base_crime_rate": 3.5, "is_urban": True},
    {"name": "Udaipur", "state": "Tripura", "lat": 23.533, "lon": 91.483, "terrain": "flat", "base_crime_rate": 2.0, "is_urban": False},
    {"name": "Unakoti", "state": "Tripura", "lat": 24.250, "lon": 92.083, "terrain": "hilly", "base_crime_rate": 2.5, "is_urban": False}
]

# Terrain probabilities (60% hilly/mountainous; landslides high in Arunachal/Sikkim/Mizoram ~20-40%; flat in Assam valleys)
terrain_probs = {
    "Assam": {"flat": 0.6, "forested": 0.25, "hilly": 0.1, "landslide_prone": 0.05},
    "Arunachal Pradesh": {"hilly": 0.5, "forested": 0.3, "landslide_prone": 0.2, "flat": 0.0},
    "Manipur": {"hilly": 0.6, "forested": 0.25, "landslide_prone": 0.1, "flat": 0.05},
    "Meghalaya": {"hilly": 0.4, "landslide_prone": 0.35, "forested": 0.25, "flat": 0.0},
    "Mizoram": {"hilly": 0.3, "landslide_prone": 0.4, "forested": 0.3, "flat": 0.0},
    "Nagaland": {"hilly": 0.6, "forested": 0.3, "landslide_prone": 0.1, "flat": 0.0},
    "Sikkim": {"hilly": 0.7, "landslide_prone": 0.2, "forested": 0.1, "flat": 0.0},
    "Tripura": {"hilly": 0.5, "flat": 0.3, "forested": 0.2, "landslide_prone": 0.0}
}

# Crime rates (NCRB: NE low 1-5/10; Assam theft ~1000 cases/yr urban; Sikkim lowest ~100 cases; Manipur moderate)
base_crime_by_state = {
    "Assam": 4.5,
    "Arunachal Pradesh": 2.0,
    "Manipur": 3.8,
    "Meghalaya": 2.5,
    "Mizoram": 1.5,
    "Nagaland": 2.2,
    "Sikkim": 1.0,
    "Tripura": 3.2
}

# Weather patterns (Sep 14, 2025: Post-monsoon, rainy; IMD 2024: NE deficient SW monsoon -14%, excess NE monsoon)
weather_probs = {
    "Assam": {"heavy_rain": 0.45, "clear": 0.35, "fog": 0.1, "storm": 0.1},
    "Arunachal Pradesh": {"heavy_rain": 0.35, "clear": 0.45, "fog": 0.2, "storm": 0.0},
    "Manipur": {"heavy_rain": 0.4, "clear": 0.4, "fog": 0.1, "storm": 0.1},
    "Meghalaya": {"heavy_rain": 0.55, "clear": 0.25, "fog": 0.15, "storm": 0.05},
    "Mizoram": {"heavy_rain": 0.45, "clear": 0.35, "fog": 0.15, "storm": 0.05},
    "Nagaland": {"heavy_rain": 0.35, "clear": 0.45, "fog": 0.15, "storm": 0.05},
    "Sikkim": {"heavy_rain": 0.4, "clear": 0.35, "fog": 0.2, "storm": 0.05},
    "Tripura": {"heavy_rain": 0.45, "clear": 0.35, "fog": 0.1, "storm": 0.1}
}

# Infrastructure (pib/morth: NE below avg; rural poor 60-80%; roads ~50-60% paved NE; power ~80% but outages)
infrastructure_by_state = {
    "Assam": {"good": 0.6, "poor": 0.4},
    "Arunachal Pradesh": {"good": 0.25, "poor": 0.75},
    "Manipur": {"good": 0.35, "poor": 0.65},
    "Meghalaya": {"good": 0.4, "poor": 0.6},
    "Mizoram": {"good": 0.2, "poor": 0.8},
    "Nagaland": {"good": 0.3, "poor": 0.7},
    "Sikkim": {"good": 0.5, "poor": 0.5},
    "Tripura": {"good": 0.45, "poor": 0.55}
}

def sample_from_prob(dist):
    """Sample from probability distribution"""
    return random.choices(list(dist.keys()), weights=list(dist.values()))[0]

def compute_rule_score(row):
    """Compute rule-based safety score (0-100)"""
    score = 0.0
    
    # Travel Patterns (40%)
    score += 0.10 * (1 if row["time_of_day"] == "night" else 0)
    score += 0.08 * min(row["deviation_km"] / 5, 1)
    score += 0.05 * min(row["inactivity_minutes"] / 60, 1)
    score += 0.03 * (1 if row["speed_pattern"] == "abnormal" else 0)
    score += 0.04 * min(row["signal_loss_minutes"] / 30, 1)
    
    # Area Sensitivity (40%)
    score += 0.08 * min(row["crime_rate"] / 10, 1)
    score += 0.08 * min(row["past_incidents"] / 10, 1)
    score += 0.10 * (1 if row["weather"] in ["heavy_rain", "storm"] else 0.5 if row["weather"] == "fog" else 0)
    score += 0.08 * (1 if row["terrain_risk"] in ["landslide_prone", "hilly"] else 0.5 if row["terrain_risk"] == "forested" else 0.2)
    score += 0.03 * (1 if row["crowd_density"] == "high" else 0.5 if row["crowd_density"] == "medium" else 0)
    score += 0.03 * (1 if row["infrastructure_quality"] == "poor" else 0)
    
    # Tourist Profile (20%)
    score += 0.06 * (1 if row["group_size"] == 1 else 0)
    score += 0.05 * (1 if row["age"] > 60 or row["age"] < 18 else 0.3 if row["age"] > 50 else 0)
    score += 0.03 * (1 if row["with_kids"] else 0)
    score += 0.03 * (0.7 if row["gender"] == "F" and row["time_of_day"] == "night" else 0.3 if row["gender"] == "F" else 0)
    score += 0.03 * (1 if row["health_flag"] else 0)
    
    # Device Signals
    score += 0.03 * (1 if row["battery_level"] < 10 else 0.5 if row["battery_level"] < 20 else 0)
    
    return min(100.0, score * 100)  # Scale to 0-100

def assign_risk_level(score):
    """Assign risk level based on safety score"""
    if score <= 20:
        return "Safe"
    elif score <= 40:
        return "Low Risk"
    elif score <= 60:
        return "Moderate Risk"
    elif score <= 80:
        return "Risky"
    else:
        return "Very Risky"

def generate_synthetic_data(n_samples=20000):
    """Generate synthetic data for Northeast India"""
    print(f"Generating {n_samples} rows of synthetic data for Northeast India...")
    
    data = []
    for i in range(n_samples):
        if (i + 1) % 5000 == 0:
            print(f"Generated {i + 1} rows...")
            
        loc = random.choice(ne_locations)
        state = loc["state"]
        lat = loc["lat"] + random.uniform(-0.05, 0.05)
        lon = loc["lon"] + random.uniform(-0.05, 0.05)
        
        # Profile
        age = np.random.normal(45, 15)
        age = max(18, min(80, int(age)))
        group_size = random.choices([1, 2, 3, 4, 5], weights=[0.3, 0.3, 0.25, 0.1, 0.05])[0]
        with_kids = random.random() < 0.2
        gender = random.choices(["M", "F"], weights=[0.6, 0.4])[0]
        health_flag = random.random() < 0.15
        
       
        time_of_day = random.choices(["day", "night"], weights=[0.6, 0.4])[0]
        deviation_km = random.uniform(0, 6)
        if loc["terrain"] in ["hilly", "landslide_prone"]:
            deviation_km *= 1.2
        inactivity_minutes = random.uniform(0, 150)
        signal_loss_minutes = random.uniform(0, 45)
        if not loc["is_urban"]:
            signal_loss_minutes *= 1.5
        speed_pattern = "abnormal" if random.random() < 0.12 else "normal"
        battery_level = np.random.normal(50, 25)
        battery_level = max(5, min(100, battery_level))
        
        
        terrain_risk = sample_from_prob(terrain_probs[state])
        crime_rate = loc["base_crime_rate"] + random.uniform(-1.5, 1.5)
        if loc["is_urban"]:
            crime_rate += 1.0
        crime_rate = max(0.5, min(10.0, crime_rate))
        past_incidents = np.random.poisson(base_crime_by_state[state] / 2)
        if loc["is_urban"]:
            past_incidents += np.random.poisson(2)
        weather = sample_from_prob(weather_probs[state])
        crowd_density = random.choices(["low", "medium", "high"], weights=[0.55, 0.3, 0.15])[0]
        if loc["name"] in ["Guwahati", "Shillong", "Imphal"]:
            crowd_density = random.choices(["low", "medium", "high"], weights=[0.3, 0.4, 0.3])[0]
        infrastructure_quality = sample_from_prob(infrastructure_by_state[state])
        
        
        tourist_id = f"T{random.randint(1000, 9999)}_{state[:3]}"
        
       
        row = {
            "tourist_id": tourist_id,
            "lat": round(lat, 4),
            "lon": round(lon, 4),
            "state": state,
            "time_of_day": time_of_day,
            "weather": weather,
            "terrain_risk": terrain_risk,
            "crime_rate": round(crime_rate, 1),
            "past_incidents": past_incidents,
            "crowd_density": crowd_density,
            "infrastructure_quality": infrastructure_quality,
            "battery_level": round(battery_level, 1),
            "deviation_km": round(deviation_km, 2),
            "inactivity_minutes": round(inactivity_minutes, 1),
            "signal_loss_minutes": round(signal_loss_minutes, 1),
            "speed_pattern": speed_pattern,
            "age": age,
            "group_size": group_size,
            "with_kids": with_kids,
            "gender": gender,
            "health_flag": health_flag,
            "safety_score": 0.0,  
            "risk_level": "Safe"  
        }
        data.append(row)
    
    df = pd.DataFrame(data)
    
   
    print("Computing safety scores...")
    df["safety_score"] = df.apply(compute_rule_score, axis=1)
    
    df["safety_score"] += np.random.normal(0, 5.0, len(df))
    df["safety_score"] = np.clip(df["safety_score"], 0, 100)
    
   
    df["risk_level"] = df["safety_score"].apply(assign_risk_level)
    
    return df

def main():
    """Main function to generate and save data"""
  
    random.seed(42)
    np.random.seed(42)
    
   
    df = generate_synthetic_data(20000)
    
   
    output_path = "data/ne_synthetic_data.csv"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    
    print(f"\nGenerated 20,000 rows and saved to {output_path}")
    print(f"Dataset shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
   
    print("\nSample data preview:")
    print(df.head())
    
 
    print("\nRisk level distribution:")
    print(df["risk_level"].value_counts())
    
    print("\nState distribution:")
    print(df["state"].value_counts())
    
    print("\nWeather distribution:")
    print(df["weather"].value_counts())
    
    print("\nSafety score statistics:")
    print(df["safety_score"].describe())

if __name__ == "__main__":
    main()
