from pydantic import ValidationError
import pytest
from fastapi import HTTPException
from sqlmodel import SQLModel, Session, create_engine, select
from sqlalchemy.pool import StaticPool

from database.equipos_db import EquipoDatabase
from models.equipo import (
    EquipoBase,
    IntegranteEquipoBase,
    MovimientoIntegrante,
    CrearEquipoBody,
    ActualizarEquipoBody,
    CrearIntegranteSimpleBody,
    EditarIntegranteBody
)
from models.pokemons import (
    ListarPokemonBase,
    PokemonBase,
    PokemonMovimientoIntermedia,
    MovimientoBase,
    TipoBase,
)


@pytest.fixture
def engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture
def session(engine):
    with Session(engine) as session:
        yield session


@pytest.fixture
def db():
    return EquipoDatabase()


class FakePokemonDB:
    def obtener_pok_por_id(self, session: Session, pid: int):
        pok = session.get(PokemonBase, pid)
        if not pok:
            raise HTTPException(status_code=404, detail="Pokémon no encontrado")
        return pok

    def obtener_mov_por_id(self, session: Session, mid: int):
        mov = session.get(MovimientoBase, mid)
        if not mov:
            raise HTTPException(status_code=404, detail="Movimiento no encontrado")
        return mov

# =========================HELPERS===================================================

def crear_tipo(session: Session, tipo_id: int, nombre: str) -> TipoBase:
    tipo = TipoBase(id=tipo_id, nombre=nombre)
    session.add(tipo)
    session.commit()
    return tipo

def crear_mov(session: Session, mov_id: int, nombre: str, tipo_id: int) -> MovimientoBase:
    mov = MovimientoBase(
        id=mov_id,
        nombre=nombre,
        tipo_id=tipo_id,
        categoria="físico",
        potencia=40,
        precision=100,
        pp=20,
        efecto="",
    )
    session.add(mov)
    session.commit()
    return mov

def crear_pokemon_resumen_y_detalle(session: Session, pid: int, nombre: str) -> PokemonBase:
    resumen = ListarPokemonBase(
        id=pid,
        nombre=nombre,
        imagen="https://img",
        estadistica_total=300,
    )
    session.add(resumen)
    session.commit()

    detalle = PokemonBase(
        id=pid,
        altura=1.0,
        peso=10.0,
        resumen=resumen,
    )
    session.add(detalle)
    session.commit()
    return detalle

def declarar_aprendizaje(session: Session, pid: int, mid: int):
    link = PokemonMovimientoIntermedia(
        pokemon_id=pid,
        movimiento_id=mid,
        metodo_aprendizaje="nivel",
        nivel=5,
    )
    session.add(link)
    session.commit()

def crear_equipo(session: Session, nombre: str) -> EquipoBase:
    equipo = EquipoBase(nombre=nombre)
    session.add(equipo)
    session.commit()
    session.refresh(equipo)
    return equipo

def crear_integrante(session: Session, equipo_id: int, pokemon_id: int, apodo: str) -> IntegranteEquipoBase:
    integrante = IntegranteEquipoBase(equipo_id=equipo_id, pokemon_id=pokemon_id, apodo=apodo)
    session.add(integrante)
    session.commit()
    session.refresh(integrante)
    return integrante

def vincular_mov_a_integrante(session: Session, integrante_id: int, mov_id: int) -> MovimientoIntegrante:
    relacion = MovimientoIntegrante(integrante_id=integrante_id, movimiento_id=mov_id)
    session.add(relacion)
    session.commit()
    session.refresh(relacion)
    return relacion

# =========================TESTS EQUIPOS================================================

def test_crear_equipo_ok(session, db: EquipoDatabase):
    body = CrearEquipoBody(nombre="Team Rocket")
    equipo = db.crear(session, body)
    assert equipo.id > 0 and equipo.nombre == "Team Rocket"

def test_crear_equipo_duplicado(session, db: EquipoDatabase):
    session.add(EquipoBase(nombre="Team Rocket"))
    session.commit()
    with pytest.raises(HTTPException) as exc:
        db.crear(session, CrearEquipoBody(nombre="Team Rocket"))
    assert exc.value.status_code == 400

