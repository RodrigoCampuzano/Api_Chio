from sqlalchemy.orm import Session
from sqlalchemy import and_
from fastapi import HTTPException, status, UploadFile, File
from typing import List, Optional
import os
import shutil
import uuid
from datetime import datetime, date
from app.models.usuarios import Usuario, MedicoPaciente, Receta, Bitacora
from app.schemas.usuario import RecetaCreate, RecetaRead, MessageResponse
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication


class RecetaController:
    def __init__(self, db: Session):
        self.db = db
        self.upload_dir = "uploads/recetas"
        os.makedirs(self.upload_dir, exist_ok=True)

    def upload_prescription(self, medico_id: int, paciente_id: int, file: UploadFile = File(...)) -> RecetaRead:
        """Cargar receta del día para un paciente"""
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
            Usuario.id == paciente_id,
            Usuario.tipo == "paciente"
        ).first()
        if not paciente:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Paciente no encontrado"
            )

        # Verificar que el médico tiene asignado al paciente
        assignment = self.db.query(MedicoPaciente).filter(
            and_(
                MedicoPaciente.id_medico == medico_id,
                MedicoPaciente.id_paciente == paciente_id
            )
        ).first()

        if not assignment:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tiene permisos para cargar recetas para este paciente"
            )

        # Verificar que el archivo es PDF
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Solo se permiten archivos PDF"
            )

        # Verificar tamaño del archivo (5MB máximo)
        file_content = file.file.read()
        if len(file_content) > 5 * 1024 * 1024:  # 5MB
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El archivo no debe exceder los 5MB"
            )

        # Verificar si ya existe una receta para hoy
        today = date.today()
        existing_prescription = self.db.query(Receta).filter(
            and_(
                Receta.id_medico == medico_id,
                Receta.id_paciente == paciente_id,
                Receta.fecha_emision == today
            )
        ).first()

        if existing_prescription:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ya existe una receta para este paciente hoy"
            )

        # Generar nombre único para el archivo
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(self.upload_dir, unique_filename)

        # Guardar archivo
        with open(file_path, "wb") as buffer:
            buffer.write(file_content)

        # Crear registro de receta
        receta = Receta(
            id_medico=medico_id,
            id_paciente=paciente_id,
            archivo_pdf=file_path,
            fecha_emision=today
        )

        self.db.add(receta)
        self.db.commit()
        self.db.refresh(receta)

        # Registrar en bitácora
        self._log_action(medico_id, f"Receta cargada para paciente {paciente.nombre}")

        return RecetaRead.from_orm(receta)

    def get_patient_prescriptions(self, paciente_id: int, medico_id: Optional[int] = None) -> List[RecetaRead]:
        """Obtener recetas de un paciente"""
        query = self.db.query(Receta).filter(Receta.id_paciente == paciente_id)
        
        if medico_id:
            query = query.filter(Receta.id_medico == medico_id)

        recetas = query.all()
        return [RecetaRead.from_orm(receta) for receta in recetas]

    def get_today_prescription(self, paciente_id: int, medico_id: Optional[int] = None) -> Optional[RecetaRead]:
        """Obtener receta del día actual para un paciente"""
        today = date.today()
        query = self.db.query(Receta).filter(
            and_(
                Receta.id_paciente == paciente_id,
                Receta.fecha_emision == today
            )
        )
        
        if medico_id:
            query = query.filter(Receta.id_medico == medico_id)

        receta = query.first()
        return RecetaRead.from_orm(receta) if receta else None

    def get_prescription_by_id(self, receta_id: int) -> RecetaRead:
        """Obtener receta por ID"""
        receta = self.db.query(Receta).filter(Receta.id == receta_id).first()
        if not receta:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Receta no encontrada"
            )
        return RecetaRead.from_orm(receta)

    def delete_prescription(self, receta_id: int, user_id: int) -> MessageResponse:
        """Eliminar receta"""
        receta = self.db.query(Receta).filter(Receta.id == receta_id).first()
        if not receta:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Receta no encontrada"
            )

        # Verificar permisos (solo el médico que la creó puede eliminarla)
        if receta.id_medico != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tiene permisos para eliminar esta receta"
            )

        # Eliminar archivo físico
        if os.path.exists(receta.archivo_pdf):
            os.remove(receta.archivo_pdf)

        # Registrar en bitácora
        self._log_action(user_id, f"Receta eliminada: ID {receta_id}")

        self.db.delete(receta)
        self.db.commit()

        return MessageResponse(message="Receta eliminada exitosamente")

    def send_prescription_email(self, receta_id: int) -> MessageResponse:
        """Enviar receta por correo electrónico"""
        receta = self.db.query(Receta).filter(Receta.id == receta_id).first()
        if not receta:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Receta no encontrada"
            )

        # Obtener información del paciente
        paciente = self.db.query(Usuario).filter(Usuario.id == receta.id_paciente).first()
        if not paciente:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Paciente no encontrado"
            )

        try:
            # Configurar correo (estos valores deberían estar en variables de entorno)
            smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
            smtp_port = int(os.getenv("SMTP_PORT", "587"))
            email_user = os.getenv("EMAIL_USER", "")
            email_password = os.getenv("EMAIL_PASSWORD", "")

            if not email_user or not email_password:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Configuración de correo no disponible"
                )

            # Crear mensaje
            msg = MIMEMultipart()
            msg['From'] = email_user
            msg['To'] = paciente.correo
            msg['Subject'] = f"Receta del día - {receta.fecha_emision}"

            # Cuerpo del mensaje
            body = f"""
            Estimado/a {paciente.nombre},

            Adjunto encontrará su receta del día {receta.fecha_emision}.

            Por favor, consulte con su médico si tiene alguna pregunta.

            Saludos cordiales,
            Sistema Chiio
            """
            msg.attach(MIMEText(body, 'plain'))

            # Adjuntar archivo PDF
            with open(receta.archivo_pdf, "rb") as attachment:
                part = MIMEApplication(attachment.read(), _subtype="pdf")
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename=receta_{receta.fecha_emision}.pdf'
                )
                msg.attach(part)

            # Enviar correo
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(email_user, email_password)
            text = msg.as_string()
            server.sendmail(email_user, paciente.correo, text)
            server.quit()

            # Registrar en bitácora
            self._log_action(receta.id_medico, f"Receta enviada por correo a {paciente.nombre}")

            return MessageResponse(message="Receta enviada exitosamente por correo")

        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al enviar correo: {str(e)}"
            )

    def _log_action(self, user_id: int, action: str):
        """Registrar acción en bitácora"""
        bitacora = Bitacora(
            id_usuario=user_id,
            accion=action
        )
        self.db.add(bitacora)
        self.db.commit()
