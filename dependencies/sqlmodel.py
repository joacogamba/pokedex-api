import os
from typing import Generator, Annotated

from fastapi import Depends
from sqlmodel import Session, create_engine

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
SQLITE_FILE_PATH = os.path.join(ROOT_DIR, "database.db")

engine = None

def init_engine() -> None:
    global engine
    if engine is None:
        engine = create_engine(
            f"sqlite:///{SQLITE_FILE_PATH}",
            echo=False,
            connect_args={"check_same_thread": False},
        )

def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
