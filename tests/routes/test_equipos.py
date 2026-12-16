from unittest.mock import ANY
from models.equipo import ActualizarEquipoBody, CrearIntegranteSimpleBody, EditarIntegranteBody, EquipoDetalle, FiltrosEquipo
from tests.test_models import TipoTest, MovimientoBaseTest, RelMovimientoIntegranteTest
from tests.mocks import (
    equipo_test_2, equipo_test, integrante_test, pokemon_base_test
)

def test_crear_equipo(client, mock_session, mock_equipos_db):
    mock_equipos_db.crear.return_value = EquipoDetalle(id=1, nombre="Team Rocket")

    resp = client.post("/api/equipos", json={"nombre": "Team Rocket"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == 1
    assert data["nombre"] == "Team Rocket"

    (sess, body_arg), _ = mock_equipos_db.crear.call_args
    assert sess is mock_session
    assert body_arg.nombre == "Team Rocket"

def test_listar_equipos(client, mock_session, mock_equipos_db):
    eq1 = equipo_test(id=1, nombre="Team Rocket")
    eq2 = equipo_test(id=2, nombre="Team Plasma")
    mock_equipos_db.listar.return_value = [eq1, eq2]

    resp = client.get("/api/equipos")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2
    assert data[0]["id"] == 1 and data[0]["cant_integrantes"] == 0
    mock_equipos_db.listar.assert_called_once()
    args, kwargs = mock_equipos_db.listar.call_args
    assert args[0] is mock_session
    assert isinstance(args[1], FiltrosEquipo)
    assert args[1].limit == 10
    assert args[1].offset == 0

def test_obtener_equipo(client, mock_session, mock_equipos_db):
    eq = equipo_test(id=7, nombre="Team Rocket")
    mock_equipos_db.obtener_por_id.return_value = eq
    resp = client.get("/api/equipos/7")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == 7 and data["nombre"] == "Team Rocket"
    mock_equipos_db.obtener_por_id.assert_called_once_with(mock_session, 7)

def test_actualizar_equipo(client, mock_session, mock_equipos_db):
    eq = equipo_test_2(id=3, nombre="Team Rocket")
    mock_equipos_db.actualizar.return_value = eq

    body = {"nombre": "Team Rocket"}
    resp = client.put("/api/equipos/3", json=body)
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == 3
    assert data["nombre"] == "Team Rocket"

    mock_equipos_db.actualizar.assert_called_once()
    args, kwargs = mock_equipos_db.actualizar.call_args
    sess, eq_id, body_arg = args
    assert sess is mock_session
    assert eq_id == 3
    assert isinstance(body_arg, ActualizarEquipoBody)
    assert body_arg.nombre == "Team Rocket"

def test_eliminar_equipo(client, mock_session, mock_equipos_db):
    mock_equipos_db.eliminar.return_value = equipo_test(id=9, nombre="Team Plasma")
    resp = client.delete("/api/equipos/9")
    assert resp.status_code == 200
    mock_equipos_db.eliminar.assert_called_once_with(mock_session, 9)

def test_post_integrante(client, mock_session, mock_equipos_db):
    poke = pokemon_base_test(id=6, nombre="Charizard")
    integ = integrante_test(id=5, equipo_id=1, pokemon=poke, apodo="Chari")
    mock_equipos_db.agregar_integrante.return_value = integ

    resp = client.post("/api/equipos/1/integrantes", json={"id_pokemon": 6, "apodo": "Chari"})

    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] == 5
    assert body["pokemon"]["id"] == 6
    assert body["apodo"] == "Chari"

    mock_equipos_db.agregar_integrante.assert_called_once()
    args, kwargs = mock_equipos_db.agregar_integrante.call_args

    session_arg = args[0] if len(args) >= 1 else kwargs["session"]
    assert session_arg is mock_session

    if len(args) >= 2 and isinstance(args[1], int):
        equipo_id = args[1]
    else:
        equipo_id = kwargs["equipo_id"]
    assert equipo_id == 1

    if len(args) >= 3 and isinstance(args[2], CrearIntegranteSimpleBody):
        dto = args[2]
    else:
        dto = kwargs.get("body") or kwargs["dto"]
    assert isinstance(dto, CrearIntegranteSimpleBody)
    assert dto.id_pokemon == 6
    assert dto.apodo == "Chari"

def test_post_movimiento_a_integrante(client, mock_equipos_db):
    equipo_id, integrante_id = 1, 5
    rel = RelMovimientoIntegranteTest(
        movimiento=MovimientoBaseTest(
            id=77, nombre="Llama Final", categoria="Especial",
            potencia=110, precision=85, pp=5, efecto="Quema con probabilidad",
            tipo=TipoTest(id=10, nombre="Fuego"),
        )
    )
    mock_equipos_db.agregar_movimiento_a_integrante.return_value = rel

    resp = client.post(
        f"/api/equipos/{equipo_id}/integrantes/{integrante_id}/movimientos",
        json={"id_movimiento": 99, "apodo": "Llama"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["id"] == 77
    assert data["tipo"] == {"id": 10, "nombre": "Fuego"}

def test_put_integrante(client, mock_session, mock_equipos_db):
    poke = pokemon_base_test(id=6, nombre="Charizard")
    integ = integrante_test(id=4, equipo_id=1, pokemon=poke, apodo="machoke")
    mock_equipos_db.editar_integrante.return_value = integ

    body = {"apodo": "machoke", "movimientos": [10, 11]}
    resp = client.put("/api/equipos/1/integrantes/4", json=body)

    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == 4
    assert data["pokemon"]["id"] == 6
    assert data["apodo"] == "machoke"

    mock_equipos_db.editar_integrante.assert_called_once_with(mock_session, 1, 4, ANY)
    dto = mock_equipos_db.editar_integrante.call_args.args[3]
    assert isinstance(dto, EditarIntegranteBody)
    assert dto.apodo == "machoke"
    assert dto.movimientos == [10, 11]

def test_delete_integrante(client, mock_session, mock_equipos_db):
    integ = integrante_test(id=4, equipo_id=1)
    mock_equipos_db.obtener_integrante.return_value = integ
    resp = client.delete("/api/equipos/1/integrantes/4")
    assert resp.status_code == 200
    mock_equipos_db.obtener_integrante.assert_called_once_with(
        mock_session, 1, 4
    )
    mock_equipos_db.eliminar_integrante.assert_called_once_with(
        mock_session, 1, 4
    )
