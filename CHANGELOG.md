# Changelog

All notable changes to this project will be documented in this file.

The format is based on **Keep a Changelog**, and this project follows Semantic Versioning principles where applicable.

---

## [0.1.0] - Day 2 - Milestone 1

### Added

* Initial GitHub repository setup.
* Python virtual environment (`.venv`).
* FastAPI backend.
* Uvicorn development server.
* Root API endpoint (`/`).
* Automatic Swagger/OpenAPI documentation (`/docs`).
* Project documentation (`README.md`, `PROJECT_JOURNAL.md`).
* Dependency management using `requirements.txt`.
* Git ignore rules for Python cache and virtual environment.

### Changed

* Converted the root API endpoint from synchronous (`def`) to asynchronous (`async def`) for improved scalability.

### Fixed

* Corrected GitHub repository naming.
* Resolved Git authentication conflict caused by cached credentials from another GitHub account.
* Excluded `__pycache__` from version control using `.gitignore`.

---

## Upcoming

### Milestone 2

* PDF upload endpoint
* File validation
* PDF storage
* Initial document processing pipeline

## Version 0.3.0

### Added
- PDF upload endpoint
- PDF validation
- UUID-based file storage
- PyMuPDF integration
- Metadata extraction service
- Pydantic response model

### Improved
- Refactored upload logic into PDFService
- Cleaner project architecture
- Better Swagger documentation

### Fixed
- Circular import issue
- Duplicate filename overwrite issue

# Changelog

---

## v0.4.0 — AI Foundation

### Added

- Text Chunking Service
- Sentence Embedding Service
- UUID-based storage improvements
- AI processing pipeline
- SentenceTransformer (all-MiniLM-L6-v2)

### Improved

- Cleaner upload workflow
- Better project architecture
- Updated requirements.txt

### Fixed

- FastAPI response validation errors
- Optional metadata support
- Upload response model improvements

### Documentation

- Updated README
- Updated Project Journal
- Added AI pipeline documentation

# Changelog

## Version 0.5.0

### Added

- Gemini AI integration
- Retrieval-Augmented Generation
- Semantic AI answers
- Search context builder
- LLM service
- Prompt engineering
- ChromaDB retrieval improvements

### Improved

- Search API
- Search response formatting
- Similarity scoring
- Backend architecture

### Fixed

- ChromaDB recreation
- Embedding generation
- Context formatting
- Search response structure

---

## Current Features

- PDF Upload
- Metadata Extraction
- Chunking
- Embeddings
- ChromaDB
- Semantic Search
- Gemini AI
- RAG Pipeline

---

## Next Version (0.6)

- Multi-paper reasoning
- Better metadata extraction
- Smarter chunk selection
- Reference filtering
- Citation support

# Development Journal

## Day 6

Date:
(Enter today's date)

### Goals

- Complete AI Search
- Build RAG Pipeline
- Support Multiple PDFs

### Completed

✔ PDF Upload

✔ Metadata Extraction

✔ Chunk Generation

✔ Embedding Generation

✔ ChromaDB Storage

✔ Semantic Search

✔ Gemini Integration

✔ RAG Answer Generation

✔ Multiple PDF Support

### Challenges

- Metadata extraction from IEEE papers
- Author extraction inconsistencies
- Duplicate vectors
- ChromaDB persistence

### Solutions

- Improved regex extraction
- Better metadata parser
- Persistent ChromaDB
- Removed database reset

### Current Status

ResearchMate AI now supports uploading multiple research papers and answering questions using Retrieval-Augmented Generation.

Next milestone is Paper Management and Frontend.

# Changelog

## [Day 7] - 2026-07-12

### Added

* Integrated local GROBID service for scholarly metadata extraction.
* Added TEI XML parsing for research paper metadata.
* Added structured extraction of title, authors, DOI, publication date, and abstract.
* Added exact publication-date extraction from raw PDF text.
* Added support for IEEE and MDPI publication-date formats.
* Added DOI normalization.
* Added duplicate detection using SHA-256 file hashes.
* Added duplicate detection using DOI.
* Added duplicate detection using normalized paper titles.
* Added persistent ChromaDB research-paper storage.
* Added paper metadata to stored vector chunks.
* Added primary-chunk metadata handling to avoid unnecessary abstract duplication.
* Added semantic search across all uploaded papers.
* Added semantic search restricted to a selected paper.
* Added RAG-based research question answering.
* Added research chat functionality.
* Added source chunk reporting for generated answers.
* Added paper summarization functionality.
* Added paper chunk retrieval.
* Added paper title search.
* Added paper filtering by title and author.
* Added research database statistics.
* Added paper deletion from ChromaDB.
* Added uploaded PDF file deletion.

### Improved

* Improved scholarly metadata accuracy using GROBID.
* Improved publication-date extraction with raw-text fallback logic.
* Improved DOI normalization for reliable duplicate detection.
* Improved ChromaDB metadata organization.
* Improved retrieval responses with paper and author attribution.
* Improved RAG grounding using retrieved research-paper chunks.
* Improved handling of questions unsupported by uploaded papers.
* Improved paper summarization with ordered chunk reconstruction and context-size limits.

### Tested

* Tested fresh ChromaDB initialization.
* Tested multiple research paper uploads.
* Tested exact duplicate PDF rejection.
* Tested metadata extraction on IEEE papers.
* Tested metadata extraction on MDPI papers.
* Tested semantic research queries.
* Tested unrelated-question handling.
* Tested structured research paper summarization.

### Removed

* Removed unused empty `vector_service.py` because vector generation and vector database operations are already handled by `EmbeddingService` and `ChromaService`.

### Milestone

Completed the first functional end-to-end ResearchMate AI research intelligence pipeline:

`Upload → Extract → Chunk → Embed → Store → Retrieve → Answer → Summarize`

## [Day 8] - 2026-07-13

### Added

- SHA-256 duplicate detection.
- Page-aware chunk metadata.
- Chunk number metadata.
- Chunk length metadata.
- Support for page-aware chunks in ChromaDB.

### Improved

- Upload pipeline reliability.
- Metadata validation.
- ChromaDB document storage.
- Duplicate detection workflow.

### Fixed

- Upload failures with page-aware chunks.
- Metadata compatibility issues.
- ChromaDB storage bugs.

# Changelog

## Day 9

### Added

- Conversation Memory
- Research Gap endpoint
- Analytics endpoint
- Paper Comparison endpoint
- Citation-aware prompting
- BibTeX export

---

### Improved

- Retrieval ranking
- Swagger request models
- API documentation
- Citation formatting

---

### Fixed

- Generic Swagger schemas
- Chunk variable shadowing
- Retrieval quality

---

### Performance

- Cleaner prompts
- Better evidence retrieval
- Improved backend stability
---

## [Unreleased] - 2026-12-08

### Added
- TF-IDF-based research paper keyword extraction.
- Dedicated NLP service and API endpoint.
- NLP router registration in the FastAPI application.

### Improved
- Paper comparison response handling.
- Parsing of structured JSON responses wrapped in Markdown code fences.
- Paper identifier handling in comparison workflows.
- Backend retrieval, chat, summarization, and research-gap workflows.

### Fixed
- Comparison responses that could fail JSON parsing because of Markdown code fences.

### Repository
- Updated ignore rules to exclude the local ChromaDB database from version control.

### In Progress
- React frontend redesign.
- Frontend and backend integration testing.
- Further retrieval and answer-quality improvements.
