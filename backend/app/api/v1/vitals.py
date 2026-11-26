"""Vital signs API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status, WebSocket, Body
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from typing import List, Optional
from datetime import date, datetime

from app.db.session import get_db
from app.schemas import (
    VitalSignsCreate, VitalSignsResponse, VitalSignsList,
    VitalsSummary, VitalsWebSocketMessage
)
from app.crud import (
    create_vital_signs, get_vital_signs, get_latest_vital_signs,
    get_vital_signs_count, update_daily_aggregation, patient_exists
)
from app.models import Patient


router = APIRouter(
    prefix="/vitals",
    tags=["Vital Signs"],
    responses={404: {"description": "Patient or vital signs not found"}},
)


@router.post("/", response_model=VitalSignsResponse, status_code=status.HTTP_201_CREATED, summary="Record new vital signs")
async def record_vital_signs(
    *,
    db: Session = Depends(get_db),
    vital_in: VitalSignsCreate,
):
    """Record a new vital signs reading for a patient."""
    # Verify patient exists
    if not patient_exists(db, vital_in.patient_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )
    
    vital = create_vital_signs(db, vital_in)
    return vital


@router.get("/patient/{patient_id}", response_model=List[VitalSignsList], summary="Get vital signs history")
async def get_patient_vitals(
    patient_id: int,
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
):
    """Get vital signs history for a specific patient."""
    # Verify patient exists
    if not patient_exists(db, patient_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )
    
    vitals = get_vital_signs(db, patient_id, skip=skip, limit=limit, start_date=start_date, end_date=end_date)
    return vitals


@router.get("/patient/{patient_id}/latest", response_model=VitalSignsList, summary="Get latest vital signs")
async def get_latest_vital_signs_endpoint(
    patient_id: int,
    db: Session = Depends(get_db),
):
    """Get the most recent vital signs reading for a patient."""
    if not patient_exists(db, patient_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )
    
    vital = get_latest_vital_signs(db, patient_id)
    if not vital:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No vital signs readings found for this patient",
        )
    return vital


@router.get("/patient/{patient_id}/count", summary="Count vital signs readings")
async def count_patient_vitals(
    patient_id: int,
    db: Session = Depends(get_db),
):
    """Count vital signs readings for a patient."""
    if not patient_exists(db, patient_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )
    
    count = get_vital_signs_count(db, patient_id)
    return {"reading_count": count}


@router.post("/aggregation/update", summary="Update daily aggregation")
async def update_aggregation(
    patient_id: int,
    db: Session = Depends(get_db),
    reading_time: Optional[datetime] = Body(default=datetime.utcnow()),
):
    """Update daily vital signs aggregation."""
    if not patient_exists(db, patient_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )
    
    update_daily_aggregation(db, patient_id, reading_time)
    return {"message": "Daily aggregation updated", "patient_id": patient_id, "date": reading_time.date()}


# WebSocket endpoint for real-time vital signs
@router.websocket("/ws/patients/{patient_id}")
async def websocket_patient_vitals(
    websocket: WebSocket,
    patient_id: int,
    db: Session = Depends(get_db),
):
    """WebSocket endpoint for real-time vital signs streaming."""
    from app.crud import update_patient_machine_status
    
    await websocket.accept()
    
    try:
        # Verify patient exists
        from app.models import Patient
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            await websocket.close(code=1008, reason="Patient not found")
            return
        
        # Update machine status to connected
        update_patient_machine_status(db, patient_id)
        
        # Send initial latest vitals
        latest = crud.get_latest_vital_signs(db, patient_id)
        if latest:
            message = VitalsWebSocketMessage(
                patient_id=patient_id,
                timestamp=latest.timestamp,
                ecg_rate=latest.ecg_rate,
                systolic=latest.systolic,
                diastolic=latest.diastolic,
                mean_arterial=latest.mean_arterial,
                spo2=latest.spo2,
                temperature=latest.temperature,
                heart_rate=latest.heart_rate,
                rhythm=latest.ecg_rhythm,
                status="normal",
            )
            await websocket.send_json(message.model_dump())
        
        # Keep connection alive and stream new readings
        while True:
            # Wait for new vital signs readings
            # In a production system, this would be triggered by database events
            # For now, we'll send a ping to keep connection alive
            try:
                await websocket.receive_text()
                # Check for new readings
                new_latest = crud.get_latest_vital_signs(db, patient_id)
                if new_latest and new_latest.timestamp > (latest.timestamp if latest else None):
                    message = VitalsWebSocketMessage(
                        patient_id=patient_id,
                        timestamp=new_latest.timestamp,
                        ecg_rate=new_latest.ecg_rate,
                        systolic=new_latest.systolic,
                        diastolic=new_latest.diastolic,
                        mean_arterial=new_latest.mean_arterial,
                        spo2=new_latest.spo2,
                        temperature=new_latest.temperature,
                        heart_rate=new_latest.heart_rate,
                        rhythm=new_latest.ecg_rhythm,
                        status="normal",
                    )
                    await websocket.send_json(message.model_dump())
                    latest = new_latest
            except Exception:
                # WebSocket disconnected
                break
    
    except Exception as e:
        print(f"WebSocket error for patient {patient_id}: {e}")
    finally:
        # Update machine status when disconnected
        update_patient_machine_status(db, patient_id, connection_status="disconnected")