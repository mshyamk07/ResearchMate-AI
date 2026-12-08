# ResearchMate AI

## Day 1

Project started.

Goal:
Build an Agentic AI platform that helps researchers analyze papers,
compare methodologies, generate literature reviews, and suggest
potential research opportunities.

Status:
- Project idea finalized
- Development environment prepared
- Git installed
- Python installed
- VS Code configured

Next:
Initialize Git repository and create project architecture.



## Day 2 – Milestone 1 Complete

Objective

Set up the complete development environment and build the first working backend for ResearchMate AI.

Tasks Completed
1. Git & GitHub Setup
Configured Git globally with username and email.
Initialized the local Git repository.
Connected the project to the GitHub remote repository.
Resolved repository naming issues.
Fixed Git authentication conflict caused by cached credentials from another GitHub account.
Successfully pushed the project to GitHub.
2. Project Structure

Created the initial project structure with:

backend/
README.md
LICENSE
PROJECT_JOURNAL.md
requirements.txt
.gitignore
3. Python Environment
Created a Python virtual environment (.venv).
Activated the virtual environment.
Verified isolated package installation.
4. Backend Setup

Installed:

FastAPI
Uvicorn

Generated requirements.txt using:

pip freeze > requirements.txt

5. First Backend Application

Created the first FastAPI application.

Implemented:

Application metadata
Root endpoint (/)
JSON response
Automatic Swagger documentation

Converted the API endpoint from synchronous to asynchronous:

async def root()

to follow modern FastAPI development practices.

6. API Testing

Successfully started the backend server using:

uvicorn backend.main --reload

Verified:

http://127.0.0.1:8000
http://127.0.0.1:8000/docs

Both endpoints worked successfully.

7. Git Workflow

Performed the second project commit.

Commit message:

Setup FastAPI backend

Successfully pushed the commit to GitHub.

Challenges Faced
Repository Name Typo

Initially created the repository with an incorrect name.

Solution:
Renamed the repository on GitHub and updated the remote URL.

Authentication Error (403)

Git attempted to authenticate using cached credentials from another GitHub account.

Solution:
Removed the old GitHub credentials from Windows Credential Manager and authenticated using the correct account.

Python Cache

Observed the automatically generated pycache folder.

Solution:
Updated .gitignore to exclude Python cache files from version control.

Knowledge Gained

During this milestone I learned:

Git basics
GitHub repository management
Remote repositories
Virtual environments
Python package management
FastAPI fundamentals
Uvicorn server
REST API basics
Swagger/OpenAPI documentation
Async API endpoints
Professional Git commit workflow
Current Project Status

Milestone 1 completed successfully.

Working Features:

GitHub repository
FastAPI backend
REST API
Swagger documentation
Virtual environment
Dependency management
Next Milestone

Milestone 2: Document Processing Engine

Objectives:

Build PDF Upload API
Validate uploaded files
Store research papers
Prepare the backend for PDF text extraction
Personal Reflection

Today marked the transition from project planning to actual software development. The backend is operational, version control is fully configured, and the development workflow is established. Resolving Git authentication and repository issues provided practical experience with real-world development challenges. This milestone creates a strong foundation for implementing AI-powered document processing in the upcoming phases.

# Day 3 - Document Ingestion Pipeline

## Goals
- Build a PDF upload endpoint
- Save uploaded PDFs
- Extract text using PyMuPDF
- Extract metadata
- Improve backend architecture

## Completed
- Created Upload API
- Added PDF validation
- Saved uploaded PDFs to backend/uploads
- Generated UUID-based filenames
- Extracted full PDF text
- Extracted metadata (title, DOI, publication date, abstract)
- Added Pydantic response model
- Refactored business logic into PDFService
- Implemented MetadataService

## Challenges
- Fixed circular import issue
- Corrected project folder structure
- Learned FastAPI response models
- Refactored code for better maintainability

## Status
Document ingestion pipeline is complete and tested.
Ready to start AI pipeline.

