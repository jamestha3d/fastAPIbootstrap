from fastapi import FastAPI, Header, status
from fastapi.exceptions import HTTPException
from typing import Optional, List

from pydantic import BaseModel
app = FastAPI()

books = [

]

# uvicorn app.books:app --reload

class Book(BaseModel):
    id: int
    title: str
    author: str
    publisher: str
    published_date: str
    page_count: int
    language: str

    def __str__(self):
        return f"{self.title} by {self.author}"


def initialize():
    from .helpers import generate_random_book
    for i in range(3):
        generate_random_book()
    print('Initialized')
    

initialize()

@app.get('/books', response_model=List[Book])
async def get_all_books() -> dict:
    return books

@app.get('/books/{book_id}')
async def get_book(book_id:int) -> dict:
    for book in books:
        if book['id'] == book_id:
            return book
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                        detail='Book not found')


@app.post('/books/generate')
async def generate_book():
    from .helpers import generate_random_book
    book = generate_random_book()
    return book

@app.post('/books', status_code=status.HTTP_201_CREATED)
async def create_book(book_data:Book) -> dict:
    new_book = book_data.model_dump()
    new_book['id'] = len(books) + 1
    books.append(new_book)
    return new_book