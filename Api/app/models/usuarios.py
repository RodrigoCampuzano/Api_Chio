
from sqlalchemy import Column, Integer, String, DateTime, Enum, Text, Boolean, Date, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class TipoUsuario(str, enum.Enum):
    administrador = "administrador"
    medico = "medico"
    paciente = "paciente"


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    correo = Column(String(100), unique=True, nullable=False, index=True)
    contrasena = Column(String(255), nullable=False)
    tipo: TipoUsuario = Column(Enum(TipoUsuario), nullable=False)
    cedula_profesional = Column(String(50), nullable=True)  # Solo para médicos
    curp = Column(String(18), nullable=True)  # Solo para pacientes
    num_expediente = Column(String(50), nullable=True)  # Solo para pacientes
    creado_en = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones
    pacientes_asignados = relationship("MedicoPaciente", foreign_keys="MedicoPaciente.id_medico", back_populates="medico")
    recetas_emitidas = relationship("Receta", foreign_keys="Receta.id_medico", back_populates="medico")
    recetas_recibidas = relationship("Receta", foreign_keys="Receta.id_paciente", back_populates="paciente")
    acciones_bitacora = relationship("Bitacora", back_populates="usuario")


class MedicoPaciente(Base):
    __tablename__ = "medico_paciente"

    id = Column(Integer, primary_key=True, index=True)
    id_medico = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    id_paciente = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    fecha_asignacion = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones
    medico = relationship("Usuario", foreign_keys=[id_medico], back_populates="pacientes_asignados")
    paciente = relationship("Usuario", foreign_keys=[id_paciente])


class Receta(Base):
    __tablename__ = "recetas"

    id = Column(Integer, primary_key=True, index=True)
    id_medico = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    id_paciente = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    archivo_pdf = Column(Text, nullable=False)  # URL o ruta del archivo
    fecha_emision = Column(Date, server_default=func.current_date())

    # Relaciones
    medico = relationship("Usuario", foreign_keys=[id_medico], back_populates="recetas_emitidas")
    paciente = relationship("Usuario", foreign_keys=[id_paciente], back_populates="recetas_recibidas")


class TipoTutorial(str, enum.Enum):
    OFTALMICO = "oftalmico"
    TOPICA = "topica"
    ORAL = "oral"


class Tutorial(Base):
    __tablename__ = "tutoriales"

    id = Column(Integer, primary_key=True, index=True)
    tipo: TipoTutorial = Column(Enum(TipoTutorial), nullable=False)
    video_url = Column(Text, nullable=False)
    texto_es = Column(Text, nullable=False)
    texto_tzeltal = Column(Text, nullable=True)
    texto_tzotzil = Column(Text, nullable=True)
    activo = Column(Boolean, default=True)


class Bitacora(Base):
    __tablename__ = "bitacora"

    id = Column(Integer, primary_key=True, index=True)
    id_usuario = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)
    accion = Column(Text, nullable=False)
    fecha = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones
    usuario = relationship("Usuario", back_populates="acciones_bitacora")