# Day 4 — AI Foundation (Embeddings)

## Date
16 June 2026

---

## Goals

Today's objective was to move beyond basic PDF processing and begin building the AI foundation of ResearchMate AI.

---

## Completed

### AI Dependencies

Installed:

- sentence-transformers
- chromadb
- transformers
- torch

Updated requirements.txt.

---

### Chunking Service

Created:

backend/services/chunk_service.py

Implemented overlapping chunking for research papers.

Default Configuration

- Chunk Size: 1000 characters
- Overlap: 200 characters

This allows large papers to be processed efficiently while preserving context between chunks.

---

### Embedding Service

Created:

backend/services/embedding_service.py

Implemented embedding generation using:

all-MiniLM-L6-v2

Every chunk is converted into a 384-dimensional semantic vector.

---

### Upload Pipeline

Current upload flow:

Upload PDF

↓

Validate

↓

Store with UUID

↓

Extract Text

↓

Extract Metadata

↓

Chunk Text

↓

Generate Embeddings

↓

Return API Response

---

### Bug Fixes

Fixed FastAPI response validation issue by making metadata fields optional.

Affected fields:

- DOI
- Publication Date
- Abstract

This allows PDFs without embedded metadata to be processed successfully.

---

## Observations

Many IEEE papers do not contain complete embedded metadata.

Future versions should include intelligent metadata extraction directly from the first page instead of relying solely on PDF metadata.

---

## Current Status

Completed

- PDF Upload
- UUID Storage
- Text Extraction
- Metadata Extraction
- Chunking
- Embedding Generation

Pending

- ChromaDB
- Semantic Search
- AI Chat
- Multi-paper Search

---

## Lessons Learned

Today introduced the concept of semantic embeddings.

Instead of searching for exact words, the system now converts text into mathematical vectors that preserve meaning.

This is the foundation of Retrieval-Augmented Generation (RAG) systems.

---

Overall Progress

Approximately 40%

# ResearchMate-AI Project Journal

## Day 5

Date:
8-7-26

### Goal

Transform ResearchMate from a semantic search engine into an AI research assistant using Retrieval-Augmented Generation (RAG).

---

## Completed

### AI Integration

✔ Google Gemini API integrated

✔ Environment variable configuration

✔ LLM service implemented

---

### Semantic Search

✔ User query embedding generation

✔ ChromaDB vector retrieval

✔ Similarity score calculation

✔ Top-K retrieval

---

### Retrieval-Augmented Generation

✔ Search results converted into AI context

✔ Prompt engineering implemented

✔ Gemini answer generation

✔ Source-aware responses

---

### Backend Improvements

✔ Better API response

✔ Cleaner search output

✔ Context construction

✔ AI answer formatting

---

## Challenges

- Duplicate vectors due to repeated uploads
- Metadata extraction inconsistency
- Retrieval sometimes returns bibliography chunks
- Prompt engineering required several iterations

---

## Current Status

ResearchMate can now:

✔ Upload research papers

✔ Store vector embeddings

✔ Perform semantic search

✔ Generate AI answers using uploaded papers

---

## Next Goals

Day 6

- Improve retrieval quality
- Better metadata extraction
- Skip bibliography during indexing
- Multi-paper intelligence
- Better ranking

# Changelog

All notable changes to this project will be documented here.

---

## Day 6

### Added

- Persistent ChromaDB
- Semantic Search
- Gemini RAG
- Metadata Extraction
- DOI Extraction
- Abstract Extraction
- Publication Date Extraction
- Multi-PDF Support
- Similarity Score
- Search Time
- Papers Used
- Source Retrieval

### Improved

- Better Chunk Storage
- Better Search Context
- Faster Retrieval
- Cleaner API Responses

### Fixed

- ChromaDB overwrite issue
- Duplicate chunk handling
- Metadata extraction improvements

# Day 7 — Research Paper Intelligence Pipeline

## Date

12 July 2026

## Objective

