from fastapi import FastAPI

app = FastAPI(title="Library Management API")


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}


# TODO: configure the PostgreSQL database from environment variables.
# TODO: define the Peewee model for a book.
# TODO: add the lifespan hook and create the database table.
# TODO: add Pydantic input and output models.
# TODO: add the database dependency.
# TODO: implement GET, POST, PUT, and DELETE /books routes.
