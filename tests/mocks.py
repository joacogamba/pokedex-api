from typing import List
from models.pokemons import (
    ListarPokemonBase, PokemonBase
)
from models.equipo import (
    EquipoBase, EquipoDetalle, IntegranteEquipoBase, MovimientoIntegrante,
)

def pokemon_base_test(id: int = 6, nombre: str = "Charizard") -> PokemonBase:
    p = PokemonBase(id=id, altura=None, peso=None)
    res = ListarPokemonBase(id=id, nombre=nombre, imagen="")
    res.tipos = []
    p.resumen = res
    return p

def integrante_test(
    id: int = 1,
    equipo_id: int = 1,
    pokemon: PokemonBase | None = None,
    apodo: str = "machoke",
    movimientos: List[MovimientoIntegrante] | None = None,
) -> IntegranteEquipoBase:
    pokemon = pokemon or pokemon_base_test()
    integ = IntegranteEquipoBase(
        id=id, equipo_id=equipo_id, pokemon_id=pokemon.id, apodo=apodo
    )
    integ.pokemon = pokemon
    integ.movimientos = movimientos or []
    return integ

def equipo_test(
    id: int = 1, nombre: str = "Equipo 1",
    integrantes: List[IntegranteEquipoBase] | None = None,
) -> EquipoBase:
    eq = EquipoBase(id=id, nombre=nombre)
    eq.integrantes = integrantes or []
    return eq

def equipo_test_2(id=1, nombre="Nuevo"):
    return EquipoDetalle(id=id, nombre=nombre)
