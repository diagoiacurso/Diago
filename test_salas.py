import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from main import app
from database import get_db, Base
from models import Sala
from datetime import datetime

# Configurar base de datos de prueba
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


@pytest.fixture(autouse=True)
def cleanup_db():
    """Limpia la base de datos después de cada test."""
    yield
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


class TestCrearSala:
    """Tests para crear una sala válida."""

    def test_crear_sala_valida(self):
        """
        Scenario: Crear una sala válida
        Given: Datos de una sala válida
        When: Se envía POST /api/v1/salas
        Then: Se retorna 201 Created con la sala creada
        """
        sala_data = {
            "nombre": "Sala de Conferencias A",
            "descripcion": "Sala grande para conferencias",
            "capacidad": 50,
            "ubicacion": "Piso 2, Ala Norte",
            "equipamiento": "proyector, pizarra, videoconferencia",
            "disponible": True,
            "precio_hora": 100.0
        }

        response = client.post("/api/v1/salas", json=sala_data)

        assert response.status_code == 201
        data = response.json()
        assert data["nombre"] == sala_data["nombre"]
        assert data["capacidad"] == sala_data["capacidad"]
        assert data["ubicacion"] == sala_data["ubicacion"]
        assert data["precio_hora"] == sala_data["precio_hora"]
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    def test_crear_sala_nombre_duplicado(self):
        """
        Scenario: Intentar crear una sala con nombre duplicado
        Given: Una sala ya existe con nombre "Sala A"
        When: Se intenta crear otra sala con el mismo nombre
        Then: Se retorna 409 Conflict
        """
        sala_data = {
            "nombre": "Sala Duplicada",
            "capacidad": 20,
            "ubicacion": "Piso 1",
            "precio_hora": 50.0
        }

        # Crear primera sala
        response1 = client.post("/api/v1/salas", json=sala_data)
        assert response1.status_code == 201

        # Intentar crear sala con mismo nombre
        response2 = client.post("/api/v1/salas", json=sala_data)
        assert response2.status_code == 409
        assert "ya existe" in response2.json()["detail"].lower()

    def test_crear_sala_capacidad_invalida(self):
        """
        Scenario: Intentar crear una sala con capacidad inválida
        When: La capacidad es menor a 1 o mayor a 500
        Then: Se retorna 422 Unprocessable Entity
        """
        # Capacidad menor a 1
        sala_data = {
            "nombre": "Sala Pequeña",
            "capacidad": 0,
            "ubicacion": "Piso 1",
            "precio_hora": 50.0
        }

        response = client.post("/api/v1/salas", json=sala_data)
        assert response.status_code == 422

        # Capacidad mayor a 500
        sala_data["capacidad"] = 501
        response = client.post("/api/v1/salas", json=sala_data)
        assert response.status_code == 422

    def test_crear_sala_precio_negativo(self):
        """
        Scenario: Intentar crear una sala con precio negativo
        When: Se proporciona un precio menor a 0
        Then: Se retorna 422 Unprocessable Entity
        """
        sala_data = {
            "nombre": "Sala Gratuita",
            "capacidad": 20,
            "ubicacion": "Piso 1",
            "precio_hora": -10.0
        }

        response = client.post("/api/v1/salas", json=sala_data)
        assert response.status_code == 422

    def test_crear_sala_sin_ubicacion(self):
        """
        Scenario: Intentar crear una sala sin ubicación
        When: El campo ubicación está vacío
        Then: Se retorna 422 Unprocessable Entity
        """
        sala_data = {
            "nombre": "Sala Sin Ubicación",
            "capacidad": 20,
            "ubicacion": "",
            "precio_hora": 50.0
        }

        response = client.post("/api/v1/salas", json=sala_data)
        assert response.status_code == 422