The goal of Day 7 was to strengthen the research-paper ingestion and retrieval pipeline by improving scholarly metadata extraction, validating ChromaDB storage and semantic retrieval, and completing the first working RAG-based research assistant features.

## Work Completed

### 1. GROBID Integration

Integrated a locally hosted GROBID service for structured scholarly metadata extraction from uploaded research papers.

The system now extracts:

* Paper title
* Authors
* DOI
* Publication date
* Abstract

GROBID TEI XML responses are parsed using `lxml`.

### 2. Publication Date Improvements

Added fallback publication-date extraction from raw PDF text when GROBID returns only a year or incomplete date information.

Supported patterns include:

* IEEE: `date of publication 27 December 2024`
* MDPI: `Published: 8 October 2022`
* `Published online`
* `Publication Date`
* Month-first date formats

Dates are normalized into ISO format when possible.

Example:

`8 October 2022 → 2022-10-08`

### 3. DOI Normalization and Duplicate Detection

Improved DOI normalization and duplicate-paper detection.

The system can detect duplicates using:

* SHA-256 file hash
* DOI
* Normalized paper title

This prevents identical or previously indexed research papers from being stored repeatedly.

### 4. ChromaDB Reset and Fresh Validation

The existing ChromaDB data was cleared and the ingestion pipeline was tested again using fresh research papers.

The tests confirmed successful:

* PDF processing
* Metadata extraction
* Text chunking
* Embedding generation
* Persistent ChromaDB storage
* Duplicate detection

### 5. Semantic Search

Validated semantic search across uploaded research papers using Sentence Transformers and ChromaDB.

The embedding model currently used is:

`all-MiniLM-L6-v2`

The system supports:

* Search across all papers
* Search within one selected paper
* Similarity-based retrieval
* Source chunk reporting
* Paper and author attribution

### 6. RAG Question Answering

Completed the retrieval-augmented generation pipeline.

Flow:

`User Question → Query Embedding → ChromaDB Retrieval → Relevant Chunks → LLM Context → Grounded Answer`

The system successfully answered research questions using retrieved paper content.

It also correctly handled an unrelated question by responding that the uploaded research papers did not contain sufficient information.

### 7. Research Chat Feature

Added a research chat endpoint supporting:

* Questions across all uploaded papers
* Questions restricted to a selected paper
* Retrieved source chunks
* Paper attribution
* Response timing

### 8. Paper Summarization

Added paper summarization functionality.

The summarization pipeline:

* Retrieves all chunks belonging to a paper
* Restores the original chunk order
* Builds the paper context
* Applies a safe character limit
* Generates a structured research summary

The generated summary includes:

* Research objective
* Methodology
* Dataset or participants
* Technologies and algorithms
* Results
* Limitations
* Future research
* Conclusion
* Key findings

### 9. Paper Management Features

The backend now supports:

* List all papers
* Get one paper
* View paper chunks
* Search papers by title
* Filter papers by title or author
* View database statistics
* Delete a paper and its stored PDF

### 10. Architecture Cleanup

Reviewed the empty `vector_service.py`.

It was determined to be unnecessary because:

* `EmbeddingService` already handles vector generation.
* `ChromaService` already handles vector storage and retrieval.

The unused file was removed to avoid duplicate responsibilities.

## Testing Results

The following features were successfully tested:

* PDF upload
* GROBID metadata extraction
* DOI extraction
* Exact publication-date extraction
* ChromaDB persistence
* Duplicate PDF detection
* Semantic search
* Single-paper search
* Multi-paper research chat
* Out-of-context question handling
* Paper summarization
* Source retrieval

## Day 7 Result

Day 7 completed the first end-to-end research intelligence pipeline for ResearchMate AI.

The backend can now:

`Upload → Extract → Understand Metadata → Chunk → Embed → Store → Retrieve → Answer → Summarize`

This marks the transition from a document-storage backend into a functional AI-powered research assistant.

# Day 8 (13 July 2026)

## Goal
Improve the upload pipeline and strengthen ChromaDB storage.

## Completed

