"""CRUD operations for database interactions."""

from sqlalchemy.orm import Session
from sqlalchemy import select, func, desc
from typing import List, Optional
from datetime import datetime, date

from app.models import Patient, VitalSigns, PatientMachine, VitalSignsDailyAgg
from app.schemas import (
    PatientCreate, PatientUpdate, PatientInDB,
    VitalSignsCreate, VitalSignsResponse, VitalSignsList,
    PatientMachineCreate, PatientMachineResponse, VitalsSummary
)


# ==========================================
# Patient CRUD
# ==========================================

def create_patient(db: Session, patient: PatientCreate) -> PatientInDB:
    """Create a new patient."""
    db_patient = Patient(
        mrn=patient.mrn,
        first_name=patient.first_name,
        last_name=patient.last_name,
        room_number=patient.room_number,
        bed_number=patient.bed_number,
        gender=patient.gender,
        age=patient.age,
        status="active",  # Default status
    )
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    
    # Return as Pydantic model
    return PatientInDB(
        id=db_patient.id,
        mrn=db_patient.mrn,
        first_name=db_patient.first_name,
        last_name=db_patient.last_name,
        room_number=db_patient.room_number,
        status=db_patient.status,
        admitted_at=db_patient.admitted_at,
        discharged_at=db_patient.discharged_at,
        created_at=db_patient.created_at,
        updated_at=db_patient.updated_at,
    )


def get_patient(db: Session, patient_id: int) -> Optional[PatientInDB]:
    """Get patient by ID."""
    result = db.execute(select(Patient).where(Patient.id == patient_id))
    db_patient = result.scalar_one_or_none()
    if not db_patient:
        return None
    
    return PatientInDB(
        id=db_patient.id,
        mrn=db_patient.mrn,
        first_name=db_patient.first_name,
        last_name=db_patient.last_name,
        room_number=db_patient.room_number,
        status=db_patient.status,
        admitted_at=db_patient.admitted_at,
        discharged_at=db_patient.discharged_at,
        created_at=db_patient.created_at,
        updated_at=db_patient.updated_at,
    )


def get_patient_by_mrn(db: Session, mrn: str) -> Optional[PatientInDB]:
    """Get patient by Medical Record Number."""
    result = db.execute(select(Patient).where(Patient.mrn == mrn))
    db_patient = result.scalar_one_or_none()
    if not db_patient:
        return None
    
    return PatientInDB(
        id=db_patient.id,
        mrn=db_patient.mrn,
        first_name=db_patient.first_name,
        last_name=db_patient.last_name,
        room_number=db_patient.room_number,
        status=db_patient.status,
        admitted_at=db_patient.admitted_at,
        discharged_at=db_patient.discharged_at,
        created_at=db_patient.created_at,
        updated_at=db_patient.updated_at,
    )


def get_patients(
    db: Session, 
    skip: int = 0, 
    limit: int = 100,
    status: Optional[str] = None
) -> List[PatientInDB]:
    """Get list of patients with optional filtering."""
    query = select(Patient).offset(skip).limit(limit)
    if status:
        query = query.where(Patient.status == status)
    
    result = db.execute(query.order_by(Patient.mrn))
    patients = result.scalars().all()
    
    return [
        PatientInDB(
            id=p.id,
            mrn=p.mrn,
            first_name=p.first_name,
            last_name=p.last_name,
            room_number=p.room_number,
            status=p.status,
            admitted_at=p.admitted_at,
            discharged_at=p.discharged_at,
            created_at=p.created_at,
            updated_at=p.updated_at,
        )
        for p in patients
    ]


def count_patients(db: Session, status: Optional[str] = None) -> int:
    """Count patients, optionally filtered by status."""
    query = select(func.count(Patient.id))
    if status:
        query = query.where(Patient.status == status)
    
    result = db.execute(query)
    return result.scalar()


def update_patient(db: Session, patient_id: int, patient_update: PatientUpdate) -> Optional[PatientInDB]:
    """Update patient information."""
    db_patient = db.execute(
        select(Patient).where(Patient.id == patient_id)
    ).scalar_one_or_none()
    
    if not db_patient:
        return None
    
    update_data = patient_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_patient, field, value)
    
    db.commit()
    db.refresh(db_patient)
    
    return PatientInDB(
        id=db_patient.id,
        mrn=db_patient.mrn,
        first_name=db_patient.first_name,
        last_name=db_patient.last_name,
        room_number=db_patient.room_number,
        status=db_patient.status,
        admitted_at=db_patient.admitted_at,
        discharged_at=db_patient.discharged_at,
        created_at=db_patient.created_at,
        updated_at=db_patient.updated_at,
    )


