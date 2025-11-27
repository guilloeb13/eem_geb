"""
Configuración de la base de datos SQLAlchemy.
Maneja conexión, sesiones y creación de tablas.
"""
import os
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from db.entities import Base

# Configuración de base de datos desde variables de entorno
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./eem_ia.db"  # Por defecto SQLite para desarrollo
)

# Para SQLite en memoria (útil para tests)
if DATABASE_URL == "sqlite:///:memory:":
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
else:
    # Para SQLite con archivo o PostgreSQL
    if DATABASE_URL.startswith("sqlite"):
        engine = create_engine(
            DATABASE_URL,
            connect_args={"check_same_thread": False}
        )
    else:
        # PostgreSQL u otra BD
        engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# SessionLocal para crear sesiones de base de datos
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def create_tables():
    """Crea todas las tablas en la base de datos"""
    Base.metadata.create_all(bind=engine)


def drop_tables():
    """Elimina todas las tablas (útil para tests)"""
    Base.metadata.drop_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency para FastAPI que proporciona una sesión de base de datos.
    Se cierra automáticamente al terminar la request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Inicializa la base de datos.
    Llamar al inicio de la aplicación.
    """
    create_tables()
    print(f"✓ Base de datos inicializada: {DATABASE_URL}")
