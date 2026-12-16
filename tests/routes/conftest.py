import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
from sqlmodel import Session
from main import app
from dependencies.sqlmodel import get_session
from dependencies.dependency import get_equipos_db
from database.equipos_db import EquipoDatabase

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def mock_session():
    m = MagicMock(Session)
    app.dependency_overrides[get_session] = lambda: m
    yield m
    app.dependency_overrides.pop(get_session, None)

@pytest.fixture
def mock_equipos_db():
    m = MagicMock(EquipoDatabase)
    app.dependency_overrides[get_equipos_db] = lambda: m
    yield m
    app.dependency_overrides.pop(get_equipos_db, None)
