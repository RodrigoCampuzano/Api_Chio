from sqlalchemy.orm import Session
from sqlalchemy import and_
from fastapi import HTTPException, status
from typing import List, Optional
from app.models.usuarios import Usuario, MedicoPaciente, Bitacora
from app.schemas.usuario import MedicoPacienteCreate, MedicoPacienteRead, UsuarioRead, MessageResponse


class PacienteController:
    def __init__(self, db: Session):
        self.db = db

    def assign_patient_to_doctor(self, medico_id: int, paciente_data: MedicoPacienteCreate) -> MedicoPacienteRead:
        """Asignar paciente a médico"""
        # Verificar que el médico existe
        medico = self.db.query(Usuario).filter(
            Usuario.id == medico_id,
            Usuario.tipo == "medico"
        ).first()
        if not medico:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Médico no encontrado"
            )

        # Verificar que el paciente existe
        paciente = self.db.query(Usuario).filter(
            Usuario.id == paciente_data.id_paciente,
            Usuario.tipo == "paciente"
        ).first()
        if not paciente:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Paciente no encontrado"
            )

        # Verificar si ya existe la asignación
        existing_assignment = self.db.query(MedicoPaciente).filter(
            and_(
                MedicoPaciente.id_medico == medico_id,
                MedicoPaciente.id_paciente == paciente_data.id_paciente
            )
        ).first()

        if existing_assignment:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El paciente ya está asignado a este médico"
            )

        # Verificar si el paciente está asignado a otro médico
        other_medico_assignment = self.db.query(MedicoPaciente).filter(
            MedicoPaciente.id_paciente == paciente_data.id_paciente,
            MedicoPaciente.id_medico != medico_id
        ).first()

        if other_medico_assignment:
            # Si el paciente ya está asignado a otro médico, permitir la vinculación
            # (según el requerimiento HU03)
            pass

        # Crear la asignación
        assignment = MedicoPaciente(
            id_medico=medico_id,
            id_paciente=paciente_data.id_paciente
        )

        self.db.add(assignment)
        self.db.commit()
        self.db.refresh(assignment)

        # Registrar en bitácora
        self._log_action(medico_id, f"Paciente {paciente.nombre} asignado al médico")

        return MedicoPacienteRead.from_orm(assignment)

    def get_doctor_patients(self, medico_id: int) -> List[MedicoPacienteRead]:
        """Obtener lista de pacientes asignados a un médico"""
        assignments = self.db.query(MedicoPaciente).filter(
            MedicoPaciente.id_medico == medico_id
        ).all()
        return [MedicoPacienteRead.from_orm(assignment) for assignment in assignments]

    def remove_patient_from_doctor(self, medico_id: int, paciente_id: int) -> MessageResponse:
        """Eliminar paciente de la lista del médico"""
        assignment = self.db.query(MedicoPaciente).filter(
            and_(
                MedicoPaciente.id_medico == medico_id,
                MedicoPaciente.id_paciente == paciente_id
            )
        ).first()

        if not assignment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Asignación médico-paciente no encontrada"
            )

        # Obtener información del paciente para la bitácora
        paciente = self.db.query(Usuario).filter(Usuario.id == paciente_id).first()
        paciente_nombre = paciente.nombre if paciente else "Paciente desconocido"

        # Registrar en bitácora
        self._log_action(medico_id, f"Paciente {paciente_nombre} eliminado de la lista")

        self.db.delete(assignment)
        self.db.commit()

        return MessageResponse(message="Paciente eliminado exitosamente de la lista")

    def get_patient_by_id(self, paciente_id: int) -> UsuarioRead:
        """Obtener información de un paciente específico"""
        paciente = self.db.query(Usuario).filter(
            Usuario.id == paciente_id,
            Usuario.tipo == "paciente"
        ).first()

        if not paciente:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Paciente no encontrado"
            )

        return UsuarioRead.from_orm(paciente)

    def search_patient_by_email(self, correo: str) -> Optional[UsuarioRead]:
        """Buscar paciente por correo electrónico"""
        paciente = self.db.query(Usuario).filter(
            Usuario.correo == correo,
            Usuario.tipo == "paciente"
        ).first()

        if not paciente:
            return None

        return UsuarioRead.from_orm(paciente)

    def search_patient_by_expediente(self, num_expediente: str) -> Optional[UsuarioRead]:
        """Buscar paciente por número de expediente"""
        paciente = self.db.query(Usuario).filter(
            Usuario.num_expediente == num_expediente,
            Usuario.tipo == "paciente"
        ).first()

        if not paciente:
            return None

        return UsuarioRead.from_orm(paciente)

    def _log_action(self, user_id: int, action: str):
        """Registrar acción en bitácora"""
        bitacora = Bitacora(
            id_usuario=user_id,
            accion=action
        )
        self.db.add(bitacora)
        self.db.commit()
