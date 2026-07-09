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