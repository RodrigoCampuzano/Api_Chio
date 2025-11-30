from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime, date
from app.models.usuarios import TipoUsuario, TipoTutorial


# Schemas para Usuario
class UsuarioBase(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=100)
    correo: EmailStr = Field(..., max_length=100)


class UsuarioCreate(UsuarioBase):
    contrasena: str = Field(..., min_length=6)
    tipo: TipoUsuario
    cedula_profesional: Optional[str] = Field(None, max_length=50)
    curp: Optional[str] = Field(None, max_length=18)
    num_expediente: Optional[str] = Field(None, max_length=50)


class UsuarioLogin(BaseModel):
    correo: EmailStr
    contrasena: str


class UsuarioLoginPaciente(BaseModel):
    correo: EmailStr
    num_expediente: str


class UsuarioRead(UsuarioBase):
    id: int
    tipo: TipoUsuario
    cedula_profesional: Optional[str]
    curp: Optional[str]
    num_expediente: Optional[str]
    creado_en: datetime

    class Config:
        from_attributes = True


class UsuarioUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=1, max_length=100)
    correo: Optional[EmailStr] = Field(None, max_length=100)
    cedula_profesional: Optional[str] = Field(None, max_length=50)
    curp: Optional[str] = Field(None, max_length=18)
    num_expediente: Optional[str] = Field(None, max_length=50)


# Schemas para MedicoPaciente
class MedicoPacienteCreate(BaseModel):
    id_paciente: int


class MedicoPacienteRead(BaseModel):
    id: int
    id_medico: int
    id_paciente: int
    fecha_asignacion: datetime
    paciente: UsuarioRead

    class Config:
        from_attributes = True


# Schemas para Receta
class RecetaCreate(BaseModel):
    id_paciente: int


class RecetaRead(BaseModel):
    id: int
    id_medico: int
    id_paciente: int
    archivo_pdf: str
    fecha_emision: date
    medico: UsuarioRead
    paciente: UsuarioRead

    class Config:
        from_attributes = True


# Schemas para Tutorial
class TutorialCreate(BaseModel):
    tipo: TipoTutorial
    video_url: str
    texto_es: str
    texto_tzeltal: Optional[str] = None
    texto_tzotzil: Optional[str] = None


class TutorialRead(BaseModel):
    id: int
    tipo: TipoTutorial
    video_url: str
    texto_es: str
    texto_tzeltal: Optional[str]
    texto_tzotzil: Optional[str]
    activo: bool

    class Config:
        from_attributes = True


class TutorialUpdate(BaseModel):
    video_url: Optional[str] = None
    texto_es: Optional[str] = None
    texto_tzeltal: Optional[str] = None
    texto_tzotzil: Optional[str] = None
    activo: Optional[bool] = None


# Schemas para Bitacora
class BitacoraCreate(BaseModel):
    accion: str


class BitacoraRead(BaseModel):
    id: int
    id_usuario: Optional[int]
    accion: str
    fecha: datetime
    usuario: Optional[UsuarioRead]

    class Config:
        from_attributes = True


# Schemas para respuestas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    correo: Optional[str] = None


class MessageResponse(BaseModel):
    message: str


class ErrorResponse(BaseModel):
    detail: str