class TestObtenerSala:
    """Tests para obtener salas."""

    def test_obtener_sala_por_id(self):
        """
        Scenario: Obtener una sala específica por ID
        Given: Una sala existe en la BD
        When: Se envía GET /api/v1/salas/{id}
        Then: Se retorna 200 OK con los datos de la sala
        """
        # Crear una sala
        sala_data = {
            "nombre": "Sala de Prueba",
            "capacidad": 30,
            "ubicacion": "Piso 1",
            "precio_hora": 75.0
        }
        create_response = client.post("/api/v1/salas", json=sala_data)
        sala_id = create_response.json()["id"]

        # Obtener la sala
        response = client.get(f"/api/v1/salas/{sala_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sala_id
        assert data["nombre"] == sala_data["nombre"]

    def test_obtener_sala_no_existe(self):
        """
        Scenario: Intentar obtener una sala que no existe
        When: Se envía GET /api/v1/salas/{id} con ID inválido
        Then: Se retorna 404 Not Found
        """
        response = client.get("/api/v1/salas/99999")
        assert response.status_code == 404

    def test_listar_todas_salas(self):
        """
        Scenario: Obtener la lista de todas las salas
        Given: Varias salas existen en la BD
        When: Se envía GET /api/v1/salas
        Then: Se retorna 200 OK con array de salas
        """
        # Crear varias salas
        salas_data = [
            {"nombre": "Sala 1", "capacidad": 20, "ubicacion": "Piso 1", "precio_hora": 50.0},
            {"nombre": "Sala 2", "capacidad": 30, "ubicacion": "Piso 2", "precio_hora": 75.0},
            {"nombre": "Sala 3", "capacidad": 50, "ubicacion": "Piso 3", "precio_hora": 100.0},
        ]

        for sala_data in salas_data:
            client.post("/api/v1/salas", json=sala_data)

        # Listar todas
        response = client.get("/api/v1/salas")

        assert response.status_code == 200
        data = response.json()
        assert len(data["salas"]) == 3
        assert data["total"] == 3

    def test_listar_salas_vacio(self):
        """
        Scenario: Obtener lista de salas cuando no hay ninguna
        Given: No hay salas en la BD
        When: Se envía GET /api/v1/salas
        Then: Se retorna 200 OK con array vacío
        """
        response = client.get("/api/v1/salas")

        assert response.status_code == 200
        data = response.json()
        assert data["salas"] == []
        assert data["total"] == 0

    def test_listar_salas_con_filtro_disponible(self):
        """
        Scenario: Filtrar salas por disponibilidad
        Given: Varias salas con diferentes disponibilidades
        When: Se envía GET /api/v1/salas?disponible=true
        Then: Se retorna solo las salas disponibles
        """
        client.post("/api/v1/salas", json={
            "nombre": "Sala Disponible",
            "capacidad": 20,
            "ubicacion": "Piso 1",
            "disponible": True,
            "precio_hora": 50.0
        })

        client.post("/api/v1/salas", json={
            "nombre": "Sala No Disponible",
            "capacidad": 20,
            "ubicacion": "Piso 1",
            "disponible": False,
            "precio_hora": 50.0
        })

        response = client.get("/api/v1/salas?disponible=true")

        assert response.status_code == 200
        data = response.json()
        assert len(data["salas"]) == 1
        assert data["salas"][0]["disponible"] is True

    def test_listar_salas_con_filtro_capacidad_minima(self):
        """
        Scenario: Filtrar salas por capacidad mínima
        Given: Varias salas con diferentes capacidades
        When: Se envía GET /api/v1/salas?capacidad_minima=30
        Then: Se retorna solo las salas con capacidad >= 30
        """
        client.post("/api/v1/salas", json={
            "nombre": "Sala Pequeña",
            "capacidad": 10,
            "ubicacion": "Piso 1",
            "precio_hora": 50.0
        })

        client.post("/api/v1/salas", json={
            "nombre": "Sala Mediana",
            "capacidad": 30,
            "ubicacion": "Piso 2",
            "precio_hora": 75.0
        })

        client.post("/api/v1/salas", json={
            "nombre": "Sala Grande",
            "capacidad": 100,
            "ubicacion": "Piso 3",
            "precio_hora": 150.0
        })

        response = client.get("/api/v1/salas?capacidad_minima=30")

        assert response.status_code == 200
        data = response.json()
        assert len(data["salas"]) == 2
        assert all(sala["capacidad"] >= 30 for sala in data["salas"])


class TestActualizarSala:
    """Tests para actualizar salas."""

    def test_actualizar_sala_valida(self):
        """
        Scenario: Actualizar una sala existente
        Given: Una sala existe en la BD
        When: Se envía PUT /api/v1/salas/{id} con datos válidos
        Then: Se retorna 200 OK con la sala actualizada
        """
        # Crear sala
        sala_data = {
            "nombre": "Sala Original",
            "capacidad": 20,
            "ubicacion": "Piso 1",
            "precio_hora": 50.0
        }
        create_response = client.post("/api/v1/salas", json=sala_data)
        sala_id = create_response.json()["id"]

        # Actualizar
        update_data = {
            "capacidad": 40,
            "precio_hora": 100.0
        }
        response = client.put(f"/api/v1/salas/{sala_id}", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["capacidad"] == 40
        assert data["precio_hora"] == 100.0
        assert data["nombre"] == "Sala Original"  # No cambió

    def test_actualizar_sala_no_existe(self):
        """
        Scenario: Intentar actualizar una sala que no existe
        When: Se envía PUT /api/v1/salas/{id} con ID inválido
        Then: Se retorna 404 Not Found
        """
        response = client.put("/api/v1/salas/99999", json={"capacidad": 40})
        assert response.status_code == 404

    def test_actualizar_sala_nombre_duplicado(self):
        """
        Scenario: Intentar cambiar nombre de una sala por uno duplicado
        Given: Dos salas existen
        When: Se intenta cambiar el nombre de la sala 1 al de la sala 2
        Then: Se retorna 409 Conflict
        """
        # Crear dos salas
        sala1_response = client.post("/api/v1/salas", json={
            "nombre": "Sala 1",
            "capacidad": 20,
            "ubicacion": "Piso 1",
            "precio_hora": 50.0
        })
        sala1_id = sala1_response.json()["id"]

        client.post("/api/v1/salas", json={
            "nombre": "Sala 2",
            "capacidad": 20,
            "ubicacion": "Piso 1",
            "precio_hora": 50.0
        })

        # Intentar actualizar sala 1 con nombre de sala 2
        response = client.put(f"/api/v1/salas/{sala1_id}", json={"nombre": "Sala 2"})

        assert response.status_code == 409
        assert "ya existe" in response.json()["detail"].lower()


class TestEliminarSala:
    """Tests para eliminar salas."""

    def test_eliminar_sala_valida(self):
        """
        Scenario: Eliminar una sala existente
        Given: Una sala existe en la BD
        When: Se envía DELETE /api/v1/salas/{id}
        Then: Se retorna 204 No Content y la sala es eliminada
        """
        # Crear sala
        sala_data = {
            "nombre": "Sala a Eliminar",
            "capacidad": 20,
            "ubicacion": "Piso 1",
            "precio_hora": 50.0
        }
        create_response = client.post("/api/v1/salas", json=sala_data)
        sala_id = create_response.json()["id"]

        # Eliminar
        response = client.delete(f"/api/v1/salas/{sala_id}")

        assert response.status_code == 204

        # Verificar que se eliminó
        get_response = client.get(f"/api/v1/salas/{sala_id}")
        assert get_response.status_code == 404

    def test_eliminar_sala_no_existe(self):
        """
        Scenario: Intentar eliminar una sala que no existe
        When: Se envía DELETE /api/v1/salas/{id} con ID inválido
        Then: Se retorna 404 Not Found
        """
        response = client.delete("/api/v1/salas/99999")
        assert response.status_code == 404