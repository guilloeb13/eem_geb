"""
Configuración de pytest.
Define fixtures compartidos para todos los tests.
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from db.entities import Base
from db.database import get_db


@pytest.fixture(scope="function")
def db_session():
    """
    Fixture que proporciona una sesión de base de datos en memoria para tests.
    Se resetea después de cada test.
    """
    # Crear engine en memoria
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False}
    )

    # Crear todas las tablas
    Base.metadata.create_all(bind=engine)

    # Crear sesión
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def override_get_db(db_session):
    """
    Fixture para sobreescribir la dependencia get_db en tests de API.
    """
    def _override_get_db():
        try:
            yield db_session
        finally:
            pass

    return _override_get_db
