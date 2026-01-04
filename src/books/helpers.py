
import random
from .schemas import Book, books
from datetime import date, datetime
import uuid

def generate_random_book() -> Book:
    titles = [
        "The Silent River",
        "Beyond the Horizon",
        "Echoes of Tomorrow",
        "The Last Algorithm",
        "Shadows and Light",
    ]
    authors = [
        "Jane Doe",
        "John Smith",
        "Ada Lovelace",
        "Alan Turing",
        "Grace Hopper",
    ]
    publishers = ["Penguin", "HarperCollins", "O'Reilly", "Packt", "No Starch Press"]
    languages = ["en", "fr", "es", "de"]

    #next_id = len(books) + 1

    book = Book(
        #id=next_id,
        uid=uuid.uuid4(),
        title=random.choice(titles),
        author=random.choice(authors),
        publisher=random.choice(publishers),
        published_date=str(
            date(
                random.randint(1990, 2024),
                random.randint(1, 12),
                random.randint(1, 28),
            )
        ),
        page_count=random.randint(100, 900),
        language=random.choice(languages),
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    book_data = book.dict()
    books.append(book_data)
    return book_data