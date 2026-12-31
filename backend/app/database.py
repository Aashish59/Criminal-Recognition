from pathlib import Path

import numpy as np
from sqlalchemy import LargeBinary, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "faces.db"
engine = create_engine(f"sqlite:///{DB_PATH}")


class Base(DeclarativeBase):
    pass


class Person(Base):
    __tablename__ = "people"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    details:Mapped[str]
    image_path: Mapped[str] = mapped_column(unique=True)
    embedding: Mapped[bytes] = mapped_column(LargeBinary)


def create_tables():
    Base.metadata.create_all(engine)


def add_person(name, details, image_path, embedding):
    person = Person(
        name=name,
        details=details,
        image_path=image_path,
        embedding=embedding.astype(np.float32).tobytes(),
    )
    with Session(engine) as session:
        session.add(person)
        session.commit()


def get_people():
    with Session(engine) as session:
        return session.scalars(select(Person)).all()


def get_person(person_id):
    with Session(engine) as session:
        return session.get(Person, person_id)

def unpack_embedding(person):
    return np.frombuffer(person.embedding, dtype=np.float32)