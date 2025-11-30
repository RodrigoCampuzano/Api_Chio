from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.controllers.tutorial_controller import TutorialController
from app.schemas.usuario import TutorialCreate, TutorialRead, TutorialUpdate, MessageResponse, UsuarioRead
from app.auth import get_current_admin, get_current_patient, get_current_user

router = APIRouter(prefix="/tutoriales", tags=["Tutoriales"])


@router.post("/", response_model=TutorialRead)
async def create_tutorial(
    tutorial_data: TutorialCreate,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_admin)
):
    """
    Crear un nuevo tutorial (solo administradores)
    """
    controller = TutorialController(db)
    return controller.create_tutorial(tutorial_data)


@router.get("/", response_model=List[TutorialRead])
async def get_tutorials(
    tipo: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_user)
):
    """
    Obtener lista de tutoriales
    """
    controller = TutorialController(db)
    return controller.get_tutorials(tipo)


@router.get("/idioma/{idioma}", response_model=List[TutorialRead])
async def get_tutorials_by_language(
    idioma: str,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_patient)
):
    """
    Obtener tutoriales por idioma (solo pacientes)
    Idiomas disponibles: es, tzeltal, tzotzil
    """
    controller = TutorialController(db)
    return controller.get_tutorials_by_language(idioma)


@router.get("/tipo/{tipo}", response_model=Optional[TutorialRead])
async def get_tutorial_by_type(
    tipo: str,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_patient)
):
    """
    Obtener tutorial por tipo (solo pacientes)
    Tipos disponibles: oftalmico, topica, oral
    """
    controller = TutorialController(db)
    return controller.get_tutorial_by_type(tipo)


@router.get("/{tutorial_id}", response_model=TutorialRead)
async def get_tutorial(
    tutorial_id: int,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_user)
):
    """
    Obtener tutorial por ID
    """
    controller = TutorialController(db)
    return controller.get_tutorial_by_id(tutorial_id)


@router.put("/{tutorial_id}", response_model=TutorialRead)
async def update_tutorial(
    tutorial_id: int,
    tutorial_data: TutorialUpdate,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_admin)
):
    """
    Actualizar tutorial (solo administradores)
    """
    controller = TutorialController(db)
    return controller.update_tutorial(tutorial_id, tutorial_data)


@router.delete("/{tutorial_id}", response_model=MessageResponse)
async def delete_tutorial(
    tutorial_id: int,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_admin)
):
    """
    Eliminar tutorial (solo administradores)
    """
    controller = TutorialController(db)
    return controller.delete_tutorial(tutorial_id)
