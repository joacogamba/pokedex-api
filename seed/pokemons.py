import csv
import os

from sqlalchemy import select
from sqlmodel import Session
from models.pokemons import EstadisticaPokemon, EvolucionPokemon, ListarPokemonBase, MovimientoBase, PokemonBase, PokemonMovimientoIntermedia, PokemonTipoIntermedia, TipoBase, TipoDebilidad

BASE_DIR = BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")


def obtener_nombre_tipo():
    path = os.path.join(DATA_DIR, "type_names.csv")
    type_names = {}

    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            if linea["local_language_id"] == "7":
                type_id = int(linea["type_id"])
                type_names[type_id] = linea["name"]

    return type_names


def obtener_efecto():
    path = os.path.join(DATA_DIR, "move_effect_prose.csv")
    efectos = {}
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            effect_id = int(linea["move_effect_id"])
            efectos[effect_id] = linea["short_effect"]

        return efectos


def obtener_categoria():
    path = os.path.join(DATA_DIR, "move_damage_class_prose.csv")
    categorias = {}
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            if linea["local_language_id"] == "7":
                categoria_id = int(linea["move_damage_class_id"])
                categorias[categoria_id] = linea["name"]

        return categorias


def pokemon_por_huevo():
    path_moves = os.path.join(DATA_DIR, "pokemon_moves.csv")
    path_pokemon = os.path.join(DATA_DIR, "pokemon.csv")
    filtrado_por_huevo = {}
    with open(path_moves, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            if linea["pokemon_move_method_id"] == "2":
                move_id = int(linea["move_id"])
                pokemon_id = int(linea["pokemon_id"])
                if move_id not in filtrado_por_huevo:
                    filtrado_por_huevo[move_id] = [pokemon_id]
                else:
                    if pokemon_id not in filtrado_por_huevo[move_id]:
                        filtrado_por_huevo[move_id].append(pokemon_id)

    info_pokemon_por_huevo = {}
    with open(path_pokemon, encoding="utf-8") as e:
        reader = csv.DictReader(e)
        for linea in reader:
            pokemon_id = int(linea["id"])
            info_pokemon_por_huevo[pokemon_id] = {
                "id": pokemon_id,
                "imagen": (
                    f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{pokemon_id}.png"
                ),
                "nombre": linea["identifier"],
                "altura": float(linea["height"]) / 10,
                "peso": float(linea["weight"]) / 10,
            }
    resultado = {}
    for move_id, pokemons in filtrado_por_huevo.items():
        lista_pokemons = []
        for p_id in pokemons:
            if p_id in info_pokemon_por_huevo:
                lista_pokemons.append(info_pokemon_por_huevo[p_id])
        resultado[move_id] = lista_pokemons
    return resultado


def pokemon_por_nivel():
    path_moves = os.path.join(DATA_DIR, "pokemon_moves.csv")
    path_pokemon = os.path.join(DATA_DIR, "pokemon.csv")
    filtrado_por_nivel = {}
    with open(path_moves, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            if linea["pokemon_move_method_id"] == "1":
                move_id = int(linea["move_id"])
                pokemon_id = int(linea["pokemon_id"])
                if move_id not in filtrado_por_nivel:
                    filtrado_por_nivel[move_id] = [pokemon_id]
                else:
                    if pokemon_id not in filtrado_por_nivel[move_id]:
                        filtrado_por_nivel[move_id].append(pokemon_id)

    info_pokemon_por_nivel = {}
    with open(path_pokemon, encoding="utf-8") as e:
        reader = csv.DictReader(e)
        for linea in reader:
            pokemon_id = int(linea["id"])
            info_pokemon_por_nivel[pokemon_id] = {
                "id": pokemon_id,
                "imagen": (
                    f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{pokemon_id}.png"
                ),
                "nombre": linea["identifier"],
                "altura": float(linea["height"]) / 10,
                "peso": float(linea["weight"]) / 10,
            }
    resultado = {}
    for move_id, pokemons in filtrado_por_nivel.items():
        lista_pokemons = []
        for p_id in pokemons:
            if p_id in info_pokemon_por_nivel:
                lista_pokemons.append(info_pokemon_por_nivel[p_id])
        resultado[move_id] = lista_pokemons
    return resultado


def pokemon_por_maquina():
    path_moves = os.path.join(DATA_DIR, "pokemon_moves.csv")
    path_pokemon = os.path.join(DATA_DIR, "pokemon.csv")
    filtrado_por_maquina = {}
    with open(path_moves, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            if linea["pokemon_move_method_id"] == "4":
                move_id = int(linea["move_id"])
                pokemon_id = int(linea["pokemon_id"])
                if move_id not in filtrado_por_maquina:
                    filtrado_por_maquina[move_id] = [pokemon_id]
                else:
                    if pokemon_id not in filtrado_por_maquina[move_id]:
                        filtrado_por_maquina[move_id].append(pokemon_id)

    info_pokemon_por_maquina = {}
    with open(path_pokemon, encoding="utf-8") as e:
        reader = csv.DictReader(e)
        for linea in reader:
            pokemon_id = int(linea["id"])
            info_pokemon_por_maquina[pokemon_id] = {
                "id": pokemon_id,
                "imagen": (
                    f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{pokemon_id}.png"
                ),
                "nombre": linea["identifier"],
                "altura": float(linea["height"]) / 10,
                "peso": float(linea["weight"]) / 10,
            }
    resultado = {}
    for move_id, pokemons in filtrado_por_maquina.items():
        lista_pokemons = []
        for p_id in pokemons:
            if p_id in info_pokemon_por_maquina:
                lista_pokemons.append(info_pokemon_por_maquina[p_id])
        resultado[move_id] = lista_pokemons
    return resultado


def obtener_tipo():
    path = os.path.join(DATA_DIR, "moves.csv")
    move_tipos = {}

    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            try:
                move_id = int(linea["id"])
            except (KeyError, ValueError):
                continue

            try:
                type_id = int(linea.get("type_id", "").strip())
            except (ValueError, AttributeError):
                type_id = None

            power_raw = linea.get("power", "").strip()
            if power_raw == "":
                potencia = 0
            else:
                try:
                    potencia = int(power_raw)
                except ValueError:
                    potencia = 0

            accuracy = linea.get("accuracy", "")
            if accuracy == "":
                precision = 0
            else:
                try:
                    precision = int(accuracy)
                except ValueError:
                    precision = 0

            pp = linea.get("pp", "")
            if pp == "":
                usos = 0
            else:
                try:
                    usos = int(pp)
                except ValueError:
                    usos = 0

            effect_id = linea.get("effect_id", "")
            if effect_id == "":
                id_efecto = 0
            else:
                try:
                    id_efecto = int(effect_id)
                except ValueError:
                    id_efecto = 0

            damage_class_id = linea.get("damage_class_id", "")
            if damage_class_id == "":
                categ_id = 0
            else:
                try:
                    categ_id = int(damage_class_id)
                except ValueError:
                    categ_id = 0

            move_tipos[move_id] = [
                type_id,
                potencia,
                precision,
                usos,
                id_efecto,
                categ_id,
            ]

    return move_tipos

def load_movimientos(session: Session) -> None:
    existe = session.exec(select(MovimientoBase).limit(1)).first()
    if existe:
        return

    movement_types = obtener_tipo()
    type_names = obtener_nombre_tipo()
    efectos = obtener_efecto()
    categorias = obtener_categoria()
    pok_huevo = pokemon_por_huevo()
    pok_nivel = pokemon_por_nivel()
    pok_maquina = pokemon_por_maquina()

    for tipo_id, nombre_tipo in type_names.items():
        if not session.get(TipoBase, tipo_id):
            session.add(TipoBase(id=tipo_id, nombre=nombre_tipo))
    session.commit()

    path = os.path.join(DATA_DIR, "move_names.csv")
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            try:
                if linea["local_language_id"] != "7":
                    continue

                move_id = int(linea["move_id"])
                nombre = linea["name"]

                mov_data = movement_types.get(move_id)
                if not mov_data:
                    continue

                tipo_id, potencia, precision, usos, id_efecto, categ_id = mov_data

                nombre_tipo = type_names.get(tipo_id, "")
                nom_efecto = efectos.get(id_efecto, "")
                nom_categoria = categorias.get(categ_id, "")

                mov_db = session.get(MovimientoBase, move_id)
                if not mov_db:
                    mov_db = MovimientoBase(
                        id=move_id,
                        nombre=nombre,
                        tipo_id=tipo_id,
                        categoria=nom_categoria,
                        potencia=potencia,
                        precision=precision,
                        pp=usos,
                        efecto=nom_efecto,
                    )
                    session.add(mov_db)
                else:
                    mov_db.nombre = nombre
                    mov_db.tipo_id = tipo_id
                    mov_db.categoria = nom_categoria
                    mov_db.potencia = potencia
                    mov_db.precision = precision
                    mov_db.pp = usos
                    mov_db.efecto = nom_efecto

                for p in pok_huevo.get(move_id, []):
                    pid = p["id"]
                    if not session.get(PokemonBase, pid):
                        continue
                    if not session.get(PokemonMovimientoIntermedia, (pid, move_id)):
                        session.add(
                            PokemonMovimientoIntermedia(
                                pokemon_id=pid,
                                movimiento_id=move_id,
                                metodo_aprendizaje="huevo",
                            )
                        )

                for p in pok_nivel.get(move_id, []):
                    pid = p["id"]
                    if not session.get(PokemonBase, pid):
                        continue
                    if not session.get(PokemonMovimientoIntermedia, (pid, move_id)):
                        session.add(
                            PokemonMovimientoIntermedia(
                                pokemon_id=pid,
                                movimiento_id=move_id,
                                metodo_aprendizaje="nivel",
                            )
                        )

                for p in pok_maquina.get(move_id, []):
                    pid = p["id"]
                    if not session.get(PokemonBase, pid):
                        continue
                    if not session.get(PokemonMovimientoIntermedia, (pid, move_id)):
                        session.add(
                            PokemonMovimientoIntermedia(
                                pokemon_id=pid,
                                movimiento_id=move_id,
                                metodo_aprendizaje="maquina",
                            )
                        )

            except (KeyError, ValueError):
                continue

    session.commit()


# ================================================================================================


def load_type_names_es():
    path = os.path.join(DATA_DIR, "type_names.csv")
    type_names = {}

    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            if linea["local_language_id"] == "7":
                type_id = int(linea["type_id"])
                type_names[type_id] = linea["name"]

    return type_names


def load_pokemon_types():
    path = os.path.join(DATA_DIR, "pokemon_types.csv")
    pokemon_types = {}

    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            pokemon_id = int(linea["pokemon_id"])
            type_id = int(linea["type_id"])
            if pokemon_id not in pokemon_types:
                pokemon_types[pokemon_id] = []
            pokemon_types[pokemon_id].append(type_id)

    return pokemon_types


def load_debilidades_por_tipo():
    path = os.path.join(DATA_DIR, "type_efficacy.csv")
    debilidades = {}

    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            atacante = int(linea["damage_type_id"])
            defensor = int(linea["target_type_id"])
            daño = int(linea["damage_factor"])

            if daño == 200:
                if defensor not in debilidades:
                    debilidades[defensor] = set()
                debilidades[defensor].add(atacante)

    return debilidades


def load_stats():
    path = os.path.join(DATA_DIR, "stat_names.csv")
    path2 = os.path.join(DATA_DIR, "pokemon_stats.csv")
    stats_name = {}
    stat_name_mapa = {
        "PS": "puntos_de_golpe",
        "Ataque": "ataque",
        "Defensa": "defensa",
        "Ataque Especial": "ataque_especial",
        "Defensa Especial": "defensa_especial",
        "Velocidad": "velocidad",
    }

    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            if linea["local_language_id"] == "7":
                stat_id = int(linea["stat_id"])
                stats_name[stat_id] = linea["name"]

    stat_pokemon = {}

    with open(path2, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            pokemon_id = int(linea["pokemon_id"])
            stat_id = int(linea["stat_id"])
            base_stat = int(linea["base_stat"])
            stat_name = stats_name.get(stat_id)
            raw_stat_name = stats_name.get(stat_id)
            stat_name = stat_name_mapa.get(raw_stat_name)

            if stat_name:
                if pokemon_id not in stat_pokemon:
                    stat_pokemon[pokemon_id] = {}
                stat_pokemon[pokemon_id][stat_name] = base_stat

    for pokemon_id in stat_pokemon:
        for stat in stat_name_mapa.values():
            if stat not in stat_pokemon[pokemon_id]:
                stat_pokemon[pokemon_id][stat] = 0

    return stat_pokemon


def load_evolutions():
    path = os.path.join(DATA_DIR, "pokemon_evolutions.csv")
    evoluciones = {}

    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            pokemon_id = int(linea["id"])
            evo_id = int(linea["evolution_id"])
            if pokemon_id not in evoluciones:
                evoluciones[pokemon_id] = []
            evoluciones[pokemon_id].append(evo_id)

    return evoluciones


def load_moves_pokemon():
    path1 = os.path.join(DATA_DIR, "pokemon_moves.csv")
    path2 = os.path.join(DATA_DIR, "move_names.csv")
    path3 = os.path.join(DATA_DIR, "moves.csv")
    path4 = os.path.join(DATA_DIR, "move_effect_prose.csv")

    categorias = {
        "1": "estado",
        "2": "fisico",
        "3": "especial",
    }
    nombres_movimientos = {}

    with open(path2, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            if linea["local_language_id"] == "7":
                move_id = int(linea["move_id"])
                nombres_movimientos[move_id] = linea["name"]

    nombres_tipos = load_type_names_es()
    efectos_movimientos = {}

    with open(path4, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            effect_id = linea["move_effect_id"]
            efectos_movimientos[effect_id] = linea["short_effect"]

    movs_info = {}

    with open(path3, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            move_id = int(linea["id"])
            tipo_id = int(linea["type_id"]) if linea["type_id"] else 0
            effect_id = linea["effect_id"]
            movs_info[move_id] = {
                "tipo": {
                    "id": tipo_id,
                    "nombre": nombres_tipos.get(tipo_id, "Desconocido"),
                },
                "categoria": categorias.get(linea["damage_class_id"], "Desconocido"),
                "potencia": int(linea["power"]) if linea["power"] else 0,
                "precision": int(linea["accuracy"]) if linea["accuracy"] else 0,
                "usos": int(linea["pp"]) if linea["pp"] else 0,
                "efecto": efectos_movimientos.get(effect_id, ""),
            }

    movimientos_por_pokemon = {}

    with open(path1, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linea in reader:
            pokemon_id = int(linea["pokemon_id"])
            move_id = int(linea["move_id"])
            metodo_aprendizaje = int(linea["pokemon_move_method_id"])

            if move_id not in movs_info:
                continue
            metodo = None
            if metodo_aprendizaje == 1:
                metodo = "nivel"
            elif metodo_aprendizaje == 2:
                metodo = "huevo"
            elif metodo_aprendizaje == 4:
                metodo = "maquina"
            else:
                continue

            if pokemon_id not in movimientos_por_pokemon:
                movimientos_por_pokemon[pokemon_id] = {
                    "nivel": [],
                    "maquina": [],
                    "huevo": [],
                }
            movimiento = {
                "id": move_id,
                "nombre": nombres_movimientos.get(move_id, "Desconocido"),
                "tipo": movs_info[move_id]["tipo"],
                "categoria": movs_info[move_id]["categoria"],
                "potencia": movs_info[move_id]["potencia"],
                "precision": movs_info[move_id]["precision"],
                "usos": movs_info[move_id]["usos"],
                "efecto": movs_info[move_id]["efecto"],
            }
            movimientos_por_pokemon[pokemon_id][metodo].append(movimiento)

    return movimientos_por_pokemon


def load_pokemons(session: Session) -> None:
    existe = session.exec(select(PokemonBase).limit(1)).first()
    if existe:
        return

    type_names = load_type_names_es()
    pokemon_types = load_pokemon_types()
    debilidades_por_tipo = load_debilidades_por_tipo()
    stats_por_pokemon = load_stats()
    evoluciones_por_pokemon = load_evolutions()
    movimientos_por_pokemon = load_moves_pokemon()

    _tipos_y_debilidades(session, type_names, debilidades_por_tipo)
    session.commit()

    csv_path = os.path.join(DATA_DIR, "pokemon.csv")
    with open(csv_path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            _agregar_pok_de_csv(
                session=session,
                row=row,
                pokemon_types=pokemon_types,
                stats_por_pokemon=stats_por_pokemon,
                evoluciones_por_pokemon=evoluciones_por_pokemon,
                movimientos_por_pokemon=movimientos_por_pokemon,
            )

    session.commit()

#==========================================AUXILIARES=====================================================================

def _tipos_y_debilidades(
    session: Session,
    type_names: dict,
    debilidades_por_tipo: dict,
) -> None:

    for tipo_id, nombre in type_names.items():
        if not session.get(TipoBase, tipo_id):
            session.add(TipoBase(id=tipo_id, nombre=nombre))
    session.commit()

    for defensor_id, atacantes in debilidades_por_tipo.items():
        for atacante_id in atacantes:
            if not session.get(TipoDebilidad, (defensor_id, atacante_id)):
                session.add(TipoDebilidad(tipo_id=defensor_id, debil_id=atacante_id))


def _agregar_pok_de_csv(
    session: Session,
    row: dict,
    pokemon_types: dict,
    stats_por_pokemon: dict,
    evoluciones_por_pokemon: dict,
    movimientos_por_pokemon: dict,
) -> None:
    try:
        pid = int(row["id"])
    except (ValueError, TypeError):
        return

    nombre = row.get("identifier")
    altura = float(row["height"]) / 10 if row.get("height") else None
    peso   = float(row["weight"])  / 10 if row.get("weight")  else None
    imagen = f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{pid}.png"

    resumen = session.get(ListarPokemonBase, pid)
    if not resumen:
        stats_dict = stats_por_pokemon.get(pid, {})
        estadistica_total = sum(stats_dict.values()) if stats_dict else 0
        session.add(ListarPokemonBase(
            id=pid, nombre=nombre, imagen=imagen, estadistica_total=estadistica_total
        ))

    if not session.get(PokemonBase, pid):
        session.add(PokemonBase(id=pid, altura=altura, peso=peso))

    stats = stats_por_pokemon.get(pid)
    if stats and not session.get(EstadisticaPokemon, pid):
        session.add(EstadisticaPokemon(
            pokemon_id=pid,
            ataque=stats["ataque"],
            defensa=stats["defensa"],
            ataque_especial=stats["ataque_especial"],
            defensa_especial=stats["defensa_especial"],
            puntos_de_golpe=stats["puntos_de_golpe"],
            velocidad=stats["velocidad"],
        ))

    for tipo_id in pokemon_types.get(pid, []):
        if not session.get(PokemonTipoIntermedia, (pid, tipo_id)):
            session.add(PokemonTipoIntermedia(pokemon_id=pid, tipo_id=tipo_id))

    for evo_id in evoluciones_por_pokemon.get(pid, []):
        if not session.get(EvolucionPokemon, (pid, evo_id)):
            session.add(EvolucionPokemon(pokemon_id=pid, evolucion_id=evo_id))

    movs = movimientos_por_pokemon.get(pid, {"nivel": [], "maquina": [], "huevo": []})
    for metodo, lista_movs in movs.items():
        for mov in lista_movs:
            mov_id = mov["id"]
            tipo_mov_id = mov["tipo"]["id"]

            if not session.get(MovimientoBase, mov_id):
                if tipo_mov_id == 0:
                    continue
                session.add(MovimientoBase(
                    id=mov_id,
                    nombre=mov["nombre"],
                    tipo_id=tipo_mov_id,
                    categoria=mov["categoria"],
                    potencia=mov["potencia"],
                    precision=mov["precision"],
                    pp=mov["usos"],
                    efecto=mov["efecto"],
                ))

            if not session.get(PokemonMovimientoIntermedia, (pid, mov_id)):
                session.add(PokemonMovimientoIntermedia(
                    pokemon_id=pid,
                    movimiento_id=mov_id,
                    metodo_aprendizaje=metodo,
                ))
