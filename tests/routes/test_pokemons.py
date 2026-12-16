from unittest.mock import MagicMock
from fastapi.testclient import TestClient
from main import app
from sqlmodel import Session as SQLSession
from database.pokemon_db import PokemonDatabase
from dependencies.dependency import get_pokemon_db
from models.pokemons import (
    ListarPokemonSalida,
    MovimientoDetalleSalida,
    ListarMovimientoSalida,
    TipoSalida,
)


client = TestClient(app)

mock_db = MagicMock(PokemonDatabase)
app.dependency_overrides[get_pokemon_db] = lambda: mock_db


def test_get_pokemon_by_id():
    pid = 1

    mock_db.obtener_pok_por_id.return_value = {
        "id": pid,
        "nombre": "bulbasaur",
        "imagen": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/1.png",
    }

    resp = client.get(f"/api/pokemon/{pid}")
    assert resp.status_code == 200

    data = resp.json()
    assert data["id"] == pid
    assert data["nombre"] == "bulbasaur"
    assert data["imagen"].endswith("/pokemon/1.png")

    mock_db.obtener_pok_por_id.assert_called_once()
    args, _ = mock_db.obtener_pok_por_id.call_args
    assert isinstance(args[0], SQLSession)
    assert args[1] == pid

def test_listar_pokemon():
    mock_db.listar_pokemones.return_value = [
        ListarPokemonSalida(
            id=1,
            nombre="bulbasaur",
            imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/1.png",
            estadistica_total=400,
        ),
        ListarPokemonSalida(
            id=2,
            nombre="ivysaur",
            imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/2.png",
            estadistica_total=400,
        ),
    ]

    resp = client.get("/api/pokemon")
    assert resp.status_code == 200

    data = resp.json()
    assert isinstance(data, list) and len(data) >= 2
    assert data[0]["id"] == 1
    assert data[0]["nombre"] == "bulbasaur"

    mock_db.listar_pokemones.assert_called_once()
    args, _ = mock_db.listar_pokemones.call_args
    assert isinstance(args[0], SQLSession)

def test_obtener_movimiento_por_id():
    mid = 228
    mock_db.obtener_mov_por_id.return_value = MovimientoDetalleSalida(
        id=mid,
        nombre="Persecución",
        tipo={"id": 17, "nombre": "Siniestro"},
        potencia=40,
        precision=100,
        usos=20,
        efecto="Has double power against, and can hit, Pokémon attempting to switch out.",
        categoria="físico",
        pokemon_por_huevo=[],
        pokemon_por_nivel=[],
        pokemon_por_maquina=[],
    )

    resp = client.get(f"/api/movimientos/{mid}")
    assert resp.status_code == 200

    data = resp.json()
    assert data["id"] == mid
    assert data["nombre"] == "Persecución"
    assert data["tipo"]["id"] == 17
    assert data["tipo"]["nombre"] == "Siniestro"
    assert data["potencia"] == 40
    assert data["precision"] == 100

    mock_db.obtener_mov_por_id.assert_called_once()
    args, _ = mock_db.obtener_mov_por_id.call_args
    assert isinstance(args[0], SQLSession)
    assert args[1] == mid

def test_listar_movimientos():
    mock_db.listar_movimientos.return_value = [
        ListarMovimientoSalida(
            id=5,
            nombre="Megapuño",
            tipo={"id": 1, "nombre": "Normal"},
            categoria="físico",
            potencia=80,
            precision=85,
            usos=20,
            efecto="Inflicts regular damage with no additional effect.",
        ),
        ListarMovimientoSalida(
            id=6,
            nombre="Día de Pago",
            tipo={"id": 1, "nombre": "Normal"},
            categoria="físico",
            potencia=40,
            precision=100,
            usos=20,
            efecto="Scatters money on the ground worth five times the user's level.",
        ),
    ]

    resp = client.get("/api/movimientos")
    assert resp.status_code == 200

    data = resp.json()
    assert isinstance(data, list) and len(data) >= 2
    assert data[0]["id"] == 5
    assert data[0]["nombre"] == "Megapuño"

    mock_db.listar_movimientos.assert_called_once()
    args, _ = mock_db.listar_movimientos.call_args
    assert isinstance(args[0], SQLSession)


def test_listar_tipos():
    mock_db.listar_tipos.return_value = [
        TipoSalida(id=1, nombre="Normal"),
        TipoSalida(id=2, nombre="Lucha"),
    ]

    resp = client.get("/api/tipos")
    assert resp.status_code == 200

    data = resp.json()
    assert isinstance(data, list) and len(data) >= 2
    assert [t["nombre"] for t in data] == ["Normal", "Lucha"]

    mock_db.listar_tipos.assert_called_once()
    args, _ = mock_db.listar_tipos.call_args
    assert isinstance(args[0], SQLSession)
