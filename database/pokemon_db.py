from fastapi import HTTPException, status
from sqlalchemy import select
from sqlmodel import Session
from models.pokemons import (
    EstadisticasSalida, EvolucionPokemon, EvolucionSalida, FiltrosMovimiento, FiltrosPokemon, ListarMovimientoSalida, ListarPokemonBase, MovimientoBase, MovimientoDetalleSalida, MovimientoPokemonSalida, MovimientoSalida, MovimientoTipoSalida, PokemonBase,
    PokemonDetalleSalida, PokemonMovimientoIntermedia, PokemonTipoIntermedia, TipoBase, TipoConDebilidadesSalida, TipoSalida
)
from sqlalchemy.orm import selectinload

class PokemonDatabase:

#===================================================================================================

    def _build_list_query_movimientos(self, filtros: FiltrosMovimiento):
        query = (
            select(MovimientoBase)
            .options(selectinload(MovimientoBase.tipo))
        )

        if filtros.nombre is not None and filtros.nombre != "":
            query = query.where(MovimientoBase.nombre.ilike(f"%{filtros.nombre}%"))

        if filtros.tipo_id is not None:
            query = query.where(MovimientoBase.tipo_id == filtros.tipo_id)

        query = query.limit(filtros.limit).offset(filtros.offset)
        return query

    def _to_listar_movimiento_salida(self, mov: MovimientoBase) -> ListarMovimientoSalida:
        tipo_out = None
        if mov.tipo:
            tipo_out = MovimientoTipoSalida(id=mov.tipo.id, nombre=mov.tipo.nombre)

        return ListarMovimientoSalida(
            id=mov.id,
            nombre=mov.nombre,
            tipo=tipo_out,
            categoria=mov.categoria,
            potencia=mov.potencia,
            precision=mov.precision,
            usos=mov.pp,
            efecto=mov.efecto,
        )

    def listar_movimientos(
        self,
        session: Session,
        filtros: FiltrosMovimiento,
    ):
        query = self._build_list_query_movimientos(filtros)
        result = session.exec(query)
        lineas = result.scalars().all()
        return [self._to_listar_movimiento_salida(m) for m in lineas]

#===============================================================================================

    def _build_get_query_movimiento_id(self, mov_id: int):
        query = (
            select(MovimientoBase)
            .options(
                selectinload(MovimientoBase.tipo)
            )
            .options(
                selectinload(MovimientoBase.pokemones)
                .selectinload(PokemonMovimientoIntermedia.pokemon)
                .selectinload(PokemonBase.resumen)
            )
            .where(MovimientoBase.id == mov_id)
        )
        return query

    def movimiento_detalle_salida(self, mov: MovimientoBase) -> MovimientoDetalleSalida:
        tipo_out = None
        if mov.tipo is not None:
            tipo_out = MovimientoTipoSalida(id=mov.tipo.id, nombre=mov.tipo.nombre)

        pokemon_por_huevo: list[MovimientoPokemonSalida] = []
        pokemon_por_nivel: list[MovimientoPokemonSalida] = []
        pokemon_por_maquina: list[MovimientoPokemonSalida] = []

        for pm in mov.pokemones:
            pk = pm.pokemon
            if pk is None:
                continue
            resumen = pk.resumen
            imagen = resumen.imagen if resumen else ""
            nombre = resumen.nombre if resumen else ""

            poke_out = MovimientoPokemonSalida(
                id=pk.id,
                imagen=imagen,
                nombre=nombre,
                altura=pk.altura,
                peso=pk.peso,
            )

            metodo = (pm.metodo_aprendizaje or "").lower()
            if metodo == "huevo":
                pokemon_por_huevo.append(poke_out)
            elif metodo == "maquina":
                pokemon_por_maquina.append(poke_out)
            else:
                pokemon_por_nivel.append(poke_out)

        return MovimientoDetalleSalida(
            id=mov.id,
            nombre=mov.nombre,
            tipo=tipo_out,
            categoria=mov.categoria,
            potencia=mov.potencia,
            precision=mov.precision,
            usos=mov.pp,
            efecto=mov.efecto,
            pokemon_por_huevo=pokemon_por_huevo,
            pokemon_por_nivel=pokemon_por_nivel,
            pokemon_por_maquina=pokemon_por_maquina,
        )


    def obtener_mov_por_id(
        self,
        session,
        mov_id: int,
    ) -> MovimientoDetalleSalida:
        query = self._build_get_query_movimiento_id(mov_id)
        mov = session.exec(query).scalar_one_or_none()

        if mov is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Movimiento no encontrado",
            )

        return self.movimiento_detalle_salida(mov)

