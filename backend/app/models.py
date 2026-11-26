"""SQLAlchemy database models for the nursing management application."""

from sqlalchemy import Column, Integer, String, DateTime, Numeric, Boolean, Time, Date, func, UniqueConstraint
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Patient(Base):
    """Patient demographic information."""
    __tablename__ = "patients"
    
    id = Column(Integer, primary_key=True, index=True)
    mrn = Column(String(20), unique=True, nullable=False, index=True)  # Medical Record Number
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    room_number = Column(String(10))
    bed_number = Column(String(10))
    status = Column(String(20), default="active")  # active, critical, stable, discharge
    gender = Column(String(10))
    age = Column(Integer)
    admitted_at = Column(DateTime(timezone=True), server_default=func.now())
    discharged_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), 
        server_default=func.now(), 
        onupdate=func.now()
    )


class VitalSigns(Base):
    """Vital signs readings from monitoring devices."""
    __tablename__ = "vital_signs"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # ECG
    ecg_rate = Column(Integer)  # bpm
    ecg_rhythm = Column(String(20))  # Normal, AFib, Tachy, Brady, etc.
    
    # Blood Pressure
    systolic = Column(Integer)  # mmHg
    diastolic = Column(Integer)  # mmHg
    mean_arterial = Column(Integer)  # mmHg (calculated)
    
    # Oxygen & Temperature
    spo2 = Column(Integer)  # Percentage (95-100)
    temperature = Column(Numeric(5, 2))  # Celsius (35.0-42.0)
    
    # Additional
    heart_rate = Column(Integer)  # bpm
    pain_level = Column(Integer)  # 0-10 scale
    notes = Column(String(500))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class PatientMachine(Base):
    """Monitoring machine/device mapping for patients."""
    __tablename__ = "patient_machines"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, nullable=False, index=True)
    machine_type = Column(String(50))  # 'ecg', 'bp', 'spo2', 'temp', 'multiparameter'
    machine_id = Column(String(50))  # Device serial/ID
    connection_status = Column(
        String(20), 
        default="disconnected"  # connected, disconnected, offline
    )
    last_reading = Column(DateTime(timezone=True))
    ip_address = Column(String(45))  # IPv4 or IPv6
    port = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), 
        server_default=func.now(), 
        onupdate=func.now()
    )


class VitalSignsDailyAgg(Base):
    """Daily aggregated vital signs for performance optimization."""
    __tablename__ = "vital_signs_daily_agg"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, nullable=False, index=True)
    reading_date = Column(Date, nullable=False, default=func.current_date())
    avg_heart_rate = Column(Numeric(6, 2))
    avg_systolic = Column(Numeric(6, 2))
    avg_diastolic = Column(Numeric(6, 2))
    min_spo2 = Column(Integer)
    max_temperature = Column(Numeric(5, 2))
    reading_count = Column(Integer, default=0)
    
    __table_args__ = (
        UniqueConstraint("patient_id", "reading_date", name="uq_patient_date"),
    )