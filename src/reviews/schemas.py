from pydantic import BaseModel
from src.db.models import Review
from datetime import datetime
import uuid
from typing import Optional
from pydantic import Field

class ReviewModel(BaseModel):
    uid: uuid.UUID
    book_uid: Optional[uuid.UUID]
    user_uid: Optional[uuid.UUID]
    review_text: str
    rating: int
    created_at: datetime
    updated_at: datetime

class ReviewCreateModel(BaseModel):
    review_text: str
    rating: int = Field(lt=5, gt=0)