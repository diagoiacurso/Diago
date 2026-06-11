from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


class SalaBase(BaseModel):
    """Schema base para Sala con validaciones comunes."""
    nombre: str = Field(..., min_length=1, max_length=100, description="Nombre de la sala")
    descripcion: Optional[str] = Field(None, max_length=500, description="Descripción de la sala")
    capacidad: int = Field(..., ge=1, le=500, description="Capacidad máxima de personas")
    ubicacion: str = Field(..., min_length=1, max_length=200, description="Ubicación de la sala")
    equipamiento: Optional[str] = Field(None, max_length=500, description="Equipamiento disponible")
    disponible: bool = Field(default=True, description="Disponibilidad de la sala")
    precio_hora: float = Field(..., ge=0, le=10000, description="Precio por hora")

    @validator('nombre')
    def nombre_no_vacio(cls, v):
        if not v or not v.strip():
            raise ValueError('El nombre no puede estar vacío')
        return v.strip()

    @validator('ubicacion')
    def ubicacion_no_vacia(cls, v):
        if not v or not v.strip():
            raise ValueError('La ubicación no puede estar vacía')
        return v.strip()

    @validator('precio_hora')
    def precio_no_negativo(cls, v):
        if v < 0:
            raise ValueError('El precio por hora no puede ser negativo')
        return v

    @validator('capacidad')
    def capacidad_valida(cls, v):
        if v < 1 or v > 500:
            raise ValueError('La capacidad debe estar entre 1 y 500 personas')
        return v


class SalaCreate(SalaBase):
    """Schema para crear una nueva Sala."""
    pass


class SalaUpdate(BaseModel):
    """Schema para actualizar una Sala (todos los campos opcionales)."""
    nombre: Optional[str] = Field(None, min_length=1, max_length=100)
    descripcion: Optional[str] = Field(None, max_length=500)
    capacidad: Optional[int] = Field(None, ge=1, le=500)
    ubicacion: Optional[str] = Field(None, min_length=1, max_length=200)
    equipamiento: Optional[str] = Field(None, max_length=500)
    disponible: Optional[bool] = None
    precio_hora: Optional[float] = Field(None, ge=0, le=10000)

    @validator('precio_hora')
    def precio_no_negativo(cls, v):
        if v is not None and v < 0:
            raise ValueError('El precio por hora no puede ser negativo')
        return v

    @validator('capacidad')
    def capacidad_valida(cls, v):
        if v is not None and (v < 1 or v > 500):
            raise ValueError('La capacidad debe estar entre 1 y 500 personas')
        return v


class SalaResponse(SalaBase):
    """Schema para respuesta de Sala (incluye campos auto-generados)."""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True  # Para SQLAlchemy


class SalaListResponse(BaseModel):
    """Schema para respuesta de lista de Salas."""
    salas: list[SalaResponse]
    total: int
    filters_applied: dict = {}