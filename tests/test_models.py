from dataclasses import dataclass

@dataclass
class TipoTest:
    id: int
    nombre: str

@dataclass
class MovimientoBaseTest:
    id: int
    nombre: str
    categoria: str
    potencia: int
    precision: int
    pp: int
    efecto: str
    tipo: TipoTest

@dataclass
class RelMovimientoIntegranteTest:
    movimiento: MovimientoBaseTest
