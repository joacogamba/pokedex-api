from typing import Annotated, List
from fastapi import APIRouter, Depends, status

from database.equipos_db import equipo_db_salida, integrante_db_salida, movimiento_db_salida
from dependencies.sqlmodel import SessionDep
from dependencies.dependency import EquipoDBDep, PokemonDBDep, get_equipos_db
from models.equipo import (
    AgregarMovimientoBody,
    CrearEquipoBody,
    EquipoDetalle,
    FiltrosEquipo,
    IntegranteEquipo,
    CrearIntegranteSimpleBody,
    EquipoListado,
    ActualizarEquipoBody,
    IntegranteSalida,
    EditarIntegranteBody
)
from models.pokemons import ListarMovimientoSalida

router = APIRouter()

@router.post("/equipos", response_model=EquipoDetalle)
def crear_equipo_endpoint(session: SessionDep, body: CrearEquipoBody, db_equipos: EquipoDBDep):
    return equipo_db_salida(db_equipos.crear(session, body))


@router.get("/equipos", response_model=List[EquipoListado])
def listar_equipos_endpoint(
    session: SessionDep,
    db_equipos: EquipoDBDep,
    filtros: Annotated[FiltrosEquipo, Depends()],
):
    equipos = db_equipos.listar(session, filtros)
    return [
        EquipoListado(
            id=eq.id,
            nombre=eq.nombre,
            cant_integrantes=len(eq.integrantes),
        )
        for eq in equipos
    ]

@router.get("/equipos/{equipo_id}", response_model=EquipoDetalle)
def obtener_equipo_endpoint(
    session: SessionDep,
    equipo_id: int,
    db_equipos= Depends(get_equipos_db),
):
    equipo = db_equipos.obtener_por_id(session, equipo_id)
    return equipo_db_salida(equipo)

@router.put("/equipos/{equipo_id}", response_model=EquipoDetalle)
def actualizar_equipo_endpoint(session: SessionDep, equipo_id: int, body: ActualizarEquipoBody, db_equipos: EquipoDBDep):
    return equipo_db_salida(db_equipos.actualizar(session, equipo_id, body))


@router.delete("/equipos/{equipo_id}", response_model=EquipoDetalle, status_code=status.HTTP_200_OK)
def eliminar_equipo_endpoint(session: SessionDep, equipo_id: int, db_equipos: EquipoDBDep):
    return equipo_db_salida(db_equipos.eliminar(session, equipo_id))


@router.post("/equipos/{equipo_id}/integrantes", response_model=IntegranteEquipo, status_code=201)
def post_integrante(session: SessionDep, equipo_id: int, body: CrearIntegranteSimpleBody, db_equipos: EquipoDBDep, db_pokemon: PokemonDBDep):
    integrante_db = db_equipos.agregar_integrante(session, equipo_id, body, db_pokemon)
    return integrante_db_salida(integrante_db)


@router.post(
    "/equipos/{equipo_id}/integrantes/{integrante_id}/movimientos",
    response_model=ListarMovimientoSalida,
    status_code=201,
)
def post_movimiento_a_integrante(
    session: SessionDep,
    equipo_id: int,
    integrante_id: int,
    body: AgregarMovimientoBody,
    db_equipos: EquipoDBDep
):
    rel = db_equipos.agregar_movimiento_a_integrante(
        session=session,
        equipo_id=equipo_id,
        integrante_id=integrante_id,
        id_movimiento=body.id_movimiento,
    )
    return movimiento_db_salida(rel)


@router.put("/equipos/{equipo_id}/integrantes/{integrante_id}", response_model=IntegranteEquipo)
def put_integrante(session: SessionDep, equipo_id: int, integrante_id: int, body: EditarIntegranteBody, db_equipos: EquipoDBDep):
    integrante_db = db_equipos.editar_integrante(session, equipo_id, integrante_id, body)
    return integrante_db_salida(integrante_db)

@router.delete(
    "/equipos/{equipo_id}/integrantes/{integrante_id}",
    response_model=IntegranteSalida,
)
def delete_integrante(
    equipo_id: int,
    integrante_id: int,
    session: SessionDep,
    db_equipos: EquipoDBDep,
):
    integrante = db_equipos.obtener_integrante(session, equipo_id, integrante_id)
    salida = integrante_db_salida(integrante)
    db_equipos.eliminar_integrante(session, equipo_id, integrante_id)
    return salida
