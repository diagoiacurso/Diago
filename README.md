# 🏢 API de Gestión de Salas de Reuniones

CRUD REST completo para administrar salas de reuniones en organizaciones. Implementado con **FastAPI** y **SQLAlchemy**, siguiendo arquitectura en capas (Repository → Service → Endpoints).

## 📋 Tabla de Contenidos

- [Características](#características)
- [Requisitos Previos](#requisitos-previos)
- [Instalación](#instalación)
- [Uso](#uso)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [Endpoints](#endpoints)
- [Tests](#tests)
- [Validaciones](#validaciones)

## ✨ Características

- ✅ CRUD completo para salas de reuniones
- ✅ Validación robusta con Pydantic
- ✅ Manejo de errores con códigos HTTP apropiados
- ✅ Filtros y paginación en listados
- ✅ Tests unitarios exhaustivos (Pytest)
- ✅ Documentación automática (Swagger/OpenAPI)
- ✅ Soporte para SQLite y PostgreSQL
- ✅ Arquitectura en capas escalable

## 🔧 Requisitos Previos

- Python 3.8+
- pip (gestor de paquetes)
- Base de datos: SQLite (desarrollo) o PostgreSQL (producción)

## 📦 Instalación

### 1. Clonar o descargar el proyecto

```bash
git clone https://github.com/diagoiacurso/Diago.git
cd Diago
```

### 2. Crear ambiente virtual

```bash
# En Windows
python -m venv venv
venv\Scripts\activate

# En macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

```bash
# Copiar archivo de ejemplo
cp .env.example .env

# Editar .env con tu configuración (opcional, ya tiene valores por defecto)
```

## 🚀 Uso

### Iniciar el servidor de desarrollo

```bash
python main.py
```

El servidor estará disponible en `http://localhost:8000`

### Acceder a la documentación interactiva

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 📁 Estructura del Proyecto

```
Diago/
├── main.py              # Aplicación FastAPI principal
├── models.py            # Definición de modelos SQLAlchemy
├── schemas.py           # Validaciones Pydantic
├── repository.py        # Capa de acceso a datos
├── service.py           # Lógica de negocio
├── routes.py            # Endpoints REST
├── database.py          # Configuración de BD
├── test_salas.py        # Tests unitarios
├── requirements.txt     # Dependencias
├── .env.example         # Configuración de ejemplo
├── .gitignore          # Archivos a ignorar
└── README.md           # Este archivo
```

## 🔌 Endpoints

### GET `/api/v1/salas`
Obtiene lista de salas con filtros opcionales.

**Query Parameters:**
- `disponible` (bool, optional): Filtrar por disponibilidad
- `capacidad_minima` (int, optional): Capacidad mínima de personas
- `skip` (int, default: 0): Registros a saltar (paginación)
- `limit` (int, default: 100): Máximo de registros

### GET `/api/v1/salas/{id}`
Obtiene una sala específica por ID.

### POST `/api/v1/salas`
Crea una nueva sala.

### PUT `/api/v1/salas/{id}`
Actualiza una sala existente.

### DELETE `/api/v1/salas/{id}`
Elimina una sala.

## ✔️ Validaciones

| Campo | Validación |
|-------|----------|
| `nombre` | Requerido, máx 100 caracteres, **único** |
| `capacidad` | Requerido, entre 1-500 |
| `ubicacion` | Requerido, máx 200 caracteres |
| `precio_hora` | Requerido, mínimo 0, máximo 10000 |
| `descripcion` | Opcional, máx 500 caracteres |
| `equipamiento` | Opcional, máx 500 caracteres |
| `disponible` | Opcional, default: true |

## 🧪 Tests

Ejecutar todos los tests:

```bash
pytest test_salas.py -v
```

## 📄 Licencia

Este proyecto está bajo licencia MIT.

## 👤 Autor

Creado por [Diago](https://github.com/diagoiacurso)