def test_listar_equipos_paginado(session, db: EquipoDatabase):
    for i in range(1, 6):
        crear_equipo(session, f"E{i}")

    from models.equipo import FiltrosEquipo
    filtros = FiltrosEquipo(limit=2, offset=2)
    resumen = db.listar(session, filtros)
    assert [e.nombre for e in resumen] == ["E3", "E4"]

def test_obtener_por_id_404(session, db: EquipoDatabase):
    with pytest.raises(HTTPException) as exc:
        db.obtener_por_id(session, 999)
    assert exc.value.status_code == 404

def test_actualizar_ok_y_duplicado(session, db: EquipoDatabase):
    a = crear_equipo(session, "Team Roket")
    b = crear_equipo(session, "Team Furia")

    salida = db.actualizar(session, a.id, ActualizarEquipoBody(nombre="Team Rocket"))
    assert salida.nombre == "Team Rocket"

    with pytest.raises(HTTPException) as exc:
        db.actualizar(session, b.id, ActualizarEquipoBody(nombre="Team Rocket"))
    assert exc.value.status_code == 400

def test_eliminar_equipo_cascade(session, db: EquipoDatabase):
    tipo = crear_tipo(session, 1, "Normal")
    mov = crear_mov(session, 10, "Placaje", tipo.id)
    pok = crear_pokemon_resumen_y_detalle(session, 25, "Pikachu")
    declarar_aprendizaje(session, pok.id, mov.id)
    equipo = crear_equipo(session, "Team Rocket")
    integrante = crear_integrante(session, equipo.id, pok.id, "Pika")
    vincular_mov_a_integrante(session, integrante.id, mov.id)
    salida = db.eliminar(session, equipo.id)
    assert salida.id == equipo.id
    assert session.get(EquipoBase, equipo.id) is None
    assert session.get(IntegranteEquipoBase, integrante.id) is None
    assert session.exec(select(MovimientoIntegrante).where(MovimientoIntegrante.integrante_id == integrante.id)).first() is None

# =========================TESTS INTEGRANTES===================================================

def test_agregar_integrante_ok(session, db: EquipoDatabase):
    pok = crear_pokemon_resumen_y_detalle(session, 1, "Bulbasaur")
    equipo = crear_equipo(session, "Team Rocket")
    fake = FakePokemonDB()

    body = CrearIntegranteSimpleBody(id_pokemon=pok.id, apodo="Bulba")
    integrante = db.agregar_integrante(session, equipo.id, body, fake)
    assert integrante.equipo_id == equipo.id and integrante.pokemon_id == pok.id

def test_agregar_integrante_equipo_lleno(session, db: EquipoDatabase):
    pok = crear_pokemon_resumen_y_detalle(session, 1, "Bulbasaur")
    equipo = crear_equipo(session, "Team Rocket")

    for i in range(6):
        crear_integrante(session, equipo.id, pok.id, f"p{i}")

    fake = FakePokemonDB()
    with pytest.raises(HTTPException) as exc:
        db.agregar_integrante(session, equipo.id, CrearIntegranteSimpleBody(id_pokemon=pok.id, apodo="Bulba"), fake)
    assert exc.value.status_code == 400

def test_obtener_integrante_404(session, db: EquipoDatabase):
    equipo = crear_equipo(session, "T")
    with pytest.raises(HTTPException) as exc:
        db.obtener_integrante(session, equipo.id, 999)
    assert exc.value.status_code == 404

# =========================TESTS MOVIMIENTOS EN INTEGRANTE=============================================

def test_agregar_movimiento_a_integrante_ok(session, db: EquipoDatabase):
    tipo = crear_tipo(session, 1, "Normal")
    mov = crear_mov(session, 10, "Placaje", tipo.id)
    pok = crear_pokemon_resumen_y_detalle(session, 1, "Bulbasaur")
    declarar_aprendizaje(session, pok.id, mov.id)

    equipo = crear_equipo(session, "Team Rocket")
    integrante = crear_integrante(session, equipo.id, pok.id, "Bulba")

    relacion = db.agregar_movimiento_a_integrante(session, equipo.id, integrante.id, mov.id)
    assert relacion.movimiento_id == mov.id and relacion.integrante_id == integrante.id

