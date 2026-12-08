import re


class RetrievalService:

    @staticmethod
    def normalize_text(text):
        if not text:
            return ""
        return re.sub(r"\s+", " ", str(text)).strip().lower()

    @staticmethod
    def classify_question(question):
        q = RetrievalService.normalize_text(question)

        if any(term in q for term in ["what is", "what are", "define", "definition", "meaning of"]):
            return "definition"

        if any(term in q for term in ["compare", "comparison", "difference between", "versus", "vs", "contrast"]):
            return "comparison"

        if any(term in q for term in ["advantage", "advantages", "pros", "cons", "benefit", "limitations"]):
            return "pros_cons"

        if any(term in q for term in ["future work", "future research", "research directions", "next steps"]):
            return "future_work"

        if any(term in q for term in ["method", "methodology", "approach", "technique", "procedure"]):
            return "methodology"

        return "general"

    @staticmethod
    def detect_section(content):
        text = RetrievalService.normalize_text(content)

        if "abstract" in text:
            return "abstract"

        elif "introduction" in text:
            return "introduction"

        elif any(k in text for k in [
            "methodology",
            "methods",
            "materials and methods",
            "experimental setup",
            "experiment"
        ]):
            return "methodology"

        elif any(k in text for k in [
            "results",
            "evaluation",
            "performance"
        ]):
            return "results"

        elif any(k in text for k in [
            "discussion",
            "analysis"
        ]):
            return "discussion"

        elif any(k in text for k in [
            "conclusion",
            "future work",
            "future research"
        ]):
            return "conclusion"

        return "other"

    @staticmethod
    def detect_filters(question):
        q = RetrievalService.normalize_text(question)
        filters = {}

        author_match = re.search(r"\bby\s+([a-z0-9 .,'-]+)", q)
        if author_match:
            filters["author"] = author_match.group(1).strip()

        doi_match = re.search(r"\bdoi\s*[:=]?\s*([0-9.\-/a-z]+)", q)
        if doi_match:
            filters["doi"] = doi_match.group(1).strip()
        else:
            doi_match = re.search(r"\b10\.\d{4,9}/[-._;()/:a-z0-9]+", q)
            if doi_match:
                filters["doi"] = doi_match.group(0).strip()

        if "publisher" in q or "ieee" in q:
            filters["publisher"] = "ieee"

        year_match = re.search(r"\bafter\s+(\d{4})\b", q)
        if year_match:
            filters["year_min"] = int(year_match.group(1))

        date_match = re.search(r"\blast\s+(\d+)\s+years\b", q)
        if date_match:
            filters["year_min"] = int(date_match.group(1))

        return filters

    @staticmethod
    def score_candidate(question, content, metadata, similarity):
        score = float(similarity)
        question_type = RetrievalService.classify_question(question)
        content_text = RetrievalService.normalize_text(content)

        if question_type == "definition":
            if any(term in content_text for term in ["defined as", "refers to", "means", "definition", "concept", "is a", "is an"]):
                score += 12
            if any(term in content_text for term in ["definition", "concept", "framework"]):
                score += 4
            if any(term in content_text for term in ["cognitive load", "load theory", "model"]):
                score += 2

        elif question_type == "comparison":
            if any(term in content_text for term in ["compared", "difference", "versus", "whereas", "contrast"]):
                score += 10
            if any(term in content_text for term in ["vs", "compared to"]):
                score += 3

        elif question_type == "pros_cons":
            if any(term in content_text for term in ["advantage", "benefit", "limitation", "drawback", "challenge"]):
                score += 10

        elif question_type == "future_work":
            if any(term in content_text for term in ["future work", "future research", "future directions", "recommendations", "next steps", "further study", "further research"]):
                score += 12
            if any(term in content_text for term in ["conclusion", "discussion", "recommendation"]):
                score += 4

        elif question_type == "methodology":
            if any(term in content_text for term in ["method", "methodology", "approach", "procedure", "technique", "experimental", "framework", "pipeline", "architecture", "dataset", "implementation"]):
                score += 12
            if any(term in content_text for term in ["participants", "experiment", "dataset", "implementation"]):
                score += 3

        if metadata.get("page_number") is not None and int(metadata.get("page_number", 1)) <= 3:
            score += 2

        if any(term in content_text for term in ["introduction", "background", "overview", "objective"]):
            score += 2

        if any(term in content_text for term in ["conclusion", "future work", "recommendation", "discussion"]):
            score += 2

        return round(score, 2)

    @staticmethod
    def format_page_number(page_number):
        if page_number in (None, "", "None"):
            return "Page Unknown"
        return f"Page {page_number}"

    @staticmethod
    def format_reference(metadata):
        title = (metadata.get("title") or "Unknown").strip() or "Unknown"
        author = (metadata.get("author") or "Unknown").strip() or "Unknown"
        year = (metadata.get("year") or metadata.get("publication_date") or "").strip() or "n.d."
        page = metadata.get("page_number")
        page_text = f", p. {page}" if page not in (None, "", "None") else ""
        return f"{author} ({year}). {title}{page_text}"

    @staticmethod
    def _deduplicate_results(results):
        seen = {}
        unique = []

        for result in results:
            content = (result.get("content") or "").strip()
            if not content:
                continue

            key = (
                result.get("paper") or result.get("paper_id") or "unknown",
                result.get("page_number"),
                result.get("chunk_number"),
                RetrievalService.normalize_text(content)[:240],
            )

            if key in seen:
                current = seen[key]
                if result.get("relevance_score", 0) > current.get("relevance_score", 0):
                    current.update(result)
                    seen[key] = current
                continue

            seen[key] = result
            unique.append(result)

        return unique

    @staticmethod
    def merge_adjacent_chunks(results):
        if not results:
            return []

        merged = []

        for result in results:
            if not merged:
                merged.append(dict(result))
                continue

            previous = merged[-1]
            same_paper = (previous.get("paper") or "") == (result.get("paper") or "")
            # Consider adjacent chunk numbers within the same paper as mergeable.
            # We allow merging across page boundaries because chunking may split
            # logical paragraphs across pages. Keep a relaxed adjacency rule.
            adjacent_chunk = abs(previous["chunk_number"] - result["chunk_number"]) <= 1

            if same_paper and adjacent_chunk:
                previous["content"] = (
                    f"{previous.get('content', '').strip()}\n\n{result.get('content', '').strip()}"
                ).strip()
                previous["relevance_score"] = round(
                    max(previous.get("relevance_score", 0), result.get("relevance_score", 0)),
                    2,
                )
                previous["merged"] = True
                previous.setdefault(
    "chunk_numbers",
    [previous["chunk_number"]]
)

                previous["chunk_numbers"].append(
                    result["chunk_number"]
                )
            else:
                merged.append(dict(result))

        return merged


    @staticmethod
    def prepare_results(query, results, max_per_paper=3, max_context_chunks=12):
        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        formatted = []
        for document, metadata, distance in zip(documents, metadatas, distances):
            similarity = round((1/(1+float(distance)))*100,2)
            if similarity < 20:
                continue
            score = RetrievalService.score_candidate(query, document, metadata, similarity)
            formatted.append({
                "paper_id": metadata.get("paper_id",""),
                "paper": metadata.get("title","Unknown"),
                "author": metadata.get("author","Unknown"),
                "page_number": metadata.get("page_number"),
                "chunk_number": metadata.get("chunk_number",0),
                "relevance_score": score,
                "relevance": f"{score}%",
                "confidence":"High" if similarity>=75 else "Medium" if similarity>=50 else "Low",
                "content": (document or "").strip(),
                "citation": f"{metadata.get('author','Unknown')} (p. {metadata.get('page_number','n/a')})",
                "section": RetrievalService.detect_section(document)
            })
        if not formatted:
            return []
        deduped=RetrievalService._deduplicate_results(formatted)
        paper_groups={}
        for item in sorted(deduped,key=lambda x:x["relevance_score"],reverse=True):
            paper_groups.setdefault(item["paper"],[]).append(item)
        section_order=["abstract","introduction","methodology","results","discussion","conclusion","other"]
        selected=[]
        for chunks in paper_groups.values():
            section_groups={}
            for c in chunks:
                section_groups.setdefault(c["section"],[]).append(c)
            for sec in section_order:
                if sec in section_groups:
                    section_groups[sec].sort(key=lambda x:x["relevance_score"],reverse=True)
                    # Select up to 3 top chunks per section for broader coverage.
                    selected.extend(section_groups[sec][:3])
        selected.sort(key=lambda x:(x["paper"],x.get("page_number") or 0,x["chunk_number"]))
        merged=RetrievalService.merge_adjacent_chunks(selected)
        merged.sort(key=lambda x:x["relevance_score"],reverse=True)
        return merged[:max_context_chunks]
