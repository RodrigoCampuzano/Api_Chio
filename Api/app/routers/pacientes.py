from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.controllers.paciente_controller import PacienteController
from app.controllers.usuario_controller import UsuarioController
from app.schemas.usuario import (
    MedicoPacienteCreate, MedicoPacienteRead, UsuarioRead, 
    UsuarioCreate, MessageResponse
)
from app.auth import get_current_medico, get_current_patient, get_current_user

router = APIRouter(prefix="/pacientes", tags=["Gestión de Pacientes"])


@router.post("/", response_model=UsuarioRead)
async def create_patient(
    patient_data: UsuarioCreate,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_medico)
):
    """
    Crear un nuevo paciente (solo médicos)
    """
    # Verificar que el tipo sea paciente
    if patient_data.tipo != "paciente":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Solo se pueden crear pacientes con este endpoint"
        )

    controller = UsuarioController(db)
    return controller.create_user(patient_data)


@router.post("/asignar", response_model=MedicoPacienteRead)
async def assign_patient(
    assignment_data: MedicoPacienteCreate,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_medico)
):
    """
    Asignar paciente al médico actual
    """
    controller = PacienteController(db)
    return controller.assign_patient_to_doctor(current_user.id, assignment_data)


@router.get("/mis-pacientes", response_model=List[MedicoPacienteRead])
async def get_my_patients(
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_medico)
):
    """
    Obtener lista de pacientes asignados al médico actual
    """
    controller = PacienteController(db)
    return controller.get_doctor_patients(current_user.id)


@router.get("/buscar-por-correo/{correo}", response_model=Optional[UsuarioRead])
async def search_patient_by_email(
    correo: str,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_medico)
):
    """
    Buscar paciente por correo electrónico
    """
    controller = PacienteController(db)
    return controller.search_patient_by_email(correo)


@router.get("/buscar-por-expediente/{num_expediente}", response_model=Optional[UsuarioRead])
async def search_patient_by_expediente(
    num_expediente: str,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_medico)
):
    """
    Buscar paciente por número de expediente
    """
    controller = PacienteController(db)
    return controller.search_patient_by_expediente(num_expediente)


@router.get("/{paciente_id}", response_model=UsuarioRead)
async def get_patient(
    paciente_id: int,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_medico)
):
    """
    Obtener información de un paciente específico
    """
    controller = PacienteController(db)
    return controller.get_patient_by_id(paciente_id)


@router.delete("/{paciente_id}", response_model=MessageResponse)
async def remove_patient(
    paciente_id: int,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_medico)
):
    """
    Eliminar paciente de la lista del médico actual
    """
    controller = PacienteController(db)
    return controller.remove_patient_from_doctor(current_user.id, paciente_id)