def test_agregar_movimiento_a_integrante_no_aprendible(session, db: EquipoDatabase):
    tipo = crear_tipo(session, 1, "Normal")
    mov = crear_mov(session, 10, "Placaje", tipo.id)
    pok = crear_pokemon_resumen_y_detalle(session, 1, "Bulbasaur")

    equipo = crear_equipo(session, "Team Rocket")
    integrante = crear_integrante(session, equipo.id, pok.id, "Bulba")

    with pytest.raises(HTTPException) as exc:
        db.agregar_movimiento_a_integrante(session, equipo.id, integrante.id, mov.id)
    assert exc.value.status_code == 400

def test_agregar_movimiento_a_integrante_repetido(session, db: EquipoDatabase):
    tipo = crear_tipo(session, 1, "Normal")
    mov = crear_mov(session, 10, "Placaje", tipo.id)
    pok = crear_pokemon_resumen_y_detalle(session, 1, "Bulbasaur")
    declarar_aprendizaje(session, pok.id, mov.id)

    equipo = crear_equipo(session, "Team Rocket")
    integrante = crear_integrante(session, equipo.id, pok.id, "Bulba")
    vincular_mov_a_integrante(session, integrante.id, mov.id)

    with pytest.raises(HTTPException) as exc:
        db.agregar_movimiento_a_integrante(session, equipo.id, integrante.id, mov.id)
    assert exc.value.status_code == 400

def test_agregar_movimiento_a_integrante_limite4(session, db: EquipoDatabase):
    tipo = crear_tipo(session, 1, "Normal")
    ids = [10, 11, 12, 13]
    for i in ids:
        crear_mov(session, i, f"M{i}", tipo.id)

    pok = crear_pokemon_resumen_y_detalle(session, 1, "Bulbasaur")
    for i in ids:
        declarar_aprendizaje(session, pok.id, i)

    equipo = crear_equipo(session, "Team Rocket")
    integrante = crear_integrante(session, equipo.id, pok.id, "Bulba")

    for i in ids:
        vincular_mov_a_integrante(session, integrante.id, i)

    with pytest.raises(HTTPException) as exc:
        db.agregar_movimiento_a_integrante(session, equipo.id, integrante.id, 999)
    assert exc.value.status_code == 400

# =========================TEST PUT INTEGRANTE===================================================

def test_editar_integrante_reemplaza_todo(session, db: EquipoDatabase):
    tipo = crear_tipo(session, 1, "Normal")
    m1 = crear_mov(session, 10, "Derribo", tipo.id)
    m2 = crear_mov(session, 11, "Doble Filo", tipo.id)
    pok = crear_pokemon_resumen_y_detalle(session, 1, "Bulbasaur")
    declarar_aprendizaje(session, pok.id, m1.id)
    declarar_aprendizaje(session, pok.id, m2.id)
    equipo = crear_equipo(session, "Team Rocket")
    integrante = crear_integrante(session, equipo.id, pok.id, "Bruno")
    vincular_mov_a_integrante(session, integrante.id, m1.id)
    body = EditarIntegranteBody(apodo="Joaco", movimientos=[m2.id])
    salida = db.editar_integrante(session, equipo.id, integrante.id, body)
    assert salida.apodo == "Joaco"
    movs = [relacion.movimiento_id for relacion in salida.movimientos]
    assert movs == [m2.id]

def test_editar_integrante_rechaza_none_en_modelo():
    with pytest.raises(ValidationError):
        EditarIntegranteBody(apodo="B", movimientos=None)

def test_editar_integrante_movs_vacio_ok(session, db: EquipoDatabase):
    pok = crear_pokemon_resumen_y_detalle(session, 1, "Bulbasaur")
    equipo = crear_equipo(session, "Team Rocket")
    integrante = crear_integrante(session, equipo.id, pok.id, "Joaco")
    body = EditarIntegranteBody(apodo="Bruno", movimientos=[])
    salida = db.editar_integrante(session, equipo.id, integrante.id, body)
    assert salida.id == integrante.id
    assert salida.apodo == "Bruno"
    assert len(salida.movimientos or []) == 0
