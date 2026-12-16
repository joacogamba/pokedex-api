from sqlalchemy import and_, func, exists
from fastapi import HTTPException, status
from sqlalchemy.orm import selectinload
from sqlalchemy import select
from sqlmodel import Session

from models.equipo import (
    AgregarMovimientoBody,
    CrearEquipoBody,
    CrearIntegranteSimpleBody,
    ActualizarEquipoBody,
    EditarIntegranteBody,
    EquipoBase,
    EquipoDetalle,
    FiltrosEquipo,
    InfoBasicaPokemon,
    IntegranteEquipo,
    IntegranteEquipoBase,
    MovimientoIntegrante,
)

from models.pokemons import EstadisticasSalida, ListarMovimientoSalida, ListarPokemonBase, MovimientoBase, MovimientoTipoSalida, PokemonBase, PokemonMovimientoIntermedia, Tipo

class EquipoDatabase:

    def crear(self, session: Session, body: CrearEquipoBody):
        existe = session.exec(
            select(EquipoBase).where(EquipoBase.nombre == body.nombre)
        ).first()
        if existe:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ya existe un equipo con ese nombre",
            )

        equipo = EquipoBase(nombre=body.nombre)
        session.add(equipo)
        session.commit()
        session.refresh(equipo)
        return equipo
    
#=======================================================================================

    def listar(self, session: Session, filtros: FiltrosEquipo):
        query = (
            select(EquipoBase)
            .options(selectinload(EquipoBase.integrantes))
            .order_by(EquipoBase.id)
            .limit(filtros.limit)
            .offset(filtros.offset)
        )
        return session.exec(query).scalars().all()

#=======================================================================================

    def _obtener_equipo_query(self, equipo_id: int):
        query = (
            select(EquipoBase)
            .where(EquipoBase.id == equipo_id)
            .options(
                selectinload(EquipoBase.integrantes)
                    .selectinload(IntegranteEquipoBase.pokemon)
                    .selectinload(PokemonBase.resumen)
                    .selectinload(ListarPokemonBase.tipos),

                selectinload(EquipoBase.integrantes)
                    .selectinload(IntegranteEquipoBase.movimientos)
                    .selectinload(MovimientoIntegrante.movimiento)
                    .selectinload(MovimientoBase.tipo),
            )
        )
        return query

    def obtener_por_id(self, session: Session, equipo_id: int):
        query = self._obtener_equipo_query(equipo_id)
        equipo = session.exec(query).scalars().first()
        if not equipo:
            raise HTTPException(status_code=404, detail="Equipo no encontrado")
        return equipo

#=======================================================================================

    def actualizar(self, session: Session, equipo_id: int, body: ActualizarEquipoBody):
        equipo = self.obtener_por_id(session, equipo_id)

        duplicado = session.exec(
            select(EquipoBase)
            .where(EquipoBase.nombre == body.nombre)
            .where(EquipoBase.id != equipo_id)
        ).first()
        if duplicado:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ya existe un equipo con ese nombre",
            )

        equipo.nombre = body.nombre
        session.add(equipo)
        session.commit()
        session.refresh(equipo)
        return equipo
    
#=======================================================================================

    def eliminar(self, session: Session, equipo_id: int):
        equipo = self.obtener_por_id(session, equipo_id)

        integrantes = session.exec(
            select(IntegranteEquipoBase).where(
                IntegranteEquipoBase.equipo_id == equipo_id
            )
        ).scalars().all()

        for integrante in integrantes:
            for mov in list(integrante.movimientos):
                session.delete(mov)

            session.delete(integrante)

        session.delete(equipo)
        session.commit()
        return equipo

#=======================================================================================

    def agregar_integrante(
        self,
        session: Session,
        equipo_id: int,
        body: CrearIntegranteSimpleBody,
        db_pokemon,
    ):
        self.obtener_por_id(session, equipo_id)

        db_pokemon.obtener_pok_por_id(session, body.id_pokemon)

        contar_integrante = session.exec(
            select(IntegranteEquipoBase)
            .where(IntegranteEquipoBase.equipo_id == equipo_id)
        ).all()
        if len(contar_integrante) >= 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El equipo ya tiene 6 integrantes",
            )

        integrante = IntegranteEquipoBase(
            equipo_id=equipo_id,
            pokemon_id=body.id_pokemon,
            apodo=body.apodo,
        )
        session.add(integrante)
        session.commit()
        session.refresh(integrante)
        return integrante
    
