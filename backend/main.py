from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from backend.api import chat, summarize
from backend.api.upload import router as upload_router
from backend.api.search import router as search_router
from backend.api.paper import router as papers_router
from backend.api.analytics import router as analytics_router
from backend.api.comparison import router as comparison_router
from backend.api.research_gap import router as research_gap_router
from backend.api.nlp import router as nlp_router

app = FastAPI(
    title="ResearchMate AI",
    description=(
        "An Agentic AI platform for intelligent "
        "literature review and research assistance."
    ),
    version="0.2.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4173",
        "http://127.0.0.1:4173",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# Root Endpoint
# ==========================================

@app.get("/")
async def root():
    return {
        "message": "Welcome to ResearchMate AI",
        "status": "Running"
    }


# ==========================================
# Register API Routers
# ==========================================

app.include_router(upload_router)
app.include_router(search_router)
app.include_router(papers_router)
app.include_router(chat.router)
app.include_router(summarize.router)
app.include_router(analytics_router)
app.include_router(comparison_router)
app.include_router(research_gap_router)
app.include_router(nlp_router)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Return a friendly 422 response with an example payload and hints.

    This helps clients fix common JSON/body formatting errors (missing commas,
    stray quotes, or incorrect field names). We provide endpoint-specific
    example payloads when possible.
    """
    path = str(request.url.path or "")

    if path.startswith("/compare"):
        example = {
            "paper_id_1": "3a56a676-ed3c-40fb-bd41-decf336253e2",
            "paper_id_2": "f9fedf1d-5e84-4d95-8554-063661650ba9",
            "query": "Compare the papers"
        }
    elif path.startswith("/summarize"):
        example = {
            "max_characters": 30000,
            "iterative": True
        }
    elif path.startswith("/chat"):
        example = {
            "message": "What is the main contribution of paper X?",
            "paper_id": None,
            "top_k": 5
        }
    else:
        example = {"example_key": "example_value"}

    return JSONResponse(
        status_code=422,
        content={
            "error": "Request validation failed",
            "detail": exc.errors() if hasattr(exc, "errors") else str(exc),
            "hint": "Common causes: malformed JSON (missing commas or quotes), wrong field names, or wrong value types. Try the example payload.",
            "example_payload": example,
        },
    )