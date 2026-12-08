import re

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.database.chroma_service import ChromaService
from backend.services.embedding_service import EmbeddingService
from backend.services.llm_service import LLMService
from backend.services.retrieval_service import RetrievalService

router = APIRouter(prefix="/research-gap", tags=["Research Gap"])


class ResearchGapRequest(BaseModel):
    paper_ids: list[str] = Field(default_factory=list)
    query: str = "Identify research gaps and future directions"


class ResearchGapFinding(BaseModel):
    type: str
    title: str
    description: str
    evidence: str
    page: str
    confidence: float
    importance: str
    why_it_matters: str
    supporting_papers: list[str]
    citations: list[int]


@router.post("/")
async def research_gap_analysis(request: ResearchGapRequest):
    """
    Analyze multiple papers for explicit and inferred research gaps using evidence from retrieved excerpts.
    """
    if not request.paper_ids:
        return {
            "query": request.query,
            "paper_ids": [],
            "summary": "Provide at least one paper ID to analyze.",
            "explicit_gaps": [],
            "inferred_gaps": [],
            "recommendations": [],
            "sources": [],
            "citations": [],
        }

    embedding = EmbeddingService.create_embeddings([request.query])[0]
    sources = []
    context_parts = []

    for paper_id in request.paper_ids:
        paper = ChromaService.get_paper(paper_id)
        if not paper:
            continue

        results = ChromaService.search_within_paper(paper_id, embedding, top_k=5)
        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        formatted = RetrievalService.prepare_results(
            request.query,
            {"documents": [docs], "metadatas": [metas], "distances": [distances]},
            max_per_paper=2,
            max_context_chunks=4,
        )

        if formatted:
            context_parts.append(
                f"Paper: {paper.get('title', paper_id)}\n" + "\n\n".join(item.get("content", "") for item in formatted)
            )

            for item in formatted:
                source = {
                    "paper_id": paper_id,
                    "paper": item.get("paper", paper.get("title", paper_id)),
                    "author": item.get("author", paper.get("author", "Unknown")),
                    "page": RetrievalService.format_page_number(item.get("page_number")),
                    "excerpt": (item.get("content", "") or "")[:320].strip(),
                    "confidence": item.get("relevance_score", 0),
                }
                sources.append(source)

    if not context_parts:
        return {
            "query": request.query,
            "paper_ids": request.paper_ids,
            "summary": "No relevant excerpts were found for the selected papers.",
            "explicit_gaps": [],
            "inferred_gaps": [],
            "recommendations": [],
            "sources": [],
            "citations": [],
        }

    deduped_sources = []
    seen_sources = set()
    for source in sources:
        key = (source.get("paper"), source.get("page"), source.get("excerpt"))
        if key in seen_sources:
            continue
        seen_sources.add(key)
        deduped_sources.append(source)

    citations = []
    for index, source in enumerate(deduped_sources, start=1):
        citations.append({
            "id": index,
            "paper": source.get("paper"),
            "author": source.get("author"),
            "page": source.get("page"),
            "excerpt": source.get("excerpt"),
        })

    answer = LLMService.generate_answer(
        f"Analyze the research gaps for these papers: {request.query}",
        "\n\n---\n\n".join(context_parts),
        sources=deduped_sources,
    )

    explicit_gaps = []
    inferred_gaps = []
    recommendations = []

    for source in deduped_sources:
        excerpt = (source.get("excerpt") or "").lower()
        is_explicit = any(term in excerpt for term in ["limitations", "future work", "limitations of", "remains unclear", "not yet", "need to", "further study", "future research"])
        is_inferred = any(term in excerpt for term in ["small", "limited", "sample", "dataset", "generalizability", "baseline", "comparison"])

        if is_explicit:
            explicit_gaps.append({
                "type": "explicit",
                "title": "Author-stated limitation or future direction",
                "description": source.get("excerpt", "")[:260],
                "evidence": source.get("excerpt", ""),
                "page": source.get("page", "Page Unknown"),
                "confidence": round(min(0.99, max(0.45, (source.get("confidence", 0) / 100) + 0.25)), 2),
                "importance": "High" if "future work" in excerpt or "future research" in excerpt else "Medium",
                "why_it_matters": "This points to a concrete need for follow-up work that the current study does not resolve.",
                "supporting_papers": [source.get("paper", "Unknown")],
                "citations": [len(explicit_gaps) + 1],
            })

        if is_inferred:
            inferred_gaps.append({
                "type": "inferred",
                "title": "Evidence-based gap in scope or validation",
                "description": source.get("excerpt", "")[:260],
                "evidence": source.get("excerpt", ""),
                "page": source.get("page", "Page Unknown"),
                "confidence": round(min(0.99, max(0.4, (source.get("confidence", 0) / 100) + 0.2)), 2),
                "importance": "Medium",
                "why_it_matters": "This suggests that broader validation or stronger comparisons may be necessary before the claims can be generalized.",
                "supporting_papers": [source.get("paper", "Unknown")],
                "citations": [len(inferred_gaps) + 1],
            })

    if not explicit_gaps and not inferred_gaps:
        explicit_gaps = [{
            "type": "explicit",
            "title": "No direct gap language was found",
            "description": "The retrieved excerpts did not contain clear author-stated limitations or explicit future directions.",
            "evidence": "", 
            "page": "Page Unknown",
            "confidence": 0.35,
            "importance": "Low",
            "why_it_matters": "Further evidence is needed before a substantive gap can be asserted.",
            "supporting_papers": [],
            "citations": [],
        }]

    recommendations = []
    for gap in explicit_gaps[:2] + inferred_gaps[:2]:
        recommendations.append({
            "title": f"Targeted follow-up for {gap['title']}",
            "description": f"Investigate the issue described in {gap['title']} with stronger evidence and clearer validation.",
            "page": gap.get("page", "Page Unknown"),
            "confidence": gap.get("confidence", 0.5),
            "importance": gap.get("importance", "Medium"),
            "why_it_matters": gap.get("why_it_matters", ""),
            "supporting_papers": gap.get("supporting_papers", []),
            "citations": gap.get("citations", []),
        })

    return {
        "query": request.query,
        "paper_ids": request.paper_ids,
        "summary": answer,
        "explicit_gaps": explicit_gaps[:3],
        "inferred_gaps": inferred_gaps[:3],
        "recommendations": recommendations[:3],
        "sources": deduped_sources[:5],
        "citations": citations,
    }
