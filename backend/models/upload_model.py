from typing import Optional

from pydantic import BaseModel


class UploadResponse(BaseModel):
    message: str

    original_filename: str
    stored_filename: str
    saved_to: str

    title: str
    author: str

    doi: Optional[str] = None
    publication_date: Optional[str] = None
    abstract: Optional[str] = None

    pages: int
    characters: int
    preview: str