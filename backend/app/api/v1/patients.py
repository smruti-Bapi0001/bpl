"""Patient API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional

from app.db.session import get_db
from app.schemas import (
    PatientCreate, PatientUpdate, PatientInDB, PatientList,
    VitalSignsCreate, VitalSignsResponse
)
from app.crud import (
    create_patient, get_patient, get_patient_by_mrn,
    get_patients, get_patients_by_status, count_patients, update_patient,
    soft_delete_patient, patient_exists, patient_mrn_exists
)
from app.models import Patient


router = APIRouter(
    tags=["Patients"],
    responses={404: {"description": "Patient not found"}},
)


@router.get("/", response_model=list[PatientList], summary="List all patients")
async def list_patients(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
):
    """List all patients with optional status filtering."""
    patients = get_patients(db, skip=skip, limit=limit, status=status)
    return patients


@router.get("/count", summary="Count patients")
async def count_patients_endpoint(
    db: Session = Depends(get_db),
    status: Optional[str] = None,
):
    """Count patients, optionally filtered by status."""
    count = count_patients(db, status=status)
    return {"count": count}


@router.get("/status/{status}", summary="Get patients by status")
async def patients_by_status(
    status: str,
    db: Session = Depends(get_db),
):
    """Get all patients with a specific status."""
    patients = get_patients_by_status(db, status)
    return patients


@router.post("/", response_model=PatientInDB, status_code=status.HTTP_201_CREATED, summary="Create new patient")
async def create_patient_endpoint(
    *,
    db: Session = Depends(get_db),
    patient_in: PatientCreate,
):
    """Create a new patient."""
    if patient_mrn_exists(db, patient_in.mrn):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A patient with this MRN already exists.",
        )
    
    patient = create_patient(db, patient_in)
    return patient


@router.get("/{patient_id}", response_model=PatientInDB, summary="Get patient by ID")
async def read_patient(
    patient_id: int,
    db: Session = Depends(get_db),
):
    """Get patient details by ID."""
    patient = get_patient(db, patient_id=patient_id)
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )
    return patient


@router.get("/mrn/{mrn}", response_model=PatientInDB, summary="Get patient by MRN")
async def read_patient_by_mrn(
    *,
    db: Session = Depends(get_db),
    mrn: str,
):
    """Get patient details by Medical Record Number."""
    patient = get_patient_by_mrn(db, mrn=mrn)
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )
    return patient


@router.put("/{patient_id}", response_model=PatientInDB, summary="Update patient")
async def update_patient_endpoint(
    *,
    db: Session = Depends(get_db),
    patient_id: int,
    patient_in: PatientUpdate,
):
    """Update patient information."""
    patient = update_patient(db, patient_id, patient_in)
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )
    return patient


@router.delete("/{patient_id}", summary="Soft delete patient (discharge)")
async def discharge_patient(
    patient_id: int,
    db: Session = Depends(get_db),
):
    """Soft delete a patient by marking as discharged."""
    success = soft_delete_patient(db, patient_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )
    return {"message": "Patient discharged successfully", "patient_id": patient_id}