#===============================================================================================

    def _build_list_query_listar_pokemons(self, filtros: FiltrosPokemon):
        query = (
            select(ListarPokemonBase)
            .options(selectinload(ListarPokemonBase.tipos))
        )

        if filtros.nombre:
            query = query.where(
                ListarPokemonBase.nombre.ilike(f"%{filtros.nombre}%")
            )

        if filtros.estadistica_min is not None:
            query = query.where(
                ListarPokemonBase.estadistica_total >= filtros.estadistica_min
            )

        if filtros.tipo_id is not None:
            query = (
                query.join(
                    PokemonTipoIntermedia,
                    PokemonTipoIntermedia.pokemon_id == ListarPokemonBase.id,
                )
                .where(PokemonTipoIntermedia.tipo_id == filtros.tipo_id)
                .distinct()
            )

        query = query.limit(filtros.limit).offset(filtros.offset)
        return query

    def listar_pokemones(
        self,
        session: Session,
        filtros: FiltrosPokemon,
    ) -> list[ListarPokemonBase]:
        query = self._build_list_query_listar_pokemons(filtros)
        return session.exec(query).scalars().all()

#===============================================================================================

    def _build_get_query_pokemon_id(self, pok_id: int):
        query = (
            select(PokemonBase)
            .options(
                selectinload(PokemonBase.resumen)
                .selectinload(ListarPokemonBase.tipos)
                .selectinload(TipoBase.debilidades_link)
            )

            .options(selectinload(PokemonBase.estadisticas))
            .options(
                selectinload(PokemonBase.evoluciones)
                .selectinload(EvolucionPokemon.evolucion)
            )
            .options(
                selectinload(PokemonBase.movimientos)
                .selectinload(PokemonMovimientoIntermedia.movimiento)
                .selectinload(MovimientoBase.tipo)
            )
            .where(PokemonBase.id == pok_id)
        )
        return query

    def _to_pokemon_detalle_salida(self, pok: PokemonBase) -> PokemonDetalleSalida:
        resumen = pok.resumen

        tipos_salida: list[TipoConDebilidadesSalida] = []
        for t in resumen.tipos:
            debs: list[TipoSalida] = []
            for enlace in t.debilidades_link:
                deb_tipo = enlace.debil
                if deb_tipo is None:
                    continue
                debs.append(TipoSalida(id=deb_tipo.id, nombre=deb_tipo.nombre))
            tipos_salida.append(
                TipoConDebilidadesSalida(id=t.id, nombre=t.nombre, debilidades=debs)
            )

        est = pok.estadisticas[0] if pok.estadisticas else None
        stats_salida = (
            EstadisticasSalida(
                ataque=est.ataque,
                defensa=est.defensa,
                ataque_especial=est.ataque_especial,
                defensa_especial=est.defensa_especial,
                puntos_de_golpe=est.puntos_de_golpe,
                velocidad=est.velocidad,
            )
            if est
            else None
        )

        evol_salida: list[EvolucionSalida] = []
        for evo in pok.evoluciones:
            evo_pok = evo.evolucion
            evol_salida.append(
                EvolucionSalida(id=evo_pok.id, imagen=evo_pok.imagen, nombre=evo_pok.nombre)
            )

        mov_huevo: list[MovimientoSalida] = []
        mov_maquina: list[MovimientoSalida] = []
        mov_nivel: list[MovimientoSalida] = []

        for pm in pok.movimientos:
            mov = pm.movimiento
            tipo_mov = TipoSalida(id=mov.tipo.id, nombre=mov.tipo.nombre) if mov.tipo else None

            mov_salida = MovimientoSalida(
                id=mov.id,
                nombre=mov.nombre,
                tipo=tipo_mov,
                categoria=mov.categoria,
                potencia=mov.potencia,
                precision=mov.precision,
                usos=mov.pp,
                efecto=mov.efecto,
            )

            metodo = pm.metodo_aprendizaje or ""
            if metodo == "huevo":
                mov_huevo.append(mov_salida)
            elif metodo == "maquina":
                mov_maquina.append(mov_salida)
            else:
                mov_nivel.append(mov_salida)

        return PokemonDetalleSalida(
            id=pok.id,
            nombre=resumen.nombre,
            imagen=resumen.imagen,
            altura=pok.altura,
            peso=pok.peso,
            tipos=tipos_salida,
            estadisticas=stats_salida,
            evoluciones=evol_salida,
            movimientos_huevo=mov_huevo,
            movimientos_maquina=mov_maquina,
            movimientos_nivel=mov_nivel,
        )

    def obtener_pok_por_id(
        self,
        session: Session,
        pok_id: int,
    ) -> PokemonDetalleSalida:
        query = self._build_get_query_pokemon_id(pok_id)
        pok = session.exec(query).scalar_one_or_none()

        if pok is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pokemon no encontrado",
            )

        return self._to_pokemon_detalle_salida(pok)

#===============================================================================================

    def listar_tipos(self, session) -> list[TipoSalida]:
        query = select(TipoBase).order_by(TipoBase.id)
        tipos = session.exec(query).scalars().all()
        return [TipoSalida(id=t.id, nombre=t.nombre) for t in tipos]
