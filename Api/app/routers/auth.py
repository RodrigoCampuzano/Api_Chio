from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app.controllers.usuario_controller import UsuarioController
from app.schemas.usuario import UsuarioLogin, UsuarioLoginPaciente, Token, UsuarioRead
from app.auth import get_current_user

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/login", response_model=dict)
async def login_medico_admin(login_data: UsuarioLogin, db: Session = Depends(get_db)):
    """
    Inicio de sesión para médicos y administradores
    """
    controller = UsuarioController(db)
    return controller.authenticate_user(login_data)


@router.post("/login-paciente", response_model=dict)
async def login_paciente(login_data: UsuarioLoginPaciente, db: Session = Depends(get_db)):
    """
    Inicio de sesión para pacientes
    """
    controller = UsuarioController(db)
    return controller.authenticate_patient(login_data)


@router.get("/me", response_model=UsuarioRead)
async def get_current_user_info(current_user: UsuarioRead = Depends(get_current_user)):
    """
    Obtener información del usuario actual
    """
    return current_user


@router.post("/logout")
async def logout():
    """
    Cerrar sesión (el token se invalida en el cliente)
    """
    return {"message": "Sesión cerrada exitosamente"}
