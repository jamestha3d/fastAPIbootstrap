from fastapi import FastAPI
from src.books.routes import book_router
from src.auth.routes import auth_router
from contextlib import asynccontextmanager
from src.db.main import init_db
from .reviews.routes import review_router


@asynccontextmanager # to determine code that runsthrough the lifespan of our app
async def life_span(app:FastAPI):
    print(f"server is starting...")
    await init_db()
    yield  # yield used to demarcate code that runs before and after the server runs
    print(f"server has been stopped!")
# uvicorn src:app --reload

version = "v1"
app = FastAPI(
    title = "Book", # Swagger
    description = "REST API",
    version=version,
    # lifespan=life_span # Removing lifespan function so that db does not initialized on server start
)

app.include_router(book_router, prefix=f"/api/{version}/books", tags=['books'])
app.include_router(auth_router, prefix=f"/api/{version}/auth", tags=['auth'])
app.include_router(review_router, prefix=f"/api/{version}/reviews", tags=['reviews'])