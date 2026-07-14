## Current Features

- Upload research papers (PDF)
- Automatic PDF validation
- UUID-based secure file storage
- Full text extraction
- Metadata extraction
- DOI extraction
- Publication date extraction
- Abstract extraction
- FastAPI REST API
- Interactive Swagger documentation

## ✅ Current Features

- PDF Upload API
- Secure UUID-based PDF Storage
- PDF Validation
- PDF Text Extraction
- Metadata Extraction
  - Title
  - Author
  - DOI (when available)
  - Publication Date (when available)
  - Abstract (when available)
- Intelligent Text Chunking
- Sentence Embedding Generation using Sentence Transformers
- REST API Documentation with Swagger UI

---

## 🧠 AI Pipeline

---

## Technologies Used

- Python 3.14
- FastAPI
- PyMuPDF (fitz)
- Pydantic
- Sentence Transformers
- HuggingFace Transformers
- Torch
- Git
- GitHub

---

## Upcoming Features

- ChromaDB Integration
- Semantic Search
- AI Question Answering
- Multi-Paper Analysis
- Literature Review Generation
- Research Gap Detection
- Citation Recommendation
- React Frontend

# ResearchMate-AI

ResearchMate-AI is an AI-powered research assistant that allows users to upload research papers, build a semantic knowledge base, and ask natural language questions about uploaded documents.

---

## Features

### PDF Processing
- Upload research papers (PDF)
- Automatic PDF validation
- Secure UUID-based storage
- Text extraction
- Metadata extraction
- Preview generation

### AI Pipeline
- Intelligent text chunking
- SentenceTransformer embeddings
- ChromaDB vector database
- Semantic search
- Retrieval-Augmented Generation (RAG)
- Gemini AI integration

### Search
- Natural language search
- Semantic similarity retrieval
- AI-generated answers
- Source chunk retrieval
- Match score calculation

---

## Technology Stack

Backend
- FastAPI
- Python

AI
- Sentence Transformers
- Google Gemini
- ChromaDB

Libraries
- PyMuPDF
- python-dotenv
- chromadb
- sentence-transformers

---

## Current Progress

✅ PDF Upload

✅ Metadata Extraction

✅ Text Chunking

✅ Embedding Generation

✅ ChromaDB Storage

✅ Semantic Search

✅ Gemini Integration

✅ Retrieval-Augmented Generation (RAG)

---

## Upcoming Features

- Better metadata extraction
- Smart chunk filtering
- Multi-paper intelligence
- Citation generation
- Research paper comparison
- Frontend dashboard
- Authentication
- Research workspace

# ResearchMate AI

ResearchMate AI is an AI-powered research assistant that allows users to upload research papers, perform semantic search, and ask questions using Retrieval-Augmented Generation (RAG).

The system extracts text from PDFs, generates embeddings, stores them in ChromaDB, retrieves relevant information, and generates accurate answers using Google's Gemini model.

---

## Features

### PDF Processing

- Upload research papers
- Automatic text extraction
- Metadata extraction
- Text cleaning
- Smart chunking

### AI Search

- Semantic Search
- Vector Embeddings
- ChromaDB
- Retrieval Augmented Generation (RAG)
- Google Gemini Integration

### Metadata Extraction

- Paper Title
- DOI
- Publication Date
- Abstract
- Author (basic support)

### Search Output

- AI Generated Answer
- Similarity Score
- Source Papers
- Retrieved Chunks
- Search Time

### Multi-PDF Support

- Store multiple research papers
- Search across all uploaded papers
- Persistent Vector Database

---

## Tech Stack

### Backend

- FastAPI
- Python

### AI

- Sentence Transformers
- Google Gemini
- ChromaDB

### PDF Processing

- PyMuPDF
- Regex Metadata Extraction

---

## Project Structure

backend/

├── database/

├── models/

├── routes/

├── services/

├── uploads/

├── main.py

---

## Current Progress

### Completed

- PDF Upload
- Metadata Extraction
- Text Cleaning
- Chunk Generation
- Embedding Generation
- ChromaDB Storage
- Semantic Search
- Gemini RAG
- Multiple PDF Support

### Upcoming

- Paper Management
- Chat Memory
- Research Notes
- Frontend
- Authentication
- Deployment

---

## License

MIT License

## Current Project Status

ResearchMate AI currently has a working backend pipeline for intelligent research-paper ingestion, retrieval, question answering, and summarization.

### Current Pipeline

