from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.usuarios import Usuario
from app.schemas.usuario import TokenData
import os

# Configuración de seguridad
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica si la contraseña coincide con el hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Genera el hash de la contraseña, truncando a 72 bytes para bcrypt."""
    # bcrypt solo usa los primeros 72 bytes; truncamos para evitar errores en algunos backends
    if not isinstance(password, str):
        password = str(password)
    # Truncar a 72 bytes en UTF-8 de forma segura
    truncated = password.encode("utf-8")[:72]
    safe_password = truncated.decode("utf-8", errors="ignore")
    return pwd_context.hash(safe_password)


def authenticate_user(db: Session, correo: str, password: str) -> Optional[Usuario]:
    """Autentica un usuario con correo y contraseña"""
    user = db.query(Usuario).filter(Usuario.correo == correo).first()
    if not user:
        return None
    if not verify_password(password, str(user.contrasena)):
        return None
    return user


def authenticate_patient(db: Session, correo: str, num_expediente: str) -> Optional[Usuario]:
    """Autentica un paciente con correo y número de expediente"""
    user = db.query(Usuario).filter(
        Usuario.correo == correo,
        Usuario.num_expediente == num_expediente,
        Usuario.tipo == "paciente"
    ).first()
    return user


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Crea un token JWT"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    """Obtiene el usuario actual desde el token JWT"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        correo: str = payload.get("sub")
        if correo is None:
            raise credentials_exception
        token_data = TokenData(correo=correo)
    except JWTError:
        raise credentials_exception
    
    user = db.query(Usuario).filter(Usuario.correo == token_data.correo).first()
    if user is None:
        raise credentials_exception
    return user


def get_current_medico(current_user: Usuario = Depends(get_current_user)):
    """Verifica que el usuario actual sea un médico"""
    if current_user.tipo != "medico":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions. Medical role required."
        )
    return current_user


def get_current_admin(current_user: Usuario = Depends(get_current_user)):
    """Verifica que el usuario actual sea un administrador"""
    if current_user.tipo != "administrador":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions. Administrator role required."
        )
    return current_user


def get_current_patient(current_user: Usuario = Depends(get_current_user)):
    """Verifica que el usuario actual sea un paciente"""
    if current_user.tipo != "paciente":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions. Patient role required."
        )
    return current_user
