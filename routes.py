from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from service import SalaService
from schemas import SalaCreate, SalaUpdate, SalaResponse, SalaListResponse
from database import get_db
from typing import Optional

router = APIRouter(prefix="/api/v1/salas", tags=["salas"])


@router.get("", response_model=SalaListResponse, status_code=status.HTTP_200_OK)
async def listar_salas(
    disponible: Optional[bool] = Query(None, description="Filtrar por disponibilidad"),
    capacidad_minima: Optional[int] = Query(None, ge=1, le=500, description="Filtrar por capacidad mínima"),
    skip: int = Query(0, ge=0, description="Número de registros a saltar"),
    limit: int = Query(100, ge=1, le=1000, description="Número máximo de registros"),
    db: Session = Depends(get_db)
):
    """
    Obtiene la lista de todas las salas con filtros opcionales.
    
    **Query Parameters:**
    - `disponible` (optional): Filtrar por disponibilidad (true/false)
    - `capacidad_minima` (optional): Filtrar por capacidad mínima
    - `skip` (optional, default=0): Número de registros a saltar (paginación)
    - `limit` (optional, default=100): Número máximo de registros a retornar
    
    **Respuestas:**
    - 200 OK: Retorna lista de salas (puede estar vacía)
    """
    salas, total, filtros_aplicados = SalaService.obtener_todas_salas(
        db,
        disponible=disponible,
        capacidad_minima=capacidad_minima,
        skip=skip,
        limit=limit
    )
    
    return SalaListResponse(
        salas=salas,
        total=total,
        filters_applied=filtros_aplicados
    )


@router.get("/{sala_id}", response_model=SalaResponse, status_code=status.HTTP_200_OK)
async def obtener_sala(
    sala_id: int,
    db: Session = Depends(get_db)
):
    """
    Obtiene una sala específica por su ID.
    
    **Path Parameters:**
    - `sala_id`: ID de la sala a obtener
    
    **Respuestas:**
    - 200 OK: Retorna la sala encontrada
    - 404 Not Found: Si la sala no existe
    """
    sala = SalaService.obtener_sala(db, sala_id)
    
    if not sala:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sala con ID {sala_id} no encontrada"
        )
    
    return sala


@router.post("", response_model=SalaResponse, status_code=status.HTTP_201_CREATED)
async def crear_sala(
    sala_create: SalaCreate,
    db: Session = Depends(get_db)
):
    """
    Crea una nueva sala.
    
    **Body:**
    - `nombre` (string, required, max 100): Nombre único de la sala
    - `descripcion` (string, optional, max 500): Descripción de la sala
    - `capacidad` (integer, required, 1-500): Capacidad máxima de personas
    - `ubicacion` (string, required, max 200): Ubicación de la sala
    - `equipamiento` (string, optional, max 500): Equipamiento disponible
    - `disponible` (boolean, default true): Disponibilidad de la sala
    - `precio_hora` (float, required, 0-10000): Precio por hora
    
    **Validaciones:**
    - El nombre debe ser único
    - La capacidad debe estar entre 1 y 500
    - El precio por hora no puede ser negativo
    - La ubicación no puede estar vacía
    
    **Respuestas:**
    - 201 Created: Sala creada exitosamente
    - 409 Conflict: Si el nombre ya existe
    - 422 Unprocessable Entity: Si la validación falla
    """
    try:
        sala = SalaService.crear_sala(db, sala_create)
        return sala
    except ValueError as e:
        if "ya existe" in str(e):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(e)
            )
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Error al crear la sala: {str(e)}"
        )


@router.put("/{sala_id}", response_model=SalaResponse, status_code=status.HTTP_200_OK)
async def actualizar_sala(
    sala_id: int,
    sala_update: SalaUpdate,
    db: Session = Depends(get_db)
):
    """
    Actualiza una sala existente.
    
    **Path Parameters:**
    - `sala_id`: ID de la sala a actualizar
    
    **Body:**
    - Todos los campos son opcionales
    - Solo se actualizan los campos proporcionados
    
    **Validaciones:**
    - El nombre debe ser único (si se intenta cambiar)
    - La capacidad debe estar entre 1 y 500
    - El precio por hora no puede ser negativo
    
    **Respuestas:**
    - 200 OK: Sala actualizada exitosamente
    - 404 Not Found: Si la sala no existe
    - 409 Conflict: Si el nombre ya existe
    - 422 Unprocessable Entity: Si la validación falla
    """
    try:
        sala = SalaService.actualizar_sala(db, sala_id, sala_update)
        
        if not sala:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Sala con ID {sala_id} no encontrada"
            )
        
        return sala
    except ValueError as e:
        if "ya existe" in str(e):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(e)
            )
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Error al actualizar la sala: {str(e)}"
        )


@router.delete("/{sala_id}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_sala(
    sala_id: int,
    db: Session = Depends(get_db)
):
    """
    Elimina una sala.
    
    **Path Parameters:**
    - `sala_id`: ID de la sala a eliminar
    
    **Respuestas:**
    - 204 No Content: Sala eliminada exitosamente
    - 404 Not Found: Si la sala no existe
    """
    eliminar = SalaService.eliminar_sala(db, sala_id)
    
    if not eliminar:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sala con ID {sala_id} no encontrada"
        )
    
    return None