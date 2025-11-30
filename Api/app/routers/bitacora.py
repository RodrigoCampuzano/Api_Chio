from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.controllers.bitacora_controller import BitacoraController
from app.schemas.usuario import BitacoraRead, UsuarioRead
from app.auth import get_current_admin, get_current_user

router = APIRouter(prefix="/bitacora", tags=["Bitácora"])


@router.get("/", response_model=List[BitacoraRead])
async def get_logs(
    user_id: Optional[int] = None,
    limit: int = Query(100, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_admin)
):
    """
    Obtener entradas de bitácora (solo administradores)
    """
    controller = BitacoraController(db)
    return controller.get_logs(user_id, limit, offset)


@router.get("/recientes", response_model=List[BitacoraRead])
async def get_recent_logs(
    hours: int = Query(24, le=168),  # Máximo 7 días
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_admin)
):
    """
    Obtener entradas recientes de bitácora (solo administradores)
    """
    controller = BitacoraController(db)
    return controller.get_recent_logs(hours)


@router.get("/usuario/{user_id}", response_model=List[BitacoraRead])
async def get_user_activity(
    user_id: int,
    days: int = Query(30, le=365),  # Máximo 1 año
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_admin)
):
    """
    Obtener actividad de un usuario específico (solo administradores)
    """
    controller = BitacoraController(db)
    return controller.get_user_activity(user_id, days)


@router.get("/buscar", response_model=List[BitacoraRead])
async def search_logs(
    search_term: str = Query(..., min_length=1),
    user_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_admin)
):
    """
    Buscar en bitácora por término (solo administradores)
    """
    controller = BitacoraController(db)
    return controller.search_logs(search_term, user_id)


@router.get("/rango-fechas", response_model=List[BitacoraRead])
async def get_logs_by_date_range(
    start_date: datetime = Query(...),
    end_date: datetime = Query(...),
    user_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_admin)
):
    """
    Obtener entradas de bitácora por rango de fechas (solo administradores)
    """
    if start_date >= end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La fecha de inicio debe ser anterior a la fecha de fin"
        )

    controller = BitacoraController(db)
    return controller.get_logs_by_date_range(start_date, end_date, user_id)


@router.get("/{log_id}", response_model=BitacoraRead)
async def get_log(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: UsuarioRead = Depends(get_current_admin)
):
    """
    Obtener entrada de bitácora por ID (solo administradores)
    """
    controller = BitacoraController(db)
    return controller.get_log_by_id(log_id)
