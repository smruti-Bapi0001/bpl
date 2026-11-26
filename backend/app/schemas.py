"""Pydantic schemas for request/response validation."""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


# ==========================================
# Patient Schemas
# ==========================================

class PatientCreate(BaseModel):
    """Schema for creating a new patient."""
    mrn: str = Field(..., description="Medical Record Number, unique identifier")
    first_name: str = Field(..., description="Patient first name")
    last_name: str = Field(..., description="Patient last name")
    room_number: Optional[str] = Field(None, description="Room number")
    bed_number: Optional[str] = Field(None, description="Bed number")
    gender: Optional[str] = Field(None, description="Gender (M/F/Other)")
    age: Optional[int] = Field(None, description="Patient age")


class PatientUpdate(BaseModel):
    """Schema for updating patient information."""
    first_name: Optional[str] = Field(None, description="Patient first name")
    last_name: Optional[str] = Field(None, description="Patient last name")
    room_number: Optional[str] = Field(None, description="Room number")
    bed_number: Optional[str] = Field(None, description="Bed number")
    status: Optional[str] = Field(None, description="Patient status (active, critical, stable, discharge)")
    gender: Optional[str] = Field(None, description="Gender")
    age: Optional[int] = Field(None, description="Patient age")


class PatientInDB(PatientCreate):
    """Patient schema as stored in database."""
    id: int
    admitted_at: datetime
    discharged_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class PatientList(BaseModel):
    """Schema for patient list response."""
    id: int
    mrn: str
    full_name: str
    room_number: Optional[str]
    status: str
    last_reading: Optional[datetime] = None
    
    class Config:
        from_attributes = True
    
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"


# ==========================================
# Vital Signs Schemas
# ==========================================

class VitalSignsCreate(BaseModel):
    """Schema for creating a new vital signs reading."""
    patient_id: int = Field(..., description="Patient ID")
    ecg_rate: Optional[int] = Field(None, description="ECG rate in bpm")
    ecg_rhythm: Optional[str] = Field(None, description="ECG rhythm description")
    systolic: Optional[int] = Field(None, description="Systolic BP in mmHg")
    diastolic: Optional[int] = Field(None, description="Diastolic BP in mmHg")
    mean_arterial: Optional[int] = Field(
        None, 
        description="Mean arterial pressure in mmHg (auto-calculated if not provided)"
    )
    spo2: Optional[int] = Field(
        None, 
        description="SpO2 percentage (95-100)"
    )
    temperature: Optional[float] = Field(
        None, 
        description="Body temperature in Celsius (35.0-42.0)"
    )
    heart_rate: Optional[int] = Field(None, description="Heart rate in bpm")
    pain_level: Optional[int] = Field(
        None, 
        ge=0, 
        le=10, 
        description="Pain level 0-10"
    )
    notes: Optional[str] = Field(None, description="Additional notes")


class VitalSignsResponse(VitalSignsCreate):
    """Schema for vital signs response with ID and timestamp."""
    id: int
    patient_id: int
    timestamp: datetime
    mean_arterial: Optional[int] = Field(
        None, 
        description="Calculated as (systolic + 2*diastolic) / 3"
    )
    
    class Config:
        from_attributes = True


class VitalSignsList(VitalSignsResponse):
    """Schema for vital signs list items."""
    patient_mrn: str
    patient_name: str
    
    class Config:
        from_attributes = True


# ==========================================
# Patient Machine Schemas
# ==========================================

class PatientMachineCreate(BaseModel):
    """Schema for creating patient machine mapping."""
    patient_id: int = Field(..., description="Patient ID")
    machine_type: str = Field(..., description="Type of monitoring device")
    machine_id: str = Field(..., description="Device serial/ID")
    connection_status: Optional[str] = Field(
        "disconnected", 
        description="Connection status (connected, disconnected, offline)"
    )


class PatientMachineResponse(PatientMachineCreate):
    """Schema for patient machine response with ID."""
    id: int
    last_reading: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==========================================
# WebSocket Schemas
# ==========================================

class VitalsWebSocketMessage(BaseModel):
    """Schema for WebSocket vitals messages from API to frontend."""
    patient_id: int
    timestamp: datetime
    ecg_rate: Optional[int] = None
    systolic: Optional[int] = None
    diastolic: Optional[int] = None
    mean_arterial: Optional[int] = None
    spo2: Optional[int] = None
    temperature: Optional[float] = None
    heart_rate: Optional[int] = None
    rhythm: Optional[str] = None  # ECG rhythm
    status: str = "normal"  # "normal", "warning", "critical"
    notes: Optional[str] = None


class VitalsSummary(BaseModel):
    """Summary of current vital signs for a patient."""
    patient_id: int
    timestamp: datetime
    ecg_rate: Optional[int] = None
    blood_pressure: Optional[str] = Field(
        None, 
        description="Formatted as 'systolic/diastolic'"
    )
    spo2: Optional[int] = None
    temperature: Optional[float] = None
    heart_rate: Optional[int] = None
    rhythm: Optional[str] = None
    status: str = "normal"
    
    class Config:
        from_attributes = True