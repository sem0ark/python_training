from contextlib import asynccontextmanager
from os import environ
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Response, status
from peewee import (
    CharField,
    IntegerField,
    IntegrityError,
    Model,
    PostgresqlDatabase,
)
from pydantic import BaseModel, ConfigDict, Field

database = PostgresqlDatabase(
    environ.get("POSTGRES_DB", "library"),
    host=environ.get("POSTGRES_HOST", "localhost"),
    port=int(environ.get("POSTGRES_PORT", "5432")),
    user=environ.get("POSTGRES_USER", "library"),
    password=environ.get("POSTGRES_PASSWORD", "library"),
)


class BaseModelORM(Model):
    class Meta:
        database = database


class BookORM(BaseModelORM):
    title = CharField(max_length=255)
    published_year = IntegerField()
    isbn = CharField(max_length=17, unique=True)


@asynccontextmanager
async def lifespan(_: FastAPI):
    database.connect(reuse_if_open=True)
    database.create_tables([BookORM])
    yield
    if not database.is_closed():
        database.close()


app = FastAPI(
    title="Library Management API",
    description="A live-demo application for managing books.",
    version="1.0.0",
    lifespan=lifespan,
)


class BookInput(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    published_year: int = Field(ge=0, le=3000)
    isbn: str = Field(min_length=10, max_length=17)


class BookOutput(BookInput):
    model_config = ConfigDict(from_attributes=True)

    id: int


def serialize_book(book: BookORM) -> BookOutput:
    return BookOutput.model_validate(book)


def get_database():
    database.connect(reuse_if_open=True)
    try:
        yield database
    finally:
        if not database.is_closed():
            database.close()


DbDep = Annotated[PostgresqlDatabase, Depends(get_database)]


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/books", response_model=list[BookOutput], tags=["books"])
def list_books(_: DbDep) -> list[BookOutput]:
    return [serialize_book(book) for book in BookORM.select().order_by(BookORM.id)]


@app.post(
    "/books",
    response_model=BookOutput,
    status_code=status.HTTP_201_CREATED,
    tags=["books"],
)
def create_book(book: BookInput, _: DbDep) -> BookOutput:
    try:
        created_book = BookORM.create(**book.model_dump())
    except IntegrityError:
        raise HTTPException(
            status_code=409, detail="A book with this ISBN already exists"
        )
    return serialize_book(created_book)


@app.get("/books/{book_id}", response_model=BookOutput, tags=["books"])
def get_book(book_id: int, _: DbDep) -> BookOutput:
    book = BookORM.get_or_none(BookORM.id == book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return serialize_book(book)


@app.put("/books/{book_id}", response_model=BookOutput, tags=["books"])
def update_book(book_id: int, book: BookInput, _: DbDep) -> BookOutput:
    existing_book = BookORM.get_or_none(BookORM.id == book_id)
    if existing_book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    try:
        BookORM.update(**book.model_dump()).where(BookORM.id == book_id).execute()
    except IntegrityError:
        raise HTTPException(
            status_code=409, detail="A book with this ISBN already exists"
        )
    updated_book = BookORM.get_by_id(book_id)
    return serialize_book(updated_book)


@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["books"])
def delete_book(book_id: int, _: DbDep) -> Response:
    deleted = BookORM.delete().where(BookORM.id == book_id).execute()
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Book not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
