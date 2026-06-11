from sqlalchemy.orm import Session
from repository import SalaRepository
from schemas import SalaCreate, SalaUpdate, SalaResponse
from typing import List, Optional, Tuple


class SalaService:
    """
    Servicio de lógica de negocio para Sala.
    
    Implementa la lógica de negocio, validaciones y orquestación
    entre el repositorio y los endpoints.
    """

    @staticmethod
    def crear_sala(db: Session, sala_create: SalaCreate) -> SalaResponse:
        """
        Crea una nueva sala con validaciones de negocio.
        
        Args:
            db: Sesión de SQLAlchemy
            sala_create: Schema con datos de la sala a crear
            
        Returns:
            SalaResponse: Sala creada
            
        Raises:
            ValueError: Si el nombre ya existe o hay error de validación
        """
        sala_data = sala_create.dict()
        
        # Verificar que el nombre no exista
        sala_existente = SalaRepository.obtener_por_nombre(db, sala_data['nombre'])
        if sala_existente:
            raise ValueError(f"El nombre '{sala_data['nombre']}' ya existe")
        
        sala = SalaRepository.crear(db, sala_data)
        return SalaResponse.from_orm(sala)

    @staticmethod
    def obtener_sala(db: Session, sala_id: int) -> Optional[SalaResponse]:
        """
        Obtiene una sala por ID.
        
        Args:
            db: Sesión de SQLAlchemy
            sala_id: ID de la sala
            
        Returns:
            SalaResponse: Sala encontrada o None
        """
        sala = SalaRepository.obtener_por_id(db, sala_id)
        return SalaResponse.from_orm(sala) if sala else None

    @staticmethod
    def obtener_todas_salas(
        db: Session,
        disponible: Optional[bool] = None,
        capacidad_minima: Optional[int] = None,
        skip: int = 0,
        limit: int = 100
    ) -> Tuple[List[SalaResponse], int, dict]:
        """
        Obtiene todas las salas con filtros opcionales.
        
        Args:
            db: Sesión de SQLAlchemy
            disponible: Filtro por disponibilidad (opcional)
            capacidad_minima: Filtro por capacidad mínima (opcional)
            skip: Número de registros a saltar
            limit: Número máximo de registros
            
        Returns:
            Tuple: (Lista de SalaResponse, Total, Filtros aplicados)
        """
        salas, total = SalaRepository.obtener_todas(
            db,
            disponible=disponible,
            capacidad_minima=capacidad_minima,
            skip=skip,
            limit=limit
        )
        
        salas_response = [SalaResponse.from_orm(sala) for sala in salas]
        
        filtros_aplicados = {}
        if disponible is not None:
            filtros_aplicados['disponible'] = disponible
        if capacidad_minima is not None:
            filtros_aplicados['capacidad_minima'] = capacidad_minima
        
        return salas_response, total, filtros_aplicados

    @staticmethod
    def actualizar_sala(db: Session, sala_id: int, sala_update: SalaUpdate) -> Optional[SalaResponse]:
        """
        Actualiza una sala existente.
        
        Args:
            db: Sesión de SQLAlchemy
            sala_id: ID de la sala a actualizar
            sala_update: Schema con datos a actualizar
            
        Returns:
            SalaResponse: Sala actualizada o None si no existe
            
        Raises:
            ValueError: Si hay error de validación (ej: nombre duplicado)
        """
        # Obtener sala existente
        sala_existente = SalaRepository.obtener_por_id(db, sala_id)
        if not sala_existente:
            return None
        
        # Preparar datos para actualizar (excluir None)
        sala_data = sala_update.dict(exclude_unset=True)
        
        # Validaciones de negocio
        if 'nombre' in sala_data and sala_data['nombre'] != sala_existente.nombre:
            sala_con_nombre = SalaRepository.obtener_por_nombre(db, sala_data['nombre'])
            if sala_con_nombre:
                raise ValueError(f"El nombre '{sala_data['nombre']}' ya existe")
        
        # Actualizar
        sala_actualizada = SalaRepository.actualizar(db, sala_id, sala_data)
        return SalaResponse.from_orm(sala_actualizada) if sala_actualizada else None

    @staticmethod
    def eliminar_sala(db: Session, sala_id: int) -> bool:
        """
        Elimina una sala.
        
        Args:
            db: Sesión de SQLAlchemy
            sala_id: ID de la sala a eliminar
            
        Returns:
            bool: True si fue eliminada, False si no existe
        """
        return SalaRepository.eliminar(db, sala_id)

    @staticmethod
    def validar_disponibilidad_nombre(db: Session, nombre: str, excluir_id: Optional[int] = None) -> bool:
        """
        Valida si un nombre está disponible (no existe).
        
        Args:
            db: Sesión de SQLAlchemy
            nombre: Nombre a validar
            excluir_id: ID a excluir de la búsqueda (para actualizaciones)
            
        Returns:
            bool: True si el nombre está disponible
        """
        sala = SalaRepository.obtener_por_nombre(db, nombre)
        if sala is None:
            return True
        if excluir_id is not None and sala.id == excluir_id:
            return True
        return False