from fastapi import FastAPI
from contextlib import asynccontextmanager

from sqlmodel import SQLModel, Session

from routes.pokemon import router as pokemon_router
from routes.equipos import router as equipos_router
from seed.pokemons import load_movimientos, load_pokemons
from fastapi.middleware.cors import CORSMiddleware
import dependencies.sqlmodel as db

@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_engine()
    SQLModel.metadata.create_all(db.engine)

    with Session(db.engine) as session:
        load_pokemons(session)
        load_movimientos(session)

    yield


app = FastAPI(title="Pokemon API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(pokemon_router, prefix="/api")
app.include_router(equipos_router, prefix="/api")
