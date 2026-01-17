from fastapi import APIRouter, status, Depends

from fastapi import FastAPI, Header, status
from fastapi.exceptions import HTTPException
from typing import Optional, List
from ..db.main import get_session
from .service import BookService
from sqlmodel.ext.asyncio.session import AsyncSession
from pydantic import BaseModel


from .helpers import books, generate_random_book # books was just an in memory list
from src.db.models import Book
from .schemas import BookUpdateModel, BookCreateModel, BookDetailModel
import uuid

from src.auth.dependencies import AccessTokenBearer, RoleChecker
from src.auth.enums import Role
book_router = APIRouter()
book_service = BookService()

access_token_bearer = AccessTokenBearer()
role_checker = Depends(RoleChecker(allowed_roles=[Role.ADMIN.value, Role.USER.value]))


def initialize():
    # from .helpers import generate_random_book
    for i in range(3):
        generate_random_book()
    print('Initialized')
    

# initialize()

@book_router.get('/', response_model=List[Book], dependencies=[role_checker])
async def get_all_books(session:AsyncSession = Depends(get_session), 
            token_details:dict = Depends(access_token_bearer)) -> dict:
    books = await book_service.get_all_books(session)
    return books

@book_router.get('/user/{user_uid}', response_model=List[Book], dependencies=[role_checker])
async def get_user_books(user_uid:str, session:AsyncSession = Depends(get_session), 
            token_details:dict = Depends(access_token_bearer)) -> dict:
    books = await book_service.get_user_books(session, user_uid)
    return books
    
@book_router.get('/{book_uid}', response_model=BookDetailModel, dependencies=[role_checker])
async def get_book(book_uid:uuid.UUID, session:AsyncSession = Depends(get_session), 
token_details:dict = Depends(access_token_bearer)) -> dict:
    book = await book_service.get_book(book_uid, session)

    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='Book not found')
    return book
    # for book in books:
    #     if book['uid'] == book_id:
    #         return book
    


@book_router.post('/', status_code=status.HTTP_201_CREATED, response_model=Book, dependencies=[role_checker])
async def create_book(book_data:BookCreateModel, session:AsyncSession = Depends(get_session),
token_details:dict = Depends(access_token_bearer)) -> dict:
    print(token_details)
    user_uid = token_details.get('user', {}).get('user_uid')
    new_book = await book_service.create_book(book_data, user_uid, session)

    # new_book = book_data.model_dump()
    # new_book['id'] = len(books) + 1
    # books.append(new_book)
    return new_book

@book_router.patch("/{book_uid}", response_model=Book, dependencies=[role_checker])
async def update_book(book_uid: uuid.UUID, book_update_data: BookUpdateModel, session:AsyncSession = Depends(get_session),
token_details:dict = Depends(access_token_bearer)) -> dict:
    updated_book = await book_service.update_book(book_uid, book_update_data, session)
    if not updated_book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return updated_book

@book_router.delete("/{book_uid}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[role_checker])
async def delete_book(book_uid: uuid.UUID, session:AsyncSession = Depends(get_session), 
token_details:dict = Depends(access_token_bearer)) -> None:
    book_to_delete = await book_service.delete_book(book_uid, session)
    if book_to_delete is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return book_to_delete

@book_router.post('/generate')
async def generate_book():
    book = generate_random_book()
    return book