#=======================================================================================

    def agregar_movimiento(
        self,
        session: Session,
        equipo_id: int,
        integrante_id: int,
        body: AgregarMovimientoBody,
        db_pokemon,
    ):
        self.obtener_por_id(session, equipo_id)

        integrante = session.get(IntegranteEquipoBase, integrante_id)
        if not integrante or integrante.equipo_id != equipo_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Integrante no encontrado",
            )

        db_pokemon.obtener_mov_por_id(session, body.id_movimiento)

        contar_movimientos = session.exec(
            select(MovimientoIntegrante).where(
                MovimientoIntegrante.integrante_id == integrante_id
            )
        ).all()
        if len(contar_movimientos) >= 4:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El integrante ya tiene 4 movimientos",
            )
        existe = session.exec(
            select(MovimientoIntegrante)
            .where(MovimientoIntegrante.integrante_id == integrante_id)
            .where(MovimientoIntegrante.movimiento_id == body.id_movimiento)
        ).first()
        if existe:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El movimiento ya fue agregado",
            )

        mov = MovimientoIntegrante(
            integrante_id=integrante_id,
            movimiento_id=body.id_movimiento,
        )
        session.add(mov)
        session.commit()
        session.refresh(mov)
        return mov
    
#=======================================================================================

    def agregar_movimiento_a_integrante(
        self,
        session: Session,
        equipo_id: int,
        integrante_id: int,
        id_movimiento: int,
    ) -> MovimientoIntegrante:
        integrante = session.get(IntegranteEquipoBase, integrante_id)
        if not integrante or integrante.equipo_id != equipo_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Integrante no encontrado")

        contar_movimientos = (
            session.exec(
                select(func.count())
                .select_from(MovimientoIntegrante)
                .where(MovimientoIntegrante.integrante_id == integrante_id)
            ).one()[0]
        )
        if contar_movimientos >= 4:
            raise HTTPException(status_code=400, detail="El integrante ya tiene 4 movimientos")

        mov_base = session.get(MovimientoBase, id_movimiento)
        if not mov_base:
            raise HTTPException(status_code=404, detail="Movimiento no encontrado")

        ya_tiene = session.exec(
            select(
                exists().where(
                    and_(
                        MovimientoIntegrante.integrante_id == integrante_id,
                        MovimientoIntegrante.movimiento_id == id_movimiento,
                    )
                )
            )
        ).scalar()
        if ya_tiene:
            raise HTTPException(status_code=400, detail="El movimiento ya fue agregado")

        puede = session.exec(
            select(
                exists().where(
                    and_(
                        PokemonMovimientoIntermedia.pokemon_id == integrante.pokemon_id,
                        PokemonMovimientoIntermedia.movimiento_id == id_movimiento,
                    )
                )
            )
        ).scalar()
        if not puede:
            raise HTTPException(status_code=400, detail="El Pokémon no puede aprender el movimiento")

        rel = MovimientoIntegrante(
            integrante_id=integrante_id,
            movimiento_id=id_movimiento,
        )
        session.add(rel)
        session.commit()
        session.refresh(rel)
        return rel

#=======================================================================================

    def obtener_integrante(
        self,
        session,
        equipo_id: int,
        integrante_id: int,
    ) -> IntegranteEquipoBase:
        query = (
            select(IntegranteEquipoBase)
            .where(
                IntegranteEquipoBase.id == integrante_id,
                IntegranteEquipoBase.equipo_id == equipo_id,
            )
            .options(
                selectinload(IntegranteEquipoBase.pokemon),
                selectinload(IntegranteEquipoBase.movimientos)
                    .selectinload(MovimientoIntegrante.movimiento),
            )
        )
        integrante = session.exec(query).scalar_one_or_none()
        if integrante is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Integrante no encontrado",
            )
        return integrante
    
