from fastapi import FastAPI
from backend.api import chat, summarize
from backend.api.upload import router as upload_router
from backend.api.search import router as search_router
from backend.api.paper import router as papers_router
from backend.api.analytics import router as analytics_router
from backend.api.comparison import router as comparison_router
from backend.api.research_gap import router as research_gap_router


app = FastAPI(
    title="ResearchMate AI",
    description=(
        "An Agentic AI platform for intelligent "
        "literature review and research assistance."
    ),
    version="0.2.0"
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