def soft_delete_patient(db: Session, patient_id: int) -> bool:
    """Soft delete patient by marking as discharged."""
    db_patient = db.execute(
        select(Patient).where(Patient.id == patient_id)
    ).scalar_one_or_none()
    
    if not db_patient:
        return False
    
    db_patient.discharged_at = func.now()
    db_patient.status = "discharge"
    db.commit()
    
    return True


# ==========================================
# Vital Signs CRUD
# ==========================================

def create_vital_signs(db: Session, vital: VitalSignsCreate) -> VitalSignsResponse:
    """Create a new vital signs reading."""
    # Calculate mean arterial pressure if not provided
    if vital.systolic is not None and vital.diastolic is not None:
        mean_arterial = round((vital.systolic + 2 * vital.diastolic) / 3)
    else:
        mean_arterial = vital.mean_arterial
    
    db_vital = VitalSigns(
        patient_id=vital.patient_id,
        ecg_rate=vital.ecg_rate,
        ecg_rhythm=vital.ecg_rhythm,
        systolic=vital.systolic,
        diastolic=vital.diastolic,
        mean_arterial=mean_arterial,
        spo2=vital.spo2,
        temperature=vital.temperature,
        heart_rate=vital.heart_rate,
        pain_level=vital.pain_level,
        notes=vital.notes,
    )
    
    db.add(db_vital)
    db.commit()
    db.refresh(db_vital)
    
    # Update patient machine status if needed
    update_patient_machine_status(db, vital.patient_id)
    
    return VitalSignsResponse(
        id=db_vital.id,
        patient_id=db_vital.patient_id,
        timestamp=db_vital.timestamp,
        ecg_rate=db_vital.ecg_rate,
        ecg_rhythm=db_vital.ecg_rhythm,
        systolic=db_vital.systolic,
        diastolic=db_vital.diastolic,
        mean_arterial=db_vital.mean_arterial,
        spo2=db_vital.spo2,
        temperature=db_vital.temperature,
        heart_rate=db_vital.heart_rate,
        notes=db_vital.notes,
    )


def get_vital_signs(
    db: Session, 
    patient_id: int, 
    skip: int = 0, 
    limit: int = 100,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
) -> List[VitalSignsList]:
    """Get vital signs for a specific patient with optional date filtering."""
    query = (
        select(VitalSigns, Patient.mrn.label("patient_mrn"), 
               Patient.first_name.label("patient_name"))
        .join(Patient, VitalSigns.patient_id == Patient.id)
        .where(VitalSigns.patient_id == patient_id)
        .order_by(desc(VitalSigns.timestamp))
        .offset(skip)
        .limit(limit)
    )
    
    if start_date:
        query = query.where(VitalSigns.timestamp >= func.date_trunc("day", start_date))
    if end_date:
        query = query.where(VitalSigns.timestamp <= func.date_trunc("day", end_date) + func.interval("1 day -1 second"))
    
    result = db.execute(query)
    rows = result.all()
    
    return [
        VitalSignsList(
            id=row.id,
            patient_id=row.patient_id,
            timestamp=row.timestamp,
            ecg_rate=row.ecg_rate,
            ecg_rhythm=row.ecg_rhythm,
            systolic=row.systolic,
            diastolic=row.diastolic,
            mean_arterial=row.mean_arterial,
            spo2=row.spo2,
            temperature=row.temperature,
            heart_rate=row.heart_rate,
            pain_level=row.pain_level,
            notes=row.notes,
            patient_mrn=row.patient_mrn,
            patient_name=row.patient_name,
        )
        for row in rows
    ]


def get_latest_vital_signs(db: Session, patient_id: int) -> Optional[VitalSignsList]:
    """Get the most recent vital signs for a patient."""
    result = db.execute(
        select(VitalSigns, Patient.mrn.label("patient_mrn"), 
               Patient.first_name.label("patient_name"))
        .join(Patient, VitalSigns.patient_id == Patient.id)
        .where(VitalSigns.patient_id == patient_id)
        .order_by(desc(VitalSigns.timestamp))
        .limit(1)
    )
    row = result.first()
    
    if not row:
        return None
    
    return VitalSignsList(
        id=row.id,
        patient_id=row.patient_id,
        timestamp=row.timestamp,
        ecg_rate=row.ecg_rate,
        ecg_rhythm=row.ecg_rhythm,
        systolic=row.systolic,
        diastolic=row.diastolic,
        mean_arterial=row.mean_arterial,
        spo2=row.spo2,
        temperature=row.temperature,
        heart_rate=row.heart_rate,
        pain_level=row.pain_level,
        notes=row.notes,
        patient_mrn=row.patient_mrn,
        patient_name=row.patient_name,
    )


def get_vital_signs_count(db: Session, patient_id: int) -> int:
    """Count vital signs readings for a patient."""
    query = select(func.count(VitalSigns.id)).where(VitalSigns.patient_id == patient_id)
    result = db.execute(query)
    return result.scalar()


# ==========================================
# Patient Machine CRUD
# ==========================================