#=======================================================================================

    def editar_integrante(
        self,
        session: Session,
        equipo_id: int,
        integrante_id: int,
        body: EditarIntegranteBody,
    ):
        integrante = session.get(IntegranteEquipoBase, integrante_id)
        if not integrante or integrante.equipo_id != equipo_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Integrante no encontrado",
            )

        if body.movimientos is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El cuerpo debe incluir el campo 'movimientos' (puede ser []).",
            )
        mov_ids = list(body.movimientos)

        if body.apodo is not None:
            integrante.apodo = body.apodo
            session.add(integrante)

        if len(mov_ids) > 4:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Un integrante no puede tener más de 4 movimientos",
            )

        if len(mov_ids) != len(set(mov_ids)):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Movimientos duplicados",
            )

        existen = {mid for (mid,) in session.exec(
            select(MovimientoBase.id).where(MovimientoBase.id.in_(mov_ids))
        ).all()}
        faltan = [m for m in mov_ids if m not in existen]
        if faltan:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="IDs de movimiento inexistentes",
            )

        aprendibles = {
            mid for (mid,) in session.exec(
                select(PokemonMovimientoIntermedia.movimiento_id)
                .where(PokemonMovimientoIntermedia.pokemon_id == integrante.pokemon_id)
                .where(PokemonMovimientoIntermedia.movimiento_id.in_(mov_ids))
            ).all()
        }
        no_aprendibles = [m for m in mov_ids if m not in aprendibles]
        if no_aprendibles:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El Pokémon no puede aprender cierto movimiento",
            )

        session.exec(
            MovimientoIntegrante.__table__.delete().where(
                MovimientoIntegrante.integrante_id == integrante_id
            )
        )
        for mid in mov_ids:
            session.add(
                MovimientoIntegrante(
                    integrante_id=integrante_id,
                    movimiento_id=mid,
                )
            )

        session.commit()
        session.refresh(integrante)
        return integrante

#=======================================================================================

    def eliminar_integrante(self, session: Session, equipo_id: int, integrante_id: int) -> None:
        integrante = session.get(IntegranteEquipoBase, integrante_id)
        if not integrante or integrante.equipo_id != equipo_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Integrante no encontrado",
            )

        for mov in list(integrante.movimientos):
            session.delete(mov)

        session.delete(integrante)
        session.commit()

#=============================AYUDAS DE SALIDA===========================================

def pokemon_db_salida(pok: PokemonBase) -> InfoBasicaPokemon:
    tipos: list[Tipo] = []
    for tipo in pok.resumen.tipos:
        tipos.append(Tipo(id=tipo.id, nombre=tipo.nombre))

    estadisticas_salida = None
    if pok.estadisticas:
        est = pok.estadisticas
        if isinstance(est, list):
            est = est[0]

        estadisticas_salida = EstadisticasSalida(
            ataque=est.ataque,
            defensa=est.defensa,
            ataque_especial=est.ataque_especial,
            defensa_especial=est.defensa_especial,
            puntos_de_golpe=est.puntos_de_golpe,
            velocidad=est.velocidad,
        )

    return InfoBasicaPokemon(
        id=pok.id,
        nombre=pok.resumen.nombre,
            imagen=pok.resumen.imagen,
            estadisticas=estadisticas_salida,
            tipos=tipos,
        )

def integrante_db_salida(integrante):
    movs_src = integrante.movimientos or []

    movimientos_salida: list[ListarMovimientoSalida] = []
    for m in movs_src:
        movimientos_salida.append(movimiento_db_salida(m))

    pokemon_salida = pokemon_db_salida(integrante.pokemon)

    return IntegranteEquipo(
        id=integrante.id,
        apodo=integrante.apodo,
        pokemon=pokemon_salida,
        movimientos=movimientos_salida,
    )

def equipo_db_salida(equipo):
    integrs_src = equipo.integrantes or []

    integrantes_salida: list[IntegranteEquipo] = []
    for i in integrs_src:
        integrantes_salida.append(integrante_db_salida(i))

    return EquipoDetalle(
        id=equipo.id,
        nombre=equipo.nombre,
        integrantes=integrantes_salida,
    )

def movimiento_db_salida(rel: MovimientoIntegrante) -> ListarMovimientoSalida:
    mov_base: MovimientoBase = rel.movimiento
    tipo = MovimientoTipoSalida(id=mov_base.tipo.id, nombre=mov_base.tipo.nombre)

    return ListarMovimientoSalida(
        id=mov_base.id,
        nombre=mov_base.nombre,
        tipo=tipo,
        categoria=mov_base.categoria,
        potencia=mov_base.potencia,
        precision=mov_base.precision,
        usos=mov_base.pp,
        efecto=mov_base.efecto,
    )