- Added SHA-256 file hash generation.
- Implemented exact duplicate detection.
- Added DOI duplicate detection.
- Added title duplicate detection.
- Added page-aware chunk storage.
- Stored page number with every chunk.
- Stored chunk number with every chunk.
- Improved metadata storage.
- Added support for both legacy and page-aware chunk formats.
- Improved upload error handling.
- Verified global semantic search.
- Verified single-paper semantic search.

## Bugs Fixed

- Fixed page-aware chunk compatibility.
- Fixed ChromaDB storage for dictionary chunks.
- Fixed upload pipeline metadata issues.
- Fixed duplicate detection workflow.
- Fixed missing page number retrieval.

## Status

Upload Pipeline : ✅ Stable

Metadata Extraction : ✅ Stable

ChromaDB Storage : ✅ Stable

Semantic Search : ✅ Stable

Single Paper Search : ✅ Stable

# Project Journal

---

# Day 9

Date:
14 July 2026

## Goal

Expand the backend into a feature-rich AI research assistant.

---

## Completed

### Retrieval Improvements

Implemented:

- Semantic reranking
- Duplicate removal
- Metadata-aware retrieval
- Question-aware boosting

---

### Conversation Memory

Added session-aware memory.

Supports contextual follow-up questions.

---

### Research Gap Module

Created:

POST /research-gap

Features:

- Explicit gaps
- Inferred gaps
- Confidence scores
- Evidence
- Recommendations

---

### Paper Comparison

Implemented comparison endpoint.

Supports comparing uploaded papers.

(Current comparison quality improvements are scheduled for Day 10.)

---

### Citation Improvements

Implemented:

- Citation-aware prompting
- Better references
- Deduplicated sources

---

### Analytics

Created analytics endpoint.

Shows:

- Papers
- Authors
- Publishers
- Years
- Chunk statistics

---

### Export

Implemented BibTeX export.

---

### API Improvements

Improved Swagger documentation using strongly typed request models.

---

## Bugs Fixed

✓ Generic Swagger request schemas

✓ Chunk shadowing issue

✓ Better retrieval ranking

---

## Lessons Learned

Building a reliable research assistant requires much more than semantic search.

Conversation memory, structured APIs, metadata extraction, and citation management greatly improve usability.

---

## Next (Day 10)

Planned improvements:

- Multi-section retrieval
- Adjacent chunk merging
- Improved summarization pipeline
- Dedicated comparison prompt
- Better evidence grounding
- Structured comparison tables

---

## Status

Backend foundation completed.

Next phase focuses on improving answer quality and retrieval accuracy.
---

# Development Update — 8 December 2026

## Focus

Improve research analysis capabilities, NLP functionality, and project maintainability.

## Completed

### Paper Comparison
- Improved comparison API response handling.
- Added handling for JSON responses wrapped in Markdown code fences.
- Continued improving structured comparison output.

### NLP Keyword Extraction
- Added a dedicated NLP service.
- Implemented TF-IDF-based keyword extraction.
- Added the NLP API endpoint.
- Registered the NLP router in the FastAPI application.
- Tested keyword extraction against an uploaded research paper.

### Backend Improvements
- Continued refining chat, summarization, research-gap analysis, and retrieval workflows.
- Improved handling of paper identifiers and comparison requests.
- Reviewed ChromaDB storage and retrieval behavior.

### Repository Maintenance
- Updated Git ignore rules for the local ChromaDB database.
- Kept generated database files out of version control.
- Committed and pushed backend improvements.

## Frontend Status

Started reviewing the React frontend and identifying layout and functionality issues.

The dashboard redesign has begun, but the frontend overhaul is not yet complete or fully tested.

## Current Direction

The next development phase will focus on:

- Improving frontend layout and consistency.
- Making visible controls and workflows functional.
- Testing every frontend feature against the backend.
- Improving retrieval accuracy and answer quality.
- Strengthening error handling and application reliability.

## Status

Backend: Ongoing improvements

Frontend: Redesign in progress

Integration testing: Pending