`PDF Upload → Text Extraction → GROBID Metadata Extraction → Chunking → Sentence Transformer Embeddings → ChromaDB → Semantic Retrieval → LLM Response`

### Implemented Features

* Research paper PDF upload
* Structured scholarly metadata extraction using GROBID
* Title, author, DOI, publication date, and abstract extraction
* Publication-date fallback extraction from raw PDF text
* DOI normalization
* Duplicate detection using SHA-256 hash, DOI, and title
* Research paper text chunking
* Sentence Transformer embedding generation
* Persistent ChromaDB vector storage
* Semantic search across all papers
* Semantic search within a selected paper
* RAG-based research question answering
* Multi-paper research chat
* Grounded handling of questions unsupported by uploaded papers
* Research paper summarization
* Source chunk retrieval
* Paper listing and metadata retrieval
* Paper title search
* Paper filtering by title and author
* Database statistics
* Paper and PDF deletion

### AI and Retrieval Stack

* **Embeddings:** `sentence-transformers/all-MiniLM-L6-v2`
* **Vector Database:** ChromaDB
* **Metadata Extraction:** GROBID
* **TEI XML Parsing:** lxml
* **Backend API:** FastAPI
* **RAG Generation:** LLM service

### Backend Structure

```text
backend/
├── api/
│   ├── chat.py
│   ├── paper.py
│   ├── search.py
│   ├── summarize.py
│   └── upload.py
├── database/
│   ├── chroma_db/
│   └── chroma_service.py
├── models/
├── services/
│   ├── embedding_service.py
│   ├── grobid_service.py
│   └── llm_service.py
├── uploads/
└── utils/
```

### Current Capabilities

ResearchMate AI can now ingest research papers and transform them into a searchable research knowledge base. Users can ask questions across the complete paper collection, restrict questions to a specific paper, inspect retrieved source chunks, and generate structured paper summaries.

The project currently has a functional end-to-end RAG backend. The next major development phase will focus on improving retrieval quality, citation grounding, conversational memory, paper comparison, and frontend integration.

Day 8 – ChromaDB & Upload Pipeline Improvements (July 13, 2026)
New Features
Added page-aware chunk metadata.
Each stored chunk now contains:
Page number
Chunk number
Chunk length
Added SHA-256 file hash generation for exact duplicate detection.
Added duplicate detection using:
File Hash
DOI
Paper Title
Improved ChromaDB metadata structure for future filtering.
Added support for both legacy and page-aware chunks.
Improvements
Improved upload pipeline stability.
Better metadata validation before storing documents.
Better compatibility with GROBID metadata extraction.
Cleaner upload workflow and error handling.

# 🚀 Day 9 Progress Update

## Overview

Day 9 focused on expanding ResearchMate AI into a feature-rich research assistant backend by adding conversation memory, research-gap discovery, paper comparison, analytics, citation improvements, and API refinements.

---

## ✅ Backend Improvements

### Intelligent Retrieval

Implemented:

- Semantic retrieval ranking
- Duplicate chunk removal
- Question-aware retrieval boosting
- Metadata-aware filtering

---

### Structured Answer Generation

Responses now include:

- Summary
- Key Findings
- Evidence
- Limitations
- Future Work
- References

---

### Conversation Memory

Implemented session-based conversation memory.

Supports contextual follow-up questions without requiring users to repeat previous context.

---

### Research Gap Discovery

Added new endpoint:

```
POST /research-gap/
```

Features:

- Explicit research gaps
- Inferred research gaps
- Confidence score
- Importance level
- Supporting evidence
- Recommendations

---

### Paper Comparison

Added paper comparison endpoint.

Supports comparison between two uploaded papers using retrieved evidence.

(Current comparison pipeline will be further enhanced in Day 10.)

---

### Citation Improvements

Implemented:

- Citation-aware prompting
- Better reference formatting
- Deduplicated citations

---

### Analytics

Added:

```
GET /analytics
```

Returns:

- Total papers
- Authors
- Publishers
- Publication years
- Chunk statistics

---

### Export

Implemented:

- BibTeX export

---

### API Improvements

Improved Swagger documentation using strongly typed Pydantic request models.

---

## Backend Status

Implemented APIs

- Upload PDF
- Search
- Chat
- Summarize
- Compare
- Research Gap
- Analytics
- Export Citation

---

## Current Progress

Backend Progress

██████████████████░░ 90%

Frontend Progress

░░░░░░░░░░░░░░░░░░░░ 0%

Overall Project

███████████████░░░░░ 75%