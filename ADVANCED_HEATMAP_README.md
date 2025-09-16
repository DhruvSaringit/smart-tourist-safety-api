# Advanced Risk Heatmap Dashboard

## Overview

The Advanced Risk Heatmap Dashboard is a comprehensive, interactive decision-support tool for the Smart Tourist Safety Monitoring & Incident Response System (SIH PS 25002). It transforms static risk data into an actionable, multi-layer visualization platform for police and tourism departments in Northeast India.

## 🚀 Key Features

### 1. **Interactive Multi-Layer Visualization**

- **Crime Risk Layer**: Real-time incident data, panic alerts, theft patterns
- **Terrain Risk Layer**: Landslide-prone areas, challenging terrain, accessibility
- **Weather Risk Layer**: Flood zones, storm patterns, fog areas
- **Medical Access Layer**: Distance to hospitals, emergency response coverage

### 2. **Time-Based Risk Analysis**

- **Dynamic Timeline**: 1 hour to 1 week time range slider
- **Historical Patterns**: Risk evolution over time
- **Predictive Modeling**: Future risk projections based on patterns

### 3. **Predictive Risk Alerts**

- **Weather Forecasts**: Flood risk, landslide warnings
- **Crowd Density**: Festival and event predictions
- **Crime Patterns**: Theft and incident trend analysis
- **Confidence Scoring**: Alert reliability indicators

### 4. **Detailed Context Analysis**

- **Cell-Level Details**: Click any area for comprehensive risk breakdown
- **Risk Factor Breakdown**: Top contributing factors with scores
- **Recommended Actions**: Specific guidance for police and tourism officials
- **Nearby Incidents**: Recent events within 5km radius

### 5. **Infrastructure Integration**

- **Police Stations**: 🚓 Real-time locations with contact info
- **Hospitals**: 🏥 Medical facilities with emergency numbers
- **Tourist Centers**: 📍 Popular destinations with risk levels
- **Emergency Services**: Direct contact integration

## 🛠️ Technology Stack

### Frontend

- **React 18**: Component-based UI framework
- **Tailwind CSS**: Utility-first styling
- **Leaflet.js**: Interactive mapping library
- **Babel**: JSX transpilation

### Backend

- **FastAPI**: High-performance API framework
- **Python**: Core logic and data processing
- **NumPy**: Mathematical computations
- **Pydantic**: Data validation and serialization

## 📊 API Endpoints

### Core Heatmap Generation

```http
POST /api/v1/risk-heatmap/visualize
```

**Request:**

```json
{
  "region_bounds": {
    "min_lat": 26.0,
    "max_lat": 26.3,
    "min_lon": 91.6,
    "max_lon": 92.0
  },
  "grid_size_km": 2,
  "time_range_hours": 24,
  "include_weather": true,
  "include_incidents": true,
  "include_tourist_density": true
}
```

### Predictive Alerts

```http
POST /api/v1/risk-heatmap/predictive-alerts
```

**Response:**

```json
{
  "alerts": [
    {
      "id": "weather_1",
      "type": "weather_risk",
      "lat": 25.27,
      "lon": 91.727,
      "severity": "high",
      "message": "Heavy rain forecast - flood risk in low-lying areas",
      "predicted_time": "2025-09-17T06:00:00+05:30",
      "confidence": 0.85,
      "affected_areas": ["Dawki", "Cherrapunji"],
      "recommended_actions": ["Issue flood warning", "Deploy rescue teams"]
    }
  ],
  "total_alerts": 4,
  "high_risk_alerts": 1
}
```

### Cell Details Analysis

```http
POST /api/v1/risk-heatmap/cell-details
```

**Request:**

```json
{
  "lat": 26.15,
  "lon": 91.8,
  "time_range_hours": 24
}
```

### Infrastructure Data

```http
GET /api/v1/risk-heatmap/infrastructure
```

## 🎯 Dashboard Features

### Interactive Controls

- **Layer Toggles**: Enable/disable risk layers independently
- **Time Slider**: Adjust analysis timeframe (1h - 1 week)
- **Grid Size**: Modify cell resolution (0.5km - 20km)
- **Region Selection**: Custom bounding box selection

### Visual Elements

- **Color-Coded Risk**: Green (safe) → Yellow (caution) → Orange (alert) → Red (danger)
- **Heat Radius Blur**: Smooth gradient visualization
- **Infrastructure Markers**: Police stations, hospitals, tourist centers
- **Predictive Alerts**: Animated warning icons with pulsing effects

### Information Panels

