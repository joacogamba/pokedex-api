from typing import Annotated, List
from fastapi import APIRouter, Depends
from dependencies.sqlmodel import SessionDep
from models.pokemons import FiltrosMovimiento, FiltrosPokemon, ListarMovimientoSalida, MovimientoDetalleSalida, ListarPokemonSalida, PokemonDetalleSalida, TipoSalida
from dependencies.dependency import PokemonDBDep

router = APIRouter()

@router.get("/pokemon/{pokemon_id}", response_model=PokemonDetalleSalida)
def get_pokemon_by_id(
    session: SessionDep,
    pokemon_id: int,
    db_pokemon: PokemonDBDep,
):
    return db_pokemon.obtener_pok_por_id(session, pokemon_id)

@router.get("/pokemon", response_model=List[ListarPokemonSalida])
def listar_pokemon(
    session: SessionDep,
    db_pokemon: PokemonDBDep,
    filtros: Annotated[FiltrosPokemon, Depends()],
):
    return db_pokemon.listar_pokemones(session, filtros)

@router.get("/movimientos/{movimiento_id}", response_model=MovimientoDetalleSalida)
def obtener_movimiento(
    movimiento_id: int,
    session: SessionDep,
    db_pokemon: PokemonDBDep,
):
    return db_pokemon.obtener_mov_por_id(session, movimiento_id)

@router.get("/movimientos", response_model=list[ListarMovimientoSalida])
def listar_movimientos(
    session: SessionDep,
    db_pokemon: PokemonDBDep,
    filtros: Annotated[FiltrosMovimiento, Depends()],
):
    return db_pokemon.listar_movimientos(session, filtros)

@router.get("/tipos", response_model=list[TipoSalida])
def listar_tipos(
    session: SessionDep,
    db_pokemon: PokemonDBDep,
):
    return db_pokemon.listar_tipos(session)
