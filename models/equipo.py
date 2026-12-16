from pydantic import BaseModel, ConfigDict, Field
from typing import List
from sqlmodel import Relationship, SQLModel, Field

from models.pokemons import PokemonBase, MovimientoBase, EstadisticasSalida, Tipo, ListarMovimientoSalida

class InfoBasicaPokemon(BaseModel):
    id: int
    nombre: str
    imagen: str
    estadisticas: EstadisticasSalida | None = None
    tipos: list[Tipo] = []
    model_config = ConfigDict(from_attributes=True)

class IntegranteEquipo(BaseModel):
    id: int
    apodo: str
    pokemon: InfoBasicaPokemon
    movimientos: List[ListarMovimientoSalida]

class EquipoDetalle(BaseModel):
    id: int
    nombre: str
    integrantes: List[IntegranteEquipo] = Field(default_factory=list)

class EquipoListado(BaseModel):
    id: int
    nombre: str
    cant_integrantes: int

class CrearEquipoBody(BaseModel):
    nombre: str

class CrearIntegranteBody(BaseModel):
    apodo: str
    pokemon_id: int
    movimientos_ids: List[int] = Field(default_factory=list)

class ActualizarEquipoBody(BaseModel):
    nombre: str

class AgregarMovimientoBody(BaseModel):
    id_movimiento: int

class EditarIntegranteBody(BaseModel):
    apodo: str
    movimientos: List[int] = Field(default_factory=list)

class CrearIntegranteSimpleBody(BaseModel):
    id_pokemon: int
    apodo: str

class EquipoBase(SQLModel, table=True):
    id: int = Field(primary_key=True)
    nombre: str

    integrantes: List["IntegranteEquipoBase"] = Relationship(
        back_populates="equipo",
        sa_relationship_kwargs={"lazy": "selectin"},
    )

class IntegranteEquipoBase(SQLModel, table=True):
    id: int = Field(primary_key=True)
    apodo: str

    equipo_id: int = Field(foreign_key="equipobase.id")
    pokemon_id: int = Field(foreign_key="pokemonbase.id")

    equipo: "EquipoBase" = Relationship(back_populates="integrantes")
    pokemon: "PokemonBase" = Relationship(
        sa_relationship_kwargs={"lazy": "selectin"},
    )

    movimientos: List["MovimientoIntegrante"] = Relationship(
        back_populates="integrante",
        sa_relationship_kwargs={"lazy": "selectin"},
    )

class MovimientoIntegrante(SQLModel, table=True):
    integrante_id: int = Field(foreign_key="integranteequipobase.id", primary_key=True)
    movimiento_id: int = Field(foreign_key="movimientobase.id", primary_key=True)

    integrante: "IntegranteEquipoBase" = Relationship(back_populates="movimientos")
    movimiento: "MovimientoBase" = Relationship()

class MovimientoEquipoSalida(BaseModel):
    id: int
    nombre: str

class IntegranteSalida(BaseModel):
    id: int
    apodo: str
    pokemon: InfoBasicaPokemon
    movimientos: List[MovimientoEquipoSalida]

class FiltrosEquipo(BaseModel):
    limit: int = 10
    offset: int = 0
