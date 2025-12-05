from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.controllers.receta_controller import RecetaController
from app.schemas.usuario import RecetaRead, MessageResponse, UsuarioRead
from app.auth import get_current_medico, get_current_patient, get_current_user


router = APIRouter(prefix="/recetas", tags=["Gestión de Recetas"])


@router.post("/cargar/{paciente_id}", response_model=RecetaRead)
async def upload_prescription(
    paciente_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_medico)
):
    """
    Cargar receta del día para un paciente (solo médicos)
    """
    controller = RecetaController(db)
    return controller.upload_prescription(current_user.id, paciente_id, file)


@router.get("/paciente/{paciente_id}", response_model=List[RecetaRead])
async def get_patient_prescriptions(
    paciente_id: int,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_medico)
):
    """
    Obtener recetas de un paciente (solo médicos)
    """
    controller = RecetaController(db)
    return controller.get_patient_prescriptions(paciente_id, current_user.id)


@router.get("/hoy/{paciente_id}", response_model=Optional[RecetaRead])
async def get_today_prescription(
    paciente_id: int,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_medico)
):
    """
    Obtener receta del día actual para un paciente (solo médicos)
    """
    controller = RecetaController(db)
    return controller.get_today_prescription(paciente_id, current_user.id)


@router.get("/{receta_id}", response_model=RecetaRead)
async def get_prescription(
    receta_id: int,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_user)
):
    """
    Obtener receta por ID
    """
    controller = RecetaController(db)
    return controller.get_prescription_by_id(receta_id)


@router.post("/enviar/{receta_id}", response_model=MessageResponse)
async def send_prescription_email(
    receta_id: int,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_medico)
):
    """
    Enviar receta por correo electrónico (solo médicos)
    """
    controller = RecetaController(db)
    return controller.send_prescription_email(receta_id)


@router.delete("/{receta_id}", response_model=MessageResponse)
async def delete_prescription(
    receta_id: int,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_medico)
):
    """
    Eliminar receta (solo médicos)
    """
    controller = RecetaController(db)
    return controller.delete_prescription(receta_id, current_user.id)


# Rutas para pacientes
@router.get("/mis-recetas/hoy", response_model=Optional[RecetaRead])
async def get_my_today_prescription(
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_patient)
):
    """
    Obtener mi receta del día actual (solo pacientes)
    """
    controller = RecetaController(db)
    return controller.get_today_prescription(current_user.id)


@router.get("/mis-recetas", response_model=List[RecetaRead])
async def get_my_prescriptions(
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_patient)
):
    """
    Obtener mis recetas (solo pacientes)
    """
    controller = RecetaController(db)
    return controller.get_patient_prescriptions(current_user.id)
