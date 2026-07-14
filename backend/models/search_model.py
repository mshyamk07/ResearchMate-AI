from pydantic import BaseModel


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5
    session_id: str | None = None