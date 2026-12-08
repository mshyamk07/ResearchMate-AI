import os
from dotenv import load_dotenv
import google.generativeai as genai

from backend.services.retrieval_service import RetrievalService
from backend.services.conversation_memory import ConversationMemoryService

# Load .env variables
load_dotenv()

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))


class LLMService:

    # Load Gemini once when available
    model = None

    @classmethod
    def _get_model(cls):
        if cls.model is not None:
            return cls.model

        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return None

        try:
            genai.configure(api_key=api_key)
            cls.model = genai.GenerativeModel("gemini-2.5-flash")
            return cls.model
        except Exception:
            return None

    @classmethod
    def _fallback_answer(cls, question, context, sources=None):
        question_type = RetrievalService.classify_question(question)
        evidence_items = []

        if sources:
            for index, source in enumerate(sources, start=1):
                excerpt = (source.get("content") or source.get("excerpt") or "").strip()
                if excerpt:
                    page_text = source.get("page") or RetrievalService.format_page_number(source.get("page_number"))
                    evidence_items.append(f"[{index}] {excerpt[:280]} ({page_text})")
        elif context:
            evidence_items.append(context[:800].strip())

        if not evidence_items:
            return (
                "The supplied excerpts were insufficient to answer the question reliably. "
                "No evidence-based answer can be generated from the available context."
            )

        summary = f"Based on the provided excerpts, the answer is grounded in {len(evidence_items)} evidence item(s)."
        key_findings = []
        for item in evidence_items[:3]:
            key_findings.append(f"- {item}")

        references = []
        if sources:
            for index, source in enumerate(sources, start=1):
                paper = source.get("paper") or source.get("title") or "Unknown"
                author = source.get("author") or "Unknown"
                page_text = source.get("page") or RetrievalService.format_page_number(source.get("page_number"))
                references.append(f"[{index}] {paper} ({author}, {page_text})")

        return f"""Summary
- {summary}

Key Findings
{chr(10).join(key_findings)}

Evidence
- The response below is derived only from the supplied excerpts and does not rely on outside knowledge.
- {evidence_items[0]}

Limitations
- The available excerpts may be incomplete, so the conclusion is limited to what is explicitly supported.

Future Work
- Follow-up work should target the specific evidence gaps described in the retrieved passages.

References
- {chr(10).join(references) if references else 'No references were supplied.'}
""".strip()

    @classmethod
    def generate_answer(cls, question, context, sources=None, force_json: bool = False, json_schema: str | None = None):
        """
        Generate an AI answer from retrieved research paper context.
        """

        question_type = RetrievalService.classify_question(question)

        conversation_context = ConversationMemoryService.get_context(getattr(cls, "_current_session_id", "")) if hasattr(cls, "_current_session_id") else ""

        source_index = ""
        if sources:
            source_index = "\n=========================\nSOURCE INDEX\n=========================\n"
            for index, source in enumerate(sources, start=1):
                paper = source.get("paper") or source.get("title") or "Unknown"
                author = source.get("author") or "Unknown"
                page_number = source.get("page_number")
                excerpt = (source.get("content") or source.get("excerpt") or "")[:450].strip()
                page_text = RetrievalService.format_page_number(page_number)
                source_index += f"[{index}] {paper} | {author} | {page_text}\nExcerpt: {excerpt}\n\n"

        prompt = f"""
You are ResearchMate AI, an expert research assistant.

Use ONLY the supplied research paper excerpts.

Rules:
1. Never invent facts.
2. Never use outside knowledge.
7. If the question asks for structured JSON, return only valid JSON and nothing else.
3. If multiple papers agree, say they agree.
4. If papers disagree, mention the differences.
5. Always cite evidence from the supplied excerpts.
6. If the excerpts are insufficient, explicitly say so.

Write in an academic and professional style.

Question type detected: {question_type}
If the answer uses evidence from the supplied excerpts, add inline citation numbers like [1], [2], [3].
These numbers refer to the numbered source index above.
Use the same citation numbers in the References section as well.
If the question type is definition, focus on precise definitions and conceptual framing.
If the question type is comparison, compare the papers and highlight differences.
If the question type is pros_cons, outline advantages and limitations.
If the question type is future_work, emphasize recommendations and directions for future research.
If the question type is methodology, focus on methods, tools, techniques, and study design.

{""" if not force_json else """}

{""" if not force_json else """}

=========================
RESEARCH PAPER EXCERPTS
=========================

{context}

=========================
QUESTION
=========================

{question}

{source_index}

=========================
CONVERSATION CONTEXT
=========================

{conversation_context}

=========================
RESPONSE FORMAT
=========================

Summary
- Provide a concise synthesis of the answer.

Key Findings
- Bullet 1
- Bullet 2
- Bullet 3

Evidence
- Quote only the most relevant 1-3 sentence evidence from the excerpts.

Limitations
- Mention limits or uncertainty if present.

Future Work
- Suggest likely next steps or research directions from the excerpts.

References
- List the cited papers briefly using author, title, year, and page where available.
"""

        # If the caller requests strict JSON, append an explicit JSON-only
        # instruction and include the expected schema when provided.
        if force_json:
            json_instr = "\n\nIMPORTANT: Return only a single valid JSON object as the entire response. Do not include any explanatory text."
            if json_schema:
                json_instr += f" The expected JSON schema or fields are: {json_schema}"

            prompt = prompt + json_instr

        model = cls._get_model()
        if model is None:
            return cls._fallback_answer(question, context, sources=sources)

        try:
            response = model.generate_content(prompt)
            if getattr(response, "text", None):
                text = response.text.strip()
                return text
        except Exception:
            pass

        return cls._fallback_answer(question, context, sources=sources)
