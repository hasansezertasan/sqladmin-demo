import dataclasses

from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, String, create_engine
from sqlalchemy.orm import (
    DeclarativeBase,
    MappedAsDataclass,
    declarative_base,
    relationship,
    sessionmaker,
    Mapped,
    mapped_column,
)
from uuid import UUID as PyUUID
from uuid import uuid4

from sqlalchemy.dialects.postgresql import JSON, UUID


Base = declarative_base()
class MappedBase(MappedAsDataclass, DeclarativeBase):
    pass


engine = create_engine(
    "sqlite:///example.db",
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(bind=engine)


class User(Base):
    __tablename__ = "users"

    uuid: Mapped[PyUUID] = mapped_column(UUID, primary_key=True, default=uuid4)
    name: Mapped[str]

    def __str__(self) -> str:
        return f"User {self.uuid}"


class Author(Base):
    __tablename__ = "authors"

    id = Column(Integer, primary_key=True)

    first_name = Column(String)
    last_name = Column(String)

    books = relationship("Book", back_populates="author")

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    year = Column(Integer)
    author_id = Column(Integer, ForeignKey("authors.id"), nullable=False)
    data = Column(String)

    author = relationship("Author", back_populates="books")

    def __str__(self):
        return self.title


class PersonWithDateTime(Base):
    __tablename__ = "users_with_datetime"

    member_id = Column(Integer, primary_key=True)
    version = Column(String, primary_key=True)
    date = Column(DateTime, primary_key=True)


class MappedUser(MappedBase):
    __tablename__ = "mapped_users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, init=False)
    name: Mapped[str] = mapped_column(String(length=16), init=True)
    email: Mapped[str] = mapped_column(String, unique=True)

class ExtraModel(Base):
    __tablename__ = "extra_model"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    extra: Mapped[dict[any, any]] = mapped_column(JSON)


Base.metadata.create_all(engine)  # Create tables
MappedBase.metadata.create_all(engine)  # Create tables for mapped base

print(dataclasses.is_dataclass(User))  # True
print(dataclasses.is_dataclass(MappedUser))  # True