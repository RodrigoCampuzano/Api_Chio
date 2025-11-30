from sqlalchemy.orm import Session
from sqlalchemy import and_
from fastapi import HTTPException, status, UploadFile, File
from typing import List, Optional
import os
import shutil
from datetime import datetime, date
from app.models.usuarios import Usuario, MedicoPaciente, Receta, Bitacora
from app.schemas.usuario import (
    UsuarioCreate, UsuarioRead, UsuarioUpdate, UsuarioLogin, 
    UsuarioLoginPaciente, MedicoPacienteCreate, MedicoPacienteRead,
    RecetaCreate, RecetaRead, MessageResponse
)
from app.auth import get_password_hash, verify_password, create_access_token, timedelta
import uuid


class UsuarioController:
    def __init__(self, db: Session):
        self.db = db

    def create_user(self, user_data: UsuarioCreate) -> UsuarioRead:
        """Crear un nuevo usuario"""
        # Verificar si el correo ya existe
        existing_user = self.db.query(Usuario).filter(Usuario.correo == user_data.correo).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El correo electrónico ya está registrado"
            )

        # Verificar si es médico y ya existe la cédula
        if user_data.tipo == "medico" and user_data.cedula_profesional:
            existing_medico = self.db.query(Usuario).filter(
                Usuario.cedula_profesional == user_data.cedula_profesional
            ).first()
            if existing_medico:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Ya existe un médico con esta cédula profesional"
                )

        # Verificar si es paciente y ya existe el número de expediente
        if user_data.tipo == "paciente" and user_data.num_expediente:
            existing_paciente = self.db.query(Usuario).filter(
                Usuario.num_expediente == user_data.num_expediente
            ).first()
            if existing_paciente:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Ya existe un paciente con este número de expediente"
                )

        # Crear el usuario
        hashed_password = get_password_hash(user_data.contrasena)
        db_user = Usuario(
            nombre=user_data.nombre,
            correo=user_data.correo,
            contrasena=hashed_password,
            tipo=user_data.tipo,
            cedula_profesional=user_data.cedula_profesional,
            curp=user_data.curp,
            num_expediente=user_data.num_expediente
        )

        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)

        # Registrar en bitácora
        self._log_action(db_user.id, f"Usuario creado: {db_user.nombre}")

        return UsuarioRead.from_orm(db_user)

    def authenticate_user(self, login_data: UsuarioLogin) -> dict:
        """Autenticar usuario médico o administrador"""
        user = self.db.query(Usuario).filter(Usuario.correo == login_data.correo).first()
        
        if not user or not verify_password(login_data.contrasena, user.contrasena):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Correo o contraseña incorrectos"
            )

        if user.tipo not in ["medico", "administrador"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Tipo de usuario no autorizado para este login"
            )

        access_token_expires = timedelta(minutes=30)
        access_token = create_access_token(
            data={"sub": user.correo}, expires_delta=access_token_expires
        )

        # Registrar en bitácora
        self._log_action(user.id, f"Inicio de sesión: {user.nombre}")

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": UsuarioRead.from_orm(user)
        }

    def authenticate_patient(self, login_data: UsuarioLoginPaciente) -> dict:
        """Autenticar paciente con correo y número de expediente"""
        user = self.db.query(Usuario).filter(
            Usuario.correo == login_data.correo,
            Usuario.num_expediente == login_data.num_expediente,
            Usuario.tipo == "paciente"
        ).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Correo electrónico o número de expediente no encontrado"
            )

        access_token_expires = timedelta(minutes=30)
        access_token = create_access_token(
            data={"sub": user.correo}, expires_delta=access_token_expires
        )

        # Registrar en bitácora
        self._log_action(user.id, f"Inicio de sesión paciente: {user.nombre}")

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": UsuarioRead.from_orm(user)
        }

    def get_user_by_id(self, user_id: int) -> UsuarioRead:
        """Obtener usuario por ID"""
        user = self.db.query(Usuario).filter(Usuario.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado"
            )
        return UsuarioRead.from_orm(user)

    def update_user(self, user_id: int, user_data: UsuarioUpdate) -> UsuarioRead:
        """Actualizar usuario"""
        user = self.db.query(Usuario).filter(Usuario.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado"
            )

        # Verificar correo único si se está cambiando
        if user_data.correo and user_data.correo != user.correo:
            existing_user = self.db.query(Usuario).filter(
                Usuario.correo == user_data.correo,
                Usuario.id != user_id
            ).first()
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="El correo electrónico ya está en uso"
                )

        # Actualizar campos
        update_data = user_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)

        self.db.commit()
        self.db.refresh(user)

        # Registrar en bitácora
        self._log_action(user.id, f"Usuario actualizado: {user.nombre}")

        return UsuarioRead.from_orm(user)

    def delete_user(self, user_id: int) -> MessageResponse:
        """Eliminar usuario"""
        user = self.db.query(Usuario).filter(Usuario.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado"
            )

        # Registrar en bitácora antes de eliminar
        self._log_action(user.id, f"Usuario eliminado: {user.nombre}")

        self.db.delete(user)
        self.db.commit()

        return MessageResponse(message="Usuario eliminado exitosamente")

    def get_medicos(self) -> List[UsuarioRead]:
        """Obtener lista de médicos"""
        medicos = self.db.query(Usuario).filter(Usuario.tipo == "medico").all()
        return [UsuarioRead.from_orm(medico) for medico in medicos]

    def get_pacientes(self) -> List[UsuarioRead]:
        """Obtener lista de pacientes"""
        pacientes = self.db.query(Usuario).filter(Usuario.tipo == "paciente").all()
        return [UsuarioRead.from_orm(paciente) for paciente in pacientes]

    def _log_action(self, user_id: int, action: str):
        """Registrar acción en bitácora"""
        bitacora = Bitacora(
            id_usuario=user_id,
            accion=action
        )
        self.db.add(bitacora)
        self.db.commit()
