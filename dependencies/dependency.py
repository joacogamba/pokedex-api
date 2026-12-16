from typing import Annotated
from fastapi import Depends
from database.pokemon_db import PokemonDatabase
from database.equipos_db import EquipoDatabase

db_pokemons = PokemonDatabase()

def get_pokemon_db() -> PokemonDatabase:
    if db_pokemons is None:
        raise RuntimeError("La base de datos de movimientos no está inicializada")
    return db_pokemons

PokemonDBDep = Annotated[PokemonDatabase, Depends(get_pokemon_db)]

db_equipos = EquipoDatabase()

def get_equipos_db() -> EquipoDatabase:
    if db_equipos is None:
        raise RuntimeError("La base de datos de movimientos no está inicializada")
    return db_equipos

EquipoDBDep = Annotated[EquipoDatabase, Depends(get_equipos_db)]
