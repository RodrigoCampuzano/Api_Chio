from sqlalchemy.orm import Session
from sqlalchemy import desc
from fastapi import HTTPException, status
from typing import List, Optional
from datetime import datetime, timedelta
from app.models.usuarios import Bitacora
from app.schemas.usuario import BitacoraRead, BitacoraCreate


class BitacoraController:
    def __init__(self, db: Session):
        self.db = db

    def create_log(self, user_id: Optional[int], action: str) -> BitacoraRead:
        """Crear entrada en bitácora"""
        bitacora = Bitacora(
            id_usuario=user_id,
            accion=action
        )

        self.db.add(bitacora)
        self.db.commit()
        self.db.refresh(bitacora)

        return BitacoraRead.from_orm(bitacora)

    def get_logs(self, user_id: Optional[int] = None, limit: int = 100, offset: int = 0) -> List[BitacoraRead]:
        """Obtener entradas de bitácora"""
        query = self.db.query(Bitacora)
        
        if user_id:
            query = query.filter(Bitacora.id_usuario == user_id)

        logs = query.order_by(desc(Bitacora.fecha)).offset(offset).limit(limit).all()
        return [BitacoraRead.from_orm(log) for log in logs]

    def get_logs_by_date_range(self, start_date: datetime, end_date: datetime, user_id: Optional[int] = None) -> List[BitacoraRead]:
        """Obtener entradas de bitácora por rango de fechas"""
        query = self.db.query(Bitacora).filter(
            Bitacora.fecha >= start_date,
            Bitacora.fecha <= end_date
        )
        
        if user_id:
            query = query.filter(Bitacora.id_usuario == user_id)

        logs = query.order_by(desc(Bitacora.fecha)).all()
        return [BitacoraRead.from_orm(log) for log in logs]

    def get_recent_logs(self, hours: int = 24) -> List[BitacoraRead]:
        """Obtener entradas recientes de bitácora"""
        since = datetime.utcnow() - timedelta(hours=hours)
        logs = self.db.query(Bitacora).filter(
            Bitacora.fecha >= since
        ).order_by(desc(Bitacora.fecha)).all()
        
        return [BitacoraRead.from_orm(log) for log in logs]

    def get_user_activity(self, user_id: int, days: int = 30) -> List[BitacoraRead]:
        """Obtener actividad de un usuario específico"""
        since = datetime.utcnow() - timedelta(days=days)
        logs = self.db.query(Bitacora).filter(
            Bitacora.id_usuario == user_id,
            Bitacora.fecha >= since
        ).order_by(desc(Bitacora.fecha)).all()
        
        return [BitacoraRead.from_orm(log) for log in logs]

    def get_log_by_id(self, log_id: int) -> BitacoraRead:
        """Obtener entrada de bitácora por ID"""
        log = self.db.query(Bitacora).filter(Bitacora.id == log_id).first()
        if not log:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Entrada de bitácora no encontrada"
            )
        return BitacoraRead.from_orm(log)

    def search_logs(self, search_term: str, user_id: Optional[int] = None) -> List[BitacoraRead]:
        """Buscar en bitácora por término"""
        query = self.db.query(Bitacora).filter(
            Bitacora.accion.contains(search_term)
        )
        
        if user_id:
            query = query.filter(Bitacora.id_usuario == user_id)

        logs = query.order_by(desc(Bitacora.fecha)).all()
        return [BitacoraRead.from_orm(log) for log in logs]
