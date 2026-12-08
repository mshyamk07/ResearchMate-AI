from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from backend.database.chroma_service import ChromaService
from backend.services.embedding_service import EmbeddingService
from backend.services.llm_service import LLMService
from backend.services.retrieval_service import RetrievalService
import json
import re

router = APIRouter(prefix="/compare", tags=["Compare"])


class CompareRequest(BaseModel):
    paper_id_1: str = Field(..., min_length=1)
    paper_id_2: str = Field(..., min_length=1)
    query: str = Field(default="Compare the papers")


def _normalize_pid(pid: str) -> str:
    if pid is None:
        return ""

    v = str(pid).strip()

    if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
        v = v[1:-1].strip()

    return v


def _parse_compare_request_body(body_text: str) -> dict:
    body_text = body_text.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')
    body_text = re.sub(r'[“”‘’]', '"', body_text)
    body_text = body_text.strip()

    # Add quotes around unquoted keys, and missing commas between fields.
    body_text = re.sub(r'([\{\[,])\s*([A-Za-z0-9_-]+)\s*:', r'\1 "\2":', body_text)
    body_text = re.sub(r'"\s*(?="[A-Za-z0-9_-]+"\s*:\s*)', '", ', body_text)

    try:
        return json.loads(body_text)
    except json.JSONDecodeError:
        repaired = body_text.replace("'", '"')
        repaired = re.sub(r'([\{\[,])\s*([A-Za-z0-9_-]+)\s*:', r'\1 "\2":', repaired)
        repaired = re.sub(r'"\s*(?="[A-Za-z0-9_-]+"\s*:\s*)', '", ', repaired)
        try:
            return json.loads(repaired)
        except Exception:
            return None


async def _run_compare(parsed: CompareRequest):
    pid1 = _normalize_pid(parsed.paper_id_1)
    pid2 = _normalize_pid(parsed.paper_id_2)

    paper_one = ChromaService.get_paper(pid1)
    paper_two = ChromaService.get_paper(pid2)

    if not paper_one or not paper_two:
        raise HTTPException(status_code=404, detail="One or both papers were not found.")

    embedding = EmbeddingService.create_embeddings([parsed.query])[0]

    results_a = ChromaService.search_within_paper(pid1, embedding, top_k=20)
    results_b = ChromaService.search_within_paper(pid2, embedding, top_k=20)
    print("\n========== RAW PAPER ID CHECK ==========")

    print("Requested Paper 1 ID:", pid1)
    print("Returned Paper 1 IDs:",
        set(m.get("paper_id") for m in results_a["metadatas"][0]))
    print("Returned Paper 1 titles:",
        set(m.get("title") for m in results_a["metadatas"][0]))

    print("Requested Paper 2 ID:", pid2)
    print("Returned Paper 2 IDs:",
        set(m.get("paper_id") for m in results_b["metadatas"][0]))
    print("Returned Paper 2 titles:",
        set(m.get("title") for m in results_b["metadatas"][0]))

    print("========================================\n")

    if not results_a or not results_b:
        raise HTTPException(status_code=404, detail="No relevant content found for one or both papers.")

    formatted_a = RetrievalService.prepare_results(parsed.query, results_a, max_per_paper=3, max_context_chunks=8)
    formatted_b = RetrievalService.prepare_results(parsed.query, results_b, max_per_paper=3, max_context_chunks=8)
    print("\n========== COMPARE DEBUG ==========")

    print("Paper 1 raw result keys:", results_a.keys())
    print("Paper 1 raw documents:", len(results_a.get("documents", [[]])[0]))
    print("Paper 1 formatted chunks:", len(formatted_a))
    print("Paper 1 formatted sample:", formatted_a[0] if formatted_a else "EMPTY")

    print("Paper 2 raw result keys:", results_b.keys())
    print("Paper 2 raw documents:", len(results_b.get("documents", [[]])[0]))
    print("Paper 2 formatted chunks:", len(formatted_b))
    print("Paper 2 formatted sample:", formatted_b[0] if formatted_b else "EMPTY")
    print("Paper 1 first 5 distances:", results_a.get("distances", [[]])[0][:5])
    print("Paper 2 first 5 distances:", results_b.get("distances", [[]])[0][:5])
    print("===================================\n")
    context_a = "\n\n---\n\n".join(item.get("content", "") for item in formatted_a)
    context_b = "\n\n---\n\n".join(item.get("content", "") for item in formatted_b)

    compare_prompt = f"""
Using ONLY the supplied excerpts for each paper, extract for each paper the following fields: Objective, Dataset, Methodology, Models, Results, Limitations, Future_Work.

Return a JSON object with keys: "paper_1", "paper_2", and "comparison". Each "paper_n" value should be an object with the listed fields (use "Not specified in the provided excerpts." if missing). The "comparison" object should contain a concise section-wise comparison under the same field names, highlighting agreements and differences and citing evidence indices (e.g., [1], [2]) where appropriate.

Paper 1 Title: {paper_one.get('title')}
Paper 1 Excerpts:
{context_a}

Paper 2 Title: {paper_two.get('title')}
Paper 2 Excerpts:
{context_b}

Question: {parsed.query}
"""

    answer = LLMService.generate_answer(
        compare_prompt,
        "\n\n---\n\n".join([context_a, context_b]),
        sources=(formatted_a + formatted_b),
        force_json=True,
        json_schema='{"paper_1":{"Objective":"string","Dataset":"string","Methodology":"string","Models":"string","Results":"string","Limitations":"string","Future_Work":"string"},"paper_2":{"Objective":"string","Dataset":"string","Methodology":"string","Models":"string","Results":"string","Limitations":"string","Future_Work":"string"},"comparison":{"Objective":"string","Dataset":"string","Methodology":"string","Models":"string","Results":"string","Limitations":"string","Future_Work":"string"}}'
    )

    cleaned_answer = answer.strip()

# Remove Markdown JSON code fences if the LLM adds them
    cleaned_answer = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned_answer,
        flags=re.IGNORECASE
    )

    cleaned_answer = re.sub(
        r"\s*```$",
        "",
        cleaned_answer
    )

    structured = None

    try:
        structured = json.loads(cleaned_answer)
    except json.JSONDecodeError:
        structured = None

    response = {
        "query": parsed.query,
        "paper_id_1": pid1,
        "paper_id_2": pid2,
        "metadata": {
            "paper_1": paper_one,
            "paper_2": paper_two,
        },
    }

    if structured:
        response.update(structured)
    else:
        response["raw_comparison"] = answer

    return response


@router.post("/")
async def compare_papers(request: Request):
    """
    Compare two uploaded papers using the current retrieval pipeline.
    """
    raw_body = await request.body()
    body_text = raw_body.decode('utf-8', errors='ignore')

    request_data = _parse_compare_request_body(body_text)
    if not request_data:
        raise HTTPException(
            status_code=422,
            detail={
                "error": "Could not parse request payload.",
                "hint": "Use valid JSON with commas and quotes. Example payload is provided in /docs.",
            },
        )

    try:
        parsed = CompareRequest(**request_data)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    return await _run_compare(parsed)


@router.get("/")
async def compare_papers_get(paper_id_1: str, paper_id_2: str, query: str = "Compare the papers"):
    """Fallback GET endpoint so callers can pass IDs as query params (helps when JSON body is malformed).

    This normalizes simple mistakes like surrounding quotes or `.pdf` suffixes.
    """
    parsed = CompareRequest(paper_id_1=paper_id_1, paper_id_2=paper_id_2, query=query)
    return await _run_compare(parsed)
