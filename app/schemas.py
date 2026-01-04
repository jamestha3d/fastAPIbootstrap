from pydantic import BaseModel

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
    

class BookUpdateModel(BaseModel):
    title: str
    author: str
    publisher: str
    page_int: int
    language: str