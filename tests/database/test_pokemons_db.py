import pytest
from fastapi import HTTPException
from sqlmodel import SQLModel, Session, create_engine
from database.pokemon_db import PokemonDatabase
from models.pokemons import (
    MovimientoBase, TipoBase, ListarPokemonBase,
    PokemonBase, FiltrosMovimiento, FiltrosPokemon
)


@pytest.fixture
def engine():
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture
def session(engine):
    with Session(engine) as session:
        yield session


@pytest.fixture
def db():
    return PokemonDatabase()



def crear_tipo(session, id, nombre):
    tipo = TipoBase(id=id, nombre=nombre)
    session.add(tipo)
    session.commit()
    return tipo


def crear_movimiento(session, id, nombre, tipo_id):
    mov = MovimientoBase(
        id=id,
        nombre=nombre,
        tipo_id=tipo_id,
        categoria="especial",
        potencia=50,
        precision=90,
        pp=20,
        efecto="ninguno"
    )
    session.add(mov)
    session.commit()
    return mov


def crear_listar_pokemon(session, id, nombre):
    pokemon = ListarPokemonBase(
        id=id,
        nombre=nombre,
        imagen="img.png",
        estadistica_total=500
    )
    session.add(pokemon)
    session.commit()
    return pokemon


def crear_pokemon_detallado(session, id, listar_ref: ListarPokemonBase):
    pokemon = PokemonBase(
        id=id,
        altura=1.0,
        peso=10.0,
        resumen= listar_ref
    )
    session.add(pokemon)
    session.commit()
    return pokemon


class TestMovimientos:

    def test_listar_movimientos_vacio(self, session, db):
        filtros = FiltrosMovimiento()
        assert db.listar_movimientos(session, filtros) == []

    def test_listar_movimientos(self, session, db):
        tipo = crear_tipo(session, 1, "Fuego")
        crear_movimiento(session, 10, "Llamarada", tipo.id)
        crear_movimiento(session, 11, "Ascuas", tipo.id)

        filtros = FiltrosMovimiento()
        resultado = db.listar_movimientos(session, filtros)

        assert len(resultado) == 2
        assert {mov.id for mov in resultado} == {10, 11}

    def test_obtener_movimiento_por_id_valido(self, session, db):
        tipo = crear_tipo(session, 1, "Agua")
        mov = crear_movimiento(session, 20, "Hidrobomba", tipo.id)

        resultado = db.obtener_mov_por_id(session, mov.id)

        assert resultado.id == 20
        assert resultado.nombre == "Hidrobomba"

    def test_obtener_movimiento_por_id_inexistente(self, session, db):
        with pytest.raises(HTTPException):
            db.obtener_mov_por_id(session, 999)


# ===========================================================

class TestPokemons:

    def test_listar_pokemones_vacio(self, session, db):
        filtros = FiltrosPokemon()
        assert db.listar_pokemones(session, filtros) == []

    def test_listar_pokemones_simple(self, session, db):
        pok1 = crear_listar_pokemon(session, 1, "Pikachu")
        pok2 = crear_listar_pokemon(session, 2, "Charmander")

        filtros = FiltrosPokemon()
        resultado = db.listar_pokemones(session, filtros)

        assert len(resultado) == 2
        assert {pok.id for pok in resultado} == {1, 2}

    def test_obtener_pokemon_por_id_valido(self, session, db):
        lista_pok = crear_listar_pokemon(session, 1, "Bulbasaur")
        crear_pokemon_detallado(session, 1, lista_pok)

        resultado = db.obtener_pok_por_id(session, 1)

        assert resultado.id == 1
        assert resultado.nombre == "Bulbasaur"

    def test_obtener_pokemon_por_id_inexistente(self, session, db):
        with pytest.raises(HTTPException):
            db.obtener_pok_por_id(session, 777)


# ===========================================================

class TestTipos:

    def test_listar_tipos_vacio(self, session, db):
        assert db.listar_tipos(session) == []

    def test_listar_tipos(self, session, db):
        crear_tipo(session, 1, "Planta")
        crear_tipo(session, 2, "Hielo")

        resultado = db.listar_tipos(session)

        assert len(resultado) == 2
        assert resultado[0].id == 1
        assert resultado[1].id == 2
