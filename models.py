from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class Sala(Base):
    """
    Modelo de base de datos para Salas de Reuniones.
    
    Atributos:
        id: Identificador único (PK, auto-increment)
        nombre: Nombre único de la sala (máx 100 caracteres)
        descripcion: Descripción opcional (máx 500 caracteres)
        capacidad: Capacidad máxima de personas (1-500)
        ubicacion: Ubicación de la sala (máx 200 caracteres)
        equipamiento: Equipamiento disponible (máx 500 caracteres)
        disponible: Indica si la sala está disponible
        precio_hora: Precio por hora de uso
        created_at: Fecha y hora de creación
        updated_at: Fecha y hora de última actualización
    """
    __tablename__ = "salas"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nombre = Column(String(100), unique=True, nullable=False, index=True)
    descripcion = Column(String(500), nullable=True)
    capacidad = Column(Integer, nullable=False)
    ubicacion = Column(String(200), nullable=False)
    equipamiento = Column(String(500), nullable=True)
    disponible = Column(Boolean, default=True, nullable=False)
    precio_hora = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Sala(id={self.id}, nombre='{self.nombre}', capacidad={self.capacidad})>"