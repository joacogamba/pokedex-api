from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from sqlmodel import Relationship, SQLModel, Field

#================================================================================

class PokemonTipoIntermedia(SQLModel, table=True):
    pokemon_id: int = Field(foreign_key="listarpokemonbase.id", primary_key=True)
    tipo_id: int = Field(foreign_key="tipobase.id", primary_key=True)

    pokemon: "ListarPokemonBase" = Relationship(back_populates="tipos_link")
    tipo: "TipoBase" = Relationship(back_populates="pokemons_link")


class ListarPokemonBase(SQLModel, table=True):
    id: int = Field(primary_key=True)
    nombre: str
    imagen: str
    estadistica_total: int

    tipos_link: List[PokemonTipoIntermedia] = Relationship(back_populates="pokemon")

    tipos: List["TipoBase"] = Relationship(
        back_populates="pokemones",
        link_model=PokemonTipoIntermedia,
        sa_relationship_kwargs={"lazy": "selectin"},
    )

# #================================================================================

class PokemonBase(SQLModel, table=True):
    id: int = Field(primary_key=True, foreign_key="listarpokemonbase.id")
    altura: float | None = None
    peso: float | None = None

    resumen: ListarPokemonBase = Relationship()

    estadisticas: List["EstadisticaPokemon"] = Relationship(back_populates="pokemon")
    evoluciones: List["EvolucionPokemon"] = Relationship(back_populates="origen")
    movimientos: List["PokemonMovimientoIntermedia"] = Relationship(back_populates="pokemon")


class EstadisticaPokemon(SQLModel, table=True):
    pokemon_id: int = Field(primary_key=True, foreign_key="pokemonbase.id")
    ataque: int
    defensa: int
    ataque_especial: int
    defensa_especial: int
    puntos_de_golpe: int
    velocidad: int

    pokemon: PokemonBase = Relationship(back_populates="estadisticas")


class EvolucionPokemon(SQLModel, table=True):
    pokemon_id: int = Field(foreign_key="pokemonbase.id", primary_key=True)
    evolucion_id: int = Field(foreign_key="listarpokemonbase.id", primary_key=True)

    origen: PokemonBase = Relationship(back_populates="evoluciones")
    evolucion: ListarPokemonBase = Relationship()

# #================================================================================

class TipoDebilidad(SQLModel, table=True):
    tipo_id: int = Field(foreign_key="tipobase.id", primary_key=True)
    debil_id: int = Field(foreign_key="tipobase.id", primary_key=True)

    tipo: "TipoBase" = Relationship(
        back_populates="debilidades_link",
        sa_relationship_kwargs={"foreign_keys": "[TipoDebilidad.tipo_id]"},
    )

    debil: "TipoBase" = Relationship(
        sa_relationship_kwargs={"foreign_keys": "[TipoDebilidad.debil_id]"},
    )

# #================================================================================

class TipoBase(SQLModel, table=True):
    __tablename__ = "tipobase"

    id: int = Field(primary_key=True)
    nombre: str

    pokemons_link: List[PokemonTipoIntermedia] = Relationship(back_populates="tipo")

    pokemones: List[ListarPokemonBase] = Relationship(
        back_populates="tipos",
        link_model=PokemonTipoIntermedia,
    )

    debilidades_link: List[TipoDebilidad] = Relationship(
        back_populates="tipo",
        sa_relationship_kwargs={
            "foreign_keys": "[TipoDebilidad.tipo_id]",
            "lazy": "selectin",
        },
    )

# #================================================================================

class MovimientoBase(SQLModel, table=True):
    id: int = Field(primary_key=True)
    nombre: str
    tipo_id: int = Field(foreign_key="tipobase.id")
    categoria: str
    potencia: int
    precision: int
    pp: int
    efecto: str

    tipo: TipoBase = Relationship()
    pokemones: List["PokemonMovimientoIntermedia"] = Relationship(back_populates="movimiento")


class PokemonMovimientoIntermedia(SQLModel, table=True):
    pokemon_id: int = Field(foreign_key="pokemonbase.id", primary_key=True)
    movimiento_id: int = Field(foreign_key="movimientobase.id", primary_key=True)
    metodo_aprendizaje: str
    nivel: int | None = None

    pokemon: PokemonBase = Relationship(back_populates="movimientos")
    movimiento: MovimientoBase = Relationship(back_populates="pokemones")

#================================================================================

class FiltrosMovimiento(BaseModel):
    nombre: str | None = None
    tipo_id: int | None = None

    limit: int = 50
    offset: int = 0


class FiltrosPokemon(BaseModel):
    nombre: str | None = None
    tipo_id: int | None = None
    estadistica_min: int | None = None

    limit: int = 50
    offset: int = 0

#=========================================================MODELOS DE SALIDA=========================================================

class TipoSalida(SQLModel):
    id: int
    nombre: str


class ListarPokemonSalida(SQLModel):
    id: int
    nombre: str
    imagen: str
    estadistica_total: int
    tipos: list[TipoSalida] = []

class TipoConDebilidadesSalida(BaseModel):
    id: int
    nombre: str
    debilidades: List[TipoSalida]


class EstadisticasSalida(BaseModel):
    ataque: int
    defensa: int
    ataque_especial: int
    defensa_especial: int
    puntos_de_golpe: int
    velocidad: int


class EvolucionSalida(BaseModel):
    id: int
    nombre: str
    imagen: str


class MovimientoSalida(BaseModel):
    id: int
    nombre: str

    tipo: TipoSalida | None = None
    categoria: str
    potencia: int
    precision: int
    usos: int
    efecto: str

class PokemonDetalleSalida(BaseModel):
    id: int
    nombre: str
    imagen: str
    altura: float | None = None
    peso: float | None = None

    tipos: list[TipoConDebilidadesSalida] = []
    estadisticas: EstadisticasSalida | None = None
    evoluciones: list[EvolucionSalida] = []

    movimientos_huevo: list[MovimientoSalida] = []
    movimientos_maquina: list[MovimientoSalida] = []
    movimientos_nivel: list[MovimientoSalida] = []

class MovimientoTipoSalida(BaseModel):
    id: int
    nombre: str

class MovimientoPokemonSalida(BaseModel):
    id: int
    imagen: str
    nombre: str
    altura: float
    peso: float


class MovimientoDetalleSalida(BaseModel):
    id: int
    nombre: str
    tipo: Optional[MovimientoTipoSalida] = None
    categoria: str
    potencia: int
    precision: int
    usos: int
    efecto: str

    pokemon_por_huevo: List[MovimientoPokemonSalida]
    pokemon_por_nivel: List[MovimientoPokemonSalida]
    pokemon_por_maquina: List[MovimientoPokemonSalida]

class ListarMovimientoSalida(BaseModel):
    id: int
    nombre: str
    tipo: Optional[MovimientoTipoSalida] = None
    categoria: str
    potencia: int
    precision: int
    usos: int
    efecto: str

class Tipo(BaseModel):
    id: int
    nombre: str
