from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.controllers.usuario_controller import UsuarioController
from app.schemas.usuario import UsuarioCreate, UsuarioRead, UsuarioUpdate, MessageResponse
from app.auth import get_current_admin, get_current_user

router = APIRouter(prefix="/usuarios", tags=["Usuarios"])


@router.post("/", response_model=UsuarioRead)
async def create_user(
    user_data: UsuarioCreate,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_admin)
):
    """
    Crear un nuevo usuario (solo administradores)
    """
    controller = UsuarioController(db)
    return controller.create_user(user_data)


@router.get("/", response_model=List[UsuarioRead])
async def get_users(
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_admin)
):
    """
    Obtener lista de todos los usuarios (solo administradores)
    """
    controller = UsuarioController(db)
    medicos = controller.get_medicos()
    pacientes = controller.get_pacientes()
    return medicos + pacientes


@router.get("/medicos", response_model=List[UsuarioRead])
async def get_medicos(
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_admin)
):
    """
    Obtener lista de médicos (solo administradores)
    """
    controller = UsuarioController(db)
    return controller.get_medicos()


@router.get("/pacientes", response_model=List[UsuarioRead])
async def get_pacientes(
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_admin)
):
    """
    Obtener lista de pacientes (solo administradores)
    """
    controller = UsuarioController(db)
    return controller.get_pacientes()


@router.get("/{user_id}", response_model=UsuarioRead)
async def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_admin)
):
    """
    Obtener usuario por ID (solo administradores)
    """
    controller = UsuarioController(db)
    return controller.get_user_by_id(user_id)


@router.put("/{user_id}", response_model=UsuarioRead)
async def update_user(
    user_id: int,
    user_data: UsuarioUpdate,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_admin)
):
    """
    Actualizar usuario (solo administradores)
    """
    controller = UsuarioController(db)
    return controller.update_user(user_id, user_data)


@router.delete("/{user_id}", response_model=MessageResponse)
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_admin)
):
    """
    Eliminar usuario (solo administradores)
    """
    controller = UsuarioController(db)
    return controller.delete_user(user_id)