- **Statistics Dashboard**: Total cells, average risk, maximum risk
- **Risk Legend**: Color coding and risk level explanations
- **Predictive Alerts Panel**: Future risk warnings with confidence scores
- **Detailed Popups**: Comprehensive risk analysis on cell click

## 🚀 Quick Start

### 1. Start the Backend Server

```bash
cd ai
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Open the Dashboard

```bash
# Open in browser
open advanced_heatmap_dashboard.html
# or
file:///path/to/advanced_heatmap_dashboard.html
```

### 3. Test the APIs

```bash
python test_advanced_heatmap.py
```

## 📱 Usage Guide

### For Police Departments

1. **Monitor Real-Time Risk**: View current risk levels across the region
2. **Deploy Resources**: Use recommended actions to guide patrol deployment
3. **Predictive Planning**: Plan ahead using predictive alerts
4. **Incident Response**: Click on high-risk areas for detailed analysis

### For Tourism Departments

1. **Tourist Advisory**: Issue warnings based on risk levels
2. **Route Planning**: Avoid high-risk areas during adverse conditions
3. **Event Management**: Monitor crowd density during festivals
4. **Emergency Preparedness**: Know hospital and police locations

### For Emergency Services

1. **Resource Allocation**: Deploy teams based on risk distribution
2. **Response Planning**: Use infrastructure data for optimal positioning
3. **Communication**: Share risk data with relevant departments
4. **Documentation**: Generate reports from detailed cell analysis

## 🔧 Configuration

### Risk Calculation Weights

```python
# Current configuration in heatmap.py
total_risk = (
    0.4 * incident_risk * 2.0 +    # 40% weight, 2x boost
    0.3 * weather_risk * 1.5 +     # 30% weight, 1.5x boost
    0.2 * density_risk * 1.2 +     # 20% weight, 1.2x boost
    0.1 * terrain_risk * 2.5       # 10% weight, 2.5x boost
)
```

### Risk Level Thresholds

- **Low Risk**: 0-2 (Green)
- **Medium Risk**: 2-5 (Yellow)
- **High Risk**: 5-10 (Orange)
- **Very High Risk**: 10+ (Red)

### Grid Size Recommendations

- **City Level**: 1-2km cells
- **District Level**: 5-10km cells
- **State Level**: 10-20km cells

## 📈 Performance Metrics

### API Response Times

- **Heatmap Generation**: < 2 seconds for 500 cells
- **Cell Details**: < 500ms per analysis
- **Predictive Alerts**: < 1 second
- **Infrastructure Data**: < 200ms

### Scalability

- **Maximum Cells**: 100,000 per request
- **Concurrent Users**: 50+ simultaneous
- **Data Refresh**: Real-time updates
- **Memory Usage**: < 100MB per session

## 🔒 Security Features

### Data Protection

- **Input Validation**: All parameters validated
- **Rate Limiting**: Prevents API abuse
- **Error Handling**: Graceful failure management
- **CORS Support**: Cross-origin request handling

### Privacy

- **No Personal Data**: Only aggregated risk statistics
- **Location Anonymization**: Grid-based, not precise coordinates
- **Audit Logging**: All API calls logged
- **Secure Headers**: HTTPS recommended for production

## 🚀 Future Enhancements

### Planned Features

- **Real-Time Weather API**: Integration with IMD weather data
- **Mobile App**: Native iOS/Android applications
- **Machine Learning**: Advanced predictive algorithms
- **Multi-Language**: Support for local languages
- **Offline Mode**: Cached data for poor connectivity
- **Voice Alerts**: Audio notifications for critical risks

### Integration Opportunities

- **GIS Systems**: Integration with existing mapping platforms
- **Emergency Services**: Direct integration with 100/108 systems
- **Social Media**: Risk alerts via Twitter/WhatsApp
- **IoT Sensors**: Real-time data from environmental sensors
- **Blockchain**: Immutable risk data storage

## 📞 Support & Documentation

### API Documentation

- **Interactive Docs**: http://localhost:8000/docs
- **OpenAPI Spec**: http://localhost:8000/openapi.json
- **Health Check**: http://localhost:8000/api/v1/risk-heatmap/health

### Troubleshooting

- **Server Issues**: Check uvicorn logs
- **API Errors**: Review request format
- **Performance**: Monitor cell count limits
- **Browser Issues**: Clear cache and reload

### Contact

- **Technical Support**: Development team
- **Feature Requests**: GitHub issues
- **Bug Reports**: Include logs and steps to reproduce

---

**Smart Tourist Safety Monitoring & Incident Response System**  
_SIH PS 25002 - Team 429_BeginCoding_

_Advanced Risk Heatmap Dashboard v2.0 - Transforming data into actionable insights for tourist safety in Northeast India._

