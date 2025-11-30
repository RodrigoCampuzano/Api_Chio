from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List, Optional
from app.models.usuarios import Tutorial, Bitacora
from app.schemas.usuario import TutorialCreate, TutorialRead, TutorialUpdate, MessageResponse


class TutorialController:
    def __init__(self, db: Session):
        self.db = db

    def create_tutorial(self, tutorial_data: TutorialCreate) -> TutorialRead:
        """Crear un nuevo tutorial"""
        # Verificar si ya existe un tutorial del mismo tipo
        existing_tutorial = self.db.query(Tutorial).filter(
            Tutorial.tipo == tutorial_data.tipo,
            Tutorial.activo == True
        ).first()

        if existing_tutorial:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe un tutorial activo para el tipo {tutorial_data.tipo.value}"
            )

        tutorial = Tutorial(
            tipo=tutorial_data.tipo,
            video_url=tutorial_data.video_url,
            texto_es=tutorial_data.texto_es,
            texto_tzeltal=tutorial_data.texto_tzeltal,
            texto_tzotzil=tutorial_data.texto_tzotzil
        )

        self.db.add(tutorial)
        self.db.commit()
        self.db.refresh(tutorial)

        # Registrar en bitácora
        self._log_action(None, f"Tutorial creado: {tutorial.tipo.value}")

        return TutorialRead.from_orm(tutorial)

    def get_tutorials(self, tipo: Optional[str] = None) -> List[TutorialRead]:
        """Obtener lista de tutoriales"""
        query = self.db.query(Tutorial).filter(Tutorial.activo == True)
        
        if tipo:
            query = query.filter(Tutorial.tipo == tipo)

        tutorials = query.all()
        return [TutorialRead.from_orm(tutorial) for tutorial in tutorials]

    def get_tutorial_by_id(self, tutorial_id: int) -> TutorialRead:
        """Obtener tutorial por ID"""
        tutorial = self.db.query(Tutorial).filter(Tutorial.id == tutorial_id).first()
        if not tutorial:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tutorial no encontrado"
            )
        return TutorialRead.from_orm(tutorial)

    def get_tutorial_by_type(self, tipo: str) -> Optional[TutorialRead]:
        """Obtener tutorial por tipo"""
        tutorial = self.db.query(Tutorial).filter(
            Tutorial.tipo == tipo,
            Tutorial.activo == True
        ).first()

        if not tutorial:
            return None

        return TutorialRead.from_orm(tutorial)

    def update_tutorial(self, tutorial_id: int, tutorial_data: TutorialUpdate) -> TutorialRead:
        """Actualizar tutorial"""
        tutorial = self.db.query(Tutorial).filter(Tutorial.id == tutorial_id).first()
        if not tutorial:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tutorial no encontrado"
            )

        # Actualizar campos
        update_data = tutorial_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(tutorial, field, value)

        self.db.commit()
        self.db.refresh(tutorial)

        # Registrar en bitácora
        self._log_action(None, f"Tutorial actualizado: {tutorial.tipo.value}")

        return TutorialRead.from_orm(tutorial)

    def delete_tutorial(self, tutorial_id: int) -> MessageResponse:
        """Eliminar tutorial (desactivar)"""
        tutorial = self.db.query(Tutorial).filter(Tutorial.id == tutorial_id).first()
        if not tutorial:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tutorial no encontrado"
            )

        # Desactivar en lugar de eliminar
        tutorial.activo = False
        self.db.commit()

        # Registrar en bitácora
        self._log_action(None, f"Tutorial desactivado: {tutorial.tipo.value}")

        return MessageResponse(message="Tutorial desactivado exitosamente")

    def get_tutorials_by_language(self, idioma: str) -> List[TutorialRead]:
        """Obtener tutoriales disponibles para un idioma específico"""
        if idioma == "es":
            tutorials = self.db.query(Tutorial).filter(
                Tutorial.activo == True,
                Tutorial.texto_es.isnot(None)
            ).all()
        elif idioma == "tzeltal":
            tutorials = self.db.query(Tutorial).filter(
                Tutorial.activo == True,
                Tutorial.texto_tzeltal.isnot(None)
            ).all()
        elif idioma == "tzotzil":
            tutorials = self.db.query(Tutorial).filter(
                Tutorial.activo == True,
                Tutorial.texto_tzotzil.isnot(None)
            ).all()
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Idioma no soportado. Idiomas disponibles: es, tzeltal, tzotzil"
            )

        return [TutorialRead.from_orm(tutorial) for tutorial in tutorials]

    def _log_action(self, user_id: Optional[int], action: str):
        """Registrar acción en bitácora"""
        bitacora = Bitacora(
            id_usuario=user_id,
            accion=action
        )
        self.db.add(bitacora)
        self.db.commit()
