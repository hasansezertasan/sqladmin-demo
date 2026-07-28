from datetime import date, datetime
from decimal import Decimal
from enum import Enum as PyEnum
from typing import Optional
from uuid import UUID as PyUUID
from uuid import uuid4

from sqlalchemy import (
    JSON,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    create_engine,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    MappedAsDataclass,
    declarative_base,
    mapped_column,
    relationship,
    sessionmaker,
)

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
    password: Mapped[str]

    @property
    def is_superadmin(self) -> bool:
        return self.name == "superadmin"

    def __str__(self) -> str:
        return self.name


class MappedUser(MappedBase):
    __tablename__ = "mapped_users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, init=False)
    name: Mapped[str] = mapped_column(String(length=16), init=True)
    email: Mapped[str] = mapped_column(String, unique=True)
    is_superuser: Mapped[bool] = mapped_column(default=False)


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str]

    books: Mapped[list["Book"]] = relationship(
        "Book",
        back_populates="author",
    )

    # For testing AJAX references in forms
    ajax_books: Mapped[list["Book"]] = relationship(
        "Book",
        back_populates="ajax_author",
        overlaps="books",
    )

    def __str__(self) -> str:
        return self.full_name


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str]
    year: Mapped[int]

    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"))
    author: Mapped["Author"] = relationship(
        "Author",
        back_populates="books",
        foreign_keys=[author_id],
        overlaps="ajax_books",
    )

    ajax_author: Mapped["Author"] = relationship(
        "Author",
        back_populates="ajax_books",
        foreign_keys=[author_id],
        overlaps="author,books",
    )

    def __str__(self) -> str:
        return f"{self.title} ({self.year})"


class Type(str, PyEnum):
    TYPE_A = "Type A"
    TYPE_B = "Type B"
    TYPE_C = "Type C"


class AllFeaturesModel(Base):
    __tablename__ = "all_features"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    type: Mapped[str]
    enum_type: Mapped[Type] = mapped_column(Enum(Type))
    password: Mapped[Optional[str]]
    is_active: Mapped[bool]
    int_value: Mapped[int]
    float_value: Mapped[Decimal]

    user_id: Mapped[int] = mapped_column(ForeignKey("users.uuid"))
    user: Mapped[User] = relationship("User")

    data: Mapped[dict] = mapped_column(JSON)
    posted_at: Mapped[date]
    created_at: Mapped[datetime]


class NonCreatableAllFeaturesModel(AllFeaturesModel):
    pass


class NonEditableAllFeaturesModel(AllFeaturesModel):
    pass


class NonDeletableAllFeaturesModel(AllFeaturesModel):
    pass


class NonViewableAllFeaturesModel(AllFeaturesModel):
    pass


class NonExportableAllFeaturesModel(AllFeaturesModel):
    pass


class CustomTemplateAllFeaturesModel(AllFeaturesModel):
    pass


class Article(Base):
    """Demo model for recent form features: rich-text editor + auto-resizing
    textarea with a character counter."""

    __tablename__ = "articles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str]
    summary: Mapped[str] = mapped_column(Text)  # auto-resizing textarea
    content: Mapped[str] = mapped_column(Text)  # rich text (WYSIWYG) editor

    def __str__(self) -> str:
        return self.title


class EditorShowcase(Base):
    """One column per shipped rich-text editor, to showcase all of them."""

    __tablename__ = "editor_showcase"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str]
    ckeditor: Mapped[str] = mapped_column(Text)
    tinymce: Mapped[str] = mapped_column(Text)
    quill: Mapped[str] = mapped_column(Text)
    summernote: Mapped[str] = mapped_column(Text)

    def __str__(self) -> str:
        return self.title


Base.metadata.create_all(engine)  # Create tables
MappedBase.metadata.create_all(engine)  # Create tables for mapped base
