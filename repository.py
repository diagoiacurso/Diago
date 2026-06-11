from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from models import Sala
from typing import List, Optional


class SalaRepository:
    """
    Repositorio para operaciones de acceso a datos de Sala.
    
    Implementa el patrón Repository para abstraer la lógica de acceso
    a la base de datos.
    """

    @staticmethod
    def crear(db: Session, sala_data: dict) -> Sala:
        """
        Crea una nueva sala en la base de datos.
        
        Args:
            db: Sesión de SQLAlchemy
            sala_data: Diccionario con datos de la sala
            
        Returns:
            Sala: Objeto Sala creado
            
        Raises:
            IntegrityError: Si el nombre ya existe (violación de unicidad)
        """
        sala = Sala(**sala_data)
        db.add(sala)
        try:
            db.commit()
            db.refresh(sala)
            return sala
        except IntegrityError as e:
            db.rollback()
            if "unique constraint failed" in str(e).lower() or "unique" in str(e).lower():
                raise ValueError(f"El nombre '{sala_data.get('nombre')}' ya existe")
            raise

    @staticmethod
    def obtener_por_id(db: Session, sala_id: int) -> Optional[Sala]:
        """
        Obtiene una sala por su ID.
        
        Args:
            db: Sesión de SQLAlchemy
            sala_id: ID de la sala
            
        Returns:
            Sala: Objeto Sala o None si no existe
        """
        return db.query(Sala).filter(Sala.id == sala_id).first()

    @staticmethod
    def obtener_por_nombre(db: Session, nombre: str) -> Optional[Sala]:
        """
        Obtiene una sala por su nombre.
        
        Args:
            db: Sesión de SQLAlchemy
            nombre: Nombre de la sala
            
        Returns:
            Sala: Objeto Sala o None si no existe
        """
        return db.query(Sala).filter(Sala.nombre == nombre).first()

    @staticmethod
    def obtener_todas(
        db: Session,
        disponible: Optional[bool] = None,
        capacidad_minima: Optional[int] = None,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[List[Sala], int]:
        """
        Obtiene todas las salas con filtros opcionales.
        
        Args:
            db: Sesión de SQLAlchemy
            disponible: Filtro por disponibilidad (opcional)
            capacidad_minima: Filtro por capacidad mínima (opcional)
            skip: Número de registros a saltar (paginación)
            limit: Número máximo de registros a retornar
            
        Returns:
            tuple: (Lista de Salas, Total de registros)
        """
        query = db.query(Sala)

        if disponible is not None:
            query = query.filter(Sala.disponible == disponible)

        if capacidad_minima is not None:
            query = query.filter(Sala.capacidad >= capacidad_minima)

        total = query.count()
        salas = query.offset(skip).limit(limit).all()

        return salas, total

    @staticmethod
    def actualizar(db: Session, sala_id: int, sala_data: dict) -> Optional[Sala]:
        """
        Actualiza una sala existente.
        
        Args:
            db: Sesión de SQLAlchemy
            sala_id: ID de la sala a actualizar
            sala_data: Diccionario con datos a actualizar
            
        Returns:
            Sala: Objeto Sala actualizado o None si no existe
            
        Raises:
            ValueError: Si el nombre duplicado intenta asignarse
        """
        sala = db.query(Sala).filter(Sala.id == sala_id).first()
        
        if not sala:
            return None

        # Validar unicidad del nombre si se intenta cambiar
        if 'nombre' in sala_data and sala_data['nombre'] != sala.nombre:
            if db.query(Sala).filter(Sala.nombre == sala_data['nombre']).first():
                raise ValueError(f"El nombre '{sala_data['nombre']}' ya existe")

        try:
            for key, value in sala_data.items():
                if value is not None:
                    setattr(sala, key, value)
            db.commit()
            db.refresh(sala)
            return sala
        except IntegrityError as e:
            db.rollback()
            if "unique constraint failed" in str(e).lower() or "unique" in str(e).lower():
                raise ValueError(f"El nombre '{sala_data.get('nombre')}' ya existe")
            raise

    @staticmethod
    def eliminar(db: Session, sala_id: int) -> bool:
        """
        Elimina una sala.
        
        Args:
            db: Sesión de SQLAlchemy
            sala_id: ID de la sala a eliminar
            
        Returns:
            bool: True si fue eliminada, False si no existe
        """
        sala = db.query(Sala).filter(Sala.id == sala_id).first()
        
        if not sala:
            return False

        db.delete(sala)
        db.commit()
        return True

    @staticmethod
    def contar_total(db: Session) -> int:
        """
        Cuenta el total de salas en la base de datos.
        
        Args:
            db: Sesión de SQLAlchemy
            
        Returns:
            int: Total de salas
        """
        return db.query(Sala).count()