def create_patient_machine(db: Session, machine: PatientMachineCreate) -> PatientMachineResponse:
    """Create patient machine mapping."""
    db_machine = PatientMachine(
        patient_id=machine.patient_id,
        machine_type=machine.machine_type,
        machine_id=machine.machine_id,
        connection_status=machine.connection_status,
    )
    db.add(db_machine)
    db.commit()
    db.refresh(db_machine)
    
    return PatientMachineResponse(
        id=db_machine.id,
        patient_id=db_machine.patient_id,
        machine_type=db_machine.machine_type,
        machine_id=db_machine.machine_id,
        connection_status=db_machine.connection_status,
        last_reading=db_machine.last_reading,
        created_at=db_machine.created_at,
    )


def get_patient_machine(db: Session, patient_id: int) -> Optional[PatientMachineResponse]:
    """Get patient machine mapping."""
    result = db.execute(
        select(PatientMachine).where(PatientMachine.patient_id == patient_id)
    )
    db_machine = result.scalar_one_or_none()
    
    if not db_machine:
        return None
    
    return PatientMachineResponse(
        id=db_machine.id,
        patient_id=db_machine.patient_id,
        machine_type=db_machine.machine_type,
        machine_id=db_machine.machine_id,
        connection_status=db_machine.connection_status,
        last_reading=db_machine.last_reading,
        created_at=db_machine.created_at,
    )


def update_patient_machine(
    db: Session, 
    patient_id: int, 
    connection_status: str, 
    last_reading: Optional[datetime] = None
) -> Optional[PatientMachineResponse]:
    """Update patient machine connection status and last reading."""
    db_machine = db.execute(
        select(PatientMachine).where(PatientMachine.patient_id == patient_id)
    ).scalar_one_or_none()
    
    if not db_machine:
        # Create new mapping if doesn't exist
        db_machine = PatientMachine(
            patient_id=patient_id,
            connection_status=connection_status,
        )
        if last_reading:
            db_machine.last_reading = last_reading
        db.add(db_machine)
    else:
        db_machine.connection_status = connection_status
        if last_reading:
            db_machine.last_reading = last_reading
        db.commit()
        db.refresh(db_machine)
    
    db.commit()
    db.refresh(db_machine)
    
    return PatientMachineResponse(
        id=db_machine.id,
        patient_id=db_machine.patient_id,
        machine_type=db_machine.machine_type,
        machine_id=db_machine.machine_id,
        connection_status=db_machine.connection_status,
        last_reading=db_machine.last_reading,
        created_at=db_machine.created_at,
    )


def update_patient_machine_status(db: Session, patient_id: int) -> None:
    """Update patient machine status based on latest reading."""
    latest = get_latest_vital_signs(db, patient_id)
    if latest and latest.heart_rate:
        status = "connected" if latest.heart_rate > 0 else "disconnected"
        update_patient_machine(db, patient_id, status, latest.timestamp)


# ==========================================
# Daily Aggregation CRUD
# ==========================================

def update_daily_aggregation(db: Session, patient_id: int, reading_time: datetime) -> None:
    """Update daily vital signs aggregation."""
    reading_date = reading_time.date()
    
    # Get or create daily aggregation record
    result = db.execute(
        select(VitalSignsDailyAgg).where(
            VitalSignsDailyAgg.patient_id == patient_id,
            VitalSignsDailyAgg.reading_date == reading_date
        )
    )
    agg = result.scalar_one_or_none()
    
    if not agg:
        agg = VitalSignsDailyAgg(
            patient_id=patient_id,
            reading_date=reading_date,
            reading_count=1,
        )
        db.add(agg)
    else:
        agg.reading_count += 1
    
    # This would normally recalculate averages, but for simplicity
    # we'll just increment the count
    db.commit()


# ==========================================
# Helper Functions
# ==========================================

def patient_exists(db: Session, patient_id: int) -> bool:
    """Check if patient exists."""
    result = db.execute(select(Patient).where(Patient.id == patient_id))
    return result.scalar_one_or_none() is not None


def patient_mrn_exists(db: Session, mrn: str) -> bool:
    """Check if MRN already exists."""
    result = db.execute(select(Patient).where(Patient.mrn == mrn))
    return result.scalar_one_or_none() is not None


def get_patients_by_status(db: Session, status: str) -> List[PatientInDB]:
    """Get all patients with a specific status."""
    result = db.execute(select(Patient).where(Patient.status == status))
    patients = result.scalars().all()
    
    return [
        PatientInDB(
            id=p.id,
            mrn=p.mrn,
            first_name=p.first_name,
            last_name=p.last_name,
            room_number=p.room_number,
            status=p.status,
            admitted_at=p.admitted_at,
            discharged_at=p.discharged_at,
            created_at=p.created_at,
            updated_at=p.updated_at,
        )
        for p in patients
    ]