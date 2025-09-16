"""
Automated E-FIR Draft Generator
Smart Tourist Safety Monitoring & Incident Response System (SIH PS 25002)
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import os
import uuid
import hashlib
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
import tempfile
import json

router = APIRouter()

class FIRRequest(BaseModel):
    """Request model for FIR generation"""
    case_id: Optional[str] = None
    police_station: str = Field(..., min_length=1)
    district: str = Field(..., min_length=1)
    tourist_name: str = Field(..., min_length=1)
    nationality: str = Field(..., min_length=1)
    digital_id: str = Field(..., min_length=1)
    blockchain_ref: Optional[str] = None
    passport_masked: Optional[str] = None
    aadhaar_masked: Optional[str] = None
    trip_dates: str = Field(..., min_length=1)
    itinerary: str = Field(..., min_length=1)
    emergency_contact: str = Field(..., min_length=1)
    incident_type: str = Field(..., min_length=1)
    last_location: List[float] = Field(..., min_items=2, max_items=2)  # [lat, lon]
    incident_time: str = Field(..., min_length=1)
    deviation_km: Optional[float] = Field(None, ge=0)
    inactivity_minutes: Optional[float] = Field(None, ge=0)
    safety_score: Optional[float] = Field(None, ge=0, le=100)
    anomalies_detected: Optional[List[str]] = None
    additional_notes: Optional[str] = None

class FIRResponse(BaseModel):
    """Response model for FIR generation"""
    case_id: str
    blockchain_ref: str
    file_path: str
    generated_at: str
    status: str
    metadata: Dict[str, Any]

class FIRGenerator:
    """FIR Document Generator"""
    
    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles for FIR document"""
        # Header style
        self.styles.add(ParagraphStyle(
            name='FIRHeader',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=12,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='FIRSection',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=8,
            spaceBefore=12,
            textColor=colors.darkred
        ))
        
        # Body text style
        self.styles.add(ParagraphStyle(
            name='FIRBody',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=6,
            alignment=TA_JUSTIFY
        ))
        
        # Footer style
        self.styles.add(ParagraphStyle(
            name='FIRFooter',
            parent=self.styles['Normal'],
            fontSize=10,
            alignment=TA_CENTER,
            textColor=colors.grey
        ))
    
    def generate_blockchain_ref(self, case_id: str, incident_time: str, tourist_id: str) -> str:
        """Generate a blockchain reference hash"""
        data = f"{case_id}{incident_time}{tourist_id}{datetime.now().isoformat()}"
        return "0x" + hashlib.sha256(data.encode()).hexdigest()[:40]
    
    def generate_case_id(self, police_station: str, district: str) -> str:
        """Generate a unique case ID"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        station_code = police_station.replace(" ", "").upper()[:3]
        district_code = district.replace(" ", "").upper()[:3]
        random_suffix = str(uuid.uuid4())[:4].upper()
        return f"CASE{station_code}{district_code}{timestamp}{random_suffix}"
    
    def format_location(self, lat: float, lon: float) -> str:
        """Format GPS coordinates with map link"""
        return f"{lat:.5f}, {lon:.5f} (https://maps.google.com/?q={lat},{lon})"
    
    def format_incident_time(self, incident_time: str) -> str:
        """Format incident time for display"""
        try:
            dt = datetime.fromisoformat(incident_time.replace('Z', '+00:00'))
            return dt.strftime("%d %b %Y, %H:%M IST")
        except:
            return incident_time
    
    def create_fir_document(self, request: FIRRequest) -> str:
        """Create FIR PDF document and return file path"""
        
        # Generate case ID and blockchain ref if not provided
        case_id = request.case_id or self.generate_case_id(request.police_station, request.district)
        blockchain_ref = request.blockchain_ref or self.generate_blockchain_ref(
            case_id, request.incident_time, request.digital_id
        )
        
        # Create PDF file
        filename = f"FIR_{case_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = os.path.join(self.temp_dir, filename)
        
        doc = SimpleDocTemplate(filepath, pagesize=A4, 
                              rightMargin=72, leftMargin=72, 
                              topMargin=72, bottomMargin=18)
        
        # Build document content
        story = []
        
        # Header
        story.append(Paragraph("FIRST INFORMATION REPORT (FIR)", self.styles['FIRHeader']))
        story.append(Spacer(1, 12))
        
        # Police Station and Case Details
        header_data = [
            ['Police Station:', request.police_station, 'District:', request.district],
            ['Case ID:', case_id, 'Blockchain Ref:', blockchain_ref],
            ['Generated At:', datetime.now().strftime("%d %b %Y, %H:%M IST"), 'System:', 'Smart Tourist Safety Monitoring']
        ]
        
        header_table = Table(header_data, colWidths=[1.2*inch, 2*inch, 1*inch, 2*inch])
        header_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('BACKGROUND', (2, 0), (2, -1), colors.lightgrey),
        ]))
        
        story.append(header_table)
        story.append(Spacer(1, 20))
        
        # Complainant Section
        story.append(Paragraph("COMPLAINANT", self.styles['FIRSection']))
        story.append(Paragraph("System Generated by Smart Tourist Safety Monitoring Platform", self.styles['FIRBody']))
        story.append(Spacer(1, 12))
        
        # Tourist/Victim Details
        story.append(Paragraph("TOURIST/VICTIM DETAILS", self.styles['FIRSection']))
        
        tourist_data = [
            ['Name:', request.tourist_name],
            ['Nationality:', request.nationality],
            ['Digital Tourist ID:', request.digital_id],
        ]
        
        if request.passport_masked:
            tourist_data.append(['Passport (masked):', request.passport_masked])
        if request.aadhaar_masked:
            tourist_data.append(['Aadhaar (masked):', request.aadhaar_masked])
            
        tourist_data.extend([
            ['Trip Dates:', request.trip_dates],
            ['Emergency Contact:', request.emergency_contact]
        ])
        
        tourist_table = Table(tourist_data, colWidths=[1.5*inch, 4*inch])
        tourist_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ]))
        
        story.append(tourist_table)
        story.append(Spacer(1, 12))
        
        # Incident Details
        story.append(Paragraph("INCIDENT DETAILS", self.styles['FIRSection']))
        
        incident_data = [
            ['Incident Type:', request.incident_type],
            ['Last Known Location:', self.format_location(request.last_location[0], request.last_location[1])],
            ['Incident Time:', self.format_incident_time(request.incident_time)],
            ['Planned Itinerary:', request.itinerary],
        ]
        
        if request.deviation_km is not None:
            incident_data.append(['Deviation Detected:', f'Off route by {request.deviation_km:.1f} km'])
        
        incident_table = Table(incident_data, colWidths=[1.5*inch, 4*inch])
        incident_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ]))
        
        story.append(incident_table)
        story.append(Spacer(1, 12))
        
        # System Notes
        story.append(Paragraph("SYSTEM NOTES & OBSERVATIONS", self.styles['FIRSection']))
        
        system_notes = []
        if request.safety_score is not None:
            system_notes.append(f"Safety Score: {request.safety_score:.1f}/100")
        
        if request.inactivity_minutes is not None:
            system_notes.append(f"Inactivity observed: {request.inactivity_minutes:.0f} minutes prior to incident")
        
        if request.anomalies_detected:
            system_notes.append(f"Anomalies detected: {', '.join(request.anomalies_detected)}")
        
        if request.additional_notes:
            system_notes.append(f"Additional notes: {request.additional_notes}")
        
        if not system_notes:
            system_notes.append("No specific system observations recorded")
        
        for note in system_notes:
            story.append(Paragraph(f"• {note}", self.styles['FIRBody']))
        
        story.append(Spacer(1, 20))
        
        # Footer
        story.append(Paragraph("Auto-generated by:", self.styles['FIRFooter']))
        story.append(Paragraph("Smart Tourist Safety Monitoring & Incident Response System", self.styles['FIRFooter']))
        story.append(Paragraph("(Signature & Officer verification required manually)", self.styles['FIRFooter']))
        story.append(Spacer(1, 12))
        story.append(Paragraph(f"Blockchain Reference: {blockchain_ref}", self.styles['FIRFooter']))
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%d %b %Y at %H:%M:%S IST')}", self.styles['FIRFooter']))
        
        # Build PDF
        doc.build(story)
        
        return filepath, case_id, blockchain_ref
    
    def generate_fir(self, request: FIRRequest) -> FIRResponse:
        """Generate FIR document and return response"""
        try:
            filepath, case_id, blockchain_ref = self.create_fir_document(request)
            
            # Prepare metadata
            metadata = {
                "tourist_name": request.tourist_name,
                "incident_type": request.incident_type,
                "incident_time": request.incident_time,
                "police_station": request.police_station,
                "district": request.district,
                "file_size_bytes": os.path.getsize(filepath),
                "safety_score": request.safety_score,
                "deviation_km": request.deviation_km,
                "inactivity_minutes": request.inactivity_minutes
            }
            
            return FIRResponse(
                case_id=case_id,
                blockchain_ref=blockchain_ref,
                file_path=filepath,
                generated_at=datetime.now().isoformat(),
                status="success",
                metadata=metadata
            )
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error generating FIR: {str(e)}")

# Initialize generator
fir_generator = FIRGenerator()

@router.post("/generate-fir", response_model=FIRResponse)
async def generate_fir(request: FIRRequest):
    """
    Generate automated E-FIR draft for tourist safety incidents
    
    Creates a pre-filled FIR document (PDF) with tourist details, incident information,
    and system observations. Includes blockchain reference for authenticity.
    """
    try:
        result = fir_generator.generate_fir(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating FIR: {str(e)}")

@router.get("/download-fir/{case_id}")
async def download_fir(case_id: str):
    """
    Download generated FIR document by case ID
    """
    try:
        # Find the file in temp directory
        temp_dir = tempfile.gettempdir()
        files = [f for f in os.listdir(temp_dir) if f.startswith(f"FIR_{case_id}")]
        
        if not files:
            raise HTTPException(status_code=404, detail="FIR document not found")
        
        filepath = os.path.join(temp_dir, files[0])
        
        if not os.path.exists(filepath):
            raise HTTPException(status_code=404, detail="FIR document file not found")
        
        return FileResponse(
            path=filepath,
            filename=files[0],
            media_type='application/pdf'
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error downloading FIR: {str(e)}")

@router.get("/health")
async def health_check():
    """Health check endpoint for FIR generator"""
    return {
        "status": "healthy",
        "service": "FIR Generator",
        "timestamp": datetime.now().isoformat(),
        "temp_directory": tempfile.gettempdir()
    }

