# Automated E-FIR Draft Generator

## Overview

The Automated E-FIR Draft Generator is a key component of the Smart Tourist Safety Monitoring & Incident Response System (SIH PS 25002). It automatically generates pre-filled First Information Report (FIR) documents when high-severity alerts are raised in the system.

## Features

### 🚨 Instant FIR Generation

- **One-click generation**: Police officers can generate FIR drafts instantly from the dashboard
- **Pre-filled data**: All tourist and incident details are automatically populated
- **Professional format**: Clean, official-looking PDF documents
- **Blockchain integration**: Each FIR includes a unique blockchain reference for authenticity

### 📋 Comprehensive Data Capture

- **Tourist Information**: Name, nationality, digital ID, passport/Aadhaar (masked)
- **Incident Details**: Type, location, timestamp, itinerary deviation
- **System Observations**: Safety scores, anomalies detected, inactivity periods
- **Location Data**: GPS coordinates with direct map links

### 🔒 Security & Authenticity

- **Unique Case IDs**: Auto-generated with police station and district codes
- **Blockchain References**: SHA-256 hash for document authenticity
- **Timestamp Tracking**: Precise generation timestamps
- **Officer Verification**: Space for manual signature and verification

## API Endpoints

### Generate FIR

```http
POST /fir/generate-fir
```

**Request Body:**

```json
{
  "case_id": "CASE12345",
  "police_station": "XYZ Police Station",
  "district": "ABC District",
  "tourist_name": "John Doe",
  "nationality": "Indian",
  "digital_id": "DID#1234",
  "blockchain_ref": "0x8a12f...",
  "passport_masked": "XXXX-3456",
  "trip_dates": "10 Sept 2025 – 15 Sept 2025",
  "itinerary": "Shillong → Cherrapunji → Dawki",
  "emergency_contact": "+91-9876543210",
  "incident_type": "Panic Button Pressed",
  "last_location": [27.12345, 91.54321],
  "incident_time": "2025-09-12T14:32:00",
  "deviation_km": 4.3,
  "inactivity_minutes": 40,
  "safety_score": 22,
  "anomalies_detected": ["inactivity", "deviation", "panic_button"],
  "additional_notes": "Tourist pressed panic button after 40 minutes of inactivity"
}
```

**Response:**

```json
{
  "case_id": "CASE12345",
  "blockchain_ref": "0x8a12f...",
  "file_path": "/tmp/FIR_CASE12345_20250916_123456.pdf",
  "generated_at": "2025-09-16T12:34:56.789012",
  "status": "success",
  "metadata": {
    "tourist_name": "John Doe",
    "incident_type": "Panic Button Pressed",
    "police_station": "XYZ Police Station",
    "file_size_bytes": 15420
  }
}
```

### Download FIR

```http
GET /fir/download-fir/{case_id}
```

### Health Check

```http
GET /fir/health
```

## FIR Document Structure

### Header Section

- Police Station and District information
- Unique Case ID and Blockchain Reference
- Generation timestamp and system information

### Complainant Section

- System-generated complaint from Smart Tourist Safety Monitoring Platform

### Tourist/Victim Details

- Personal information (name, nationality, digital ID)
- Travel documents (masked passport/Aadhaar)
- Trip details and emergency contact

### Incident Details

- Incident type and description
- Last known location with GPS coordinates and map link
- Incident timestamp
- Planned itinerary vs. actual deviation

### System Notes & Observations

- Safety score at time of incident
- Detected anomalies (inactivity, deviation, panic button)
- Additional system observations
- Custom notes from officers

### Footer

- Auto-generation notice
- Blockchain reference for authenticity
- Space for officer signature and verification

## Usage Examples

### Basic Usage

```python
from api.fir_generator import FIRGenerator, FIRRequest

# Create generator
generator = FIRGenerator()

# Prepare request data
request_data = {
    "police_station": "Shillong Police Station",
    "district": "East Khasi Hills",
    "tourist_name": "John Doe",
    "nationality": "Indian",
    "digital_id": "DID#1234",
    "incident_type": "Panic Button Pressed",
    "last_location": [25.5788, 91.8933],
    "incident_time": "2025-09-12T14:32:00",
    # ... other fields
}

# Generate FIR
request = FIRRequest(**request_data)
result = generator.generate_fir(request)

print(f"FIR generated: {result.case_id}")
print(f"File saved to: {result.file_path}")
```

### Integration with Police Dashboard

```javascript
// Frontend integration example
async function generateFIR(incidentData) {
  const response = await fetch("/fir/generate-fir", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(incidentData),
  });

  const result = await response.json();

  if (result.status === "success") {
    // Show success message
    showNotification(`FIR generated: ${result.case_id}`);

    // Download the PDF
    window.open(`/fir/download-fir/${result.case_id}`, "_blank");
  }
}
```

## Demo

Run the demo script to see the FIR generator in action:

```bash
python demo_fir_generation.py
```

This will:

1. Generate a sample FIR with test data
2. Show the document structure and content
3. Save a PDF file to your temp directory
4. Display all generated metadata

## Technical Details

### Dependencies

- **ReportLab**: PDF generation and formatting
- **FastAPI**: REST API framework
- **Pydantic**: Data validation and serialization
- **Python Standard Library**: File handling, datetime, hashing

### File Structure

```
ai/
├── api/
│   └── fir_generator.py          # Main FIR generator module
├── demo_fir_generation.py        # Demo script
├── test_fir_generator.py         # Test script
└── FIR_GENERATOR_README.md       # This documentation
```

### Security Features

- **Data Masking**: Sensitive information (passport, Aadhaar) is masked
- **Blockchain Hashing**: SHA-256 hash for document authenticity
- **Unique Identifiers**: Auto-generated case IDs prevent conflicts
- **Timestamp Verification**: Precise generation timestamps

### Performance

- **Fast Generation**: PDFs generated in under 2 seconds
- **Memory Efficient**: Temporary files cleaned up automatically
- **Scalable**: Can handle multiple concurrent requests

## Integration Guide

### 1. Add to Main Application

```python
# In main.py
from api.fir_generator import router as fir_router
app.include_router(fir_router, prefix="/fir", tags=["FIR Generator"])
```

### 2. Update Requirements

```txt
reportlab==4.0.7
```

### 3. Frontend Integration

Add a "Generate FIR" button to your police dashboard that calls the API endpoint with incident data.

### 4. Database Integration

Store FIR metadata in your database for tracking and audit purposes.

## Future Enhancements

- **Digital Signatures**: Integration with digital signature systems
- **Multi-language Support**: FIR generation in local languages
- **Template Customization**: Customizable FIR templates per state/district
- **Email Integration**: Automatic email delivery to relevant authorities
- **OCR Integration**: Extract data from uploaded documents
- **Blockchain Storage**: Store FIR hashes on actual blockchain networks

## Support

For technical support or feature requests, please contact the development team or create an issue in the project repository.

---

**Smart Tourist Safety Monitoring & Incident Response System**  
_SIH PS 25002 - Team 429_BeginCoding_

