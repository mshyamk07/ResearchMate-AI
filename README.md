# ResearchMate AI

ResearchMate AI is an AI-powered research assistant designed to help researchers organize, search, understand, and analyze academic papers in one workspace.

## Features

### Paper Management
- Upload and validate research paper PDFs.
- Extract scholarly metadata using GROBID.
- Extract titles, authors, DOIs, publication dates, and abstracts.
- Detect duplicates using SHA-256 hashes, DOI, and normalized titles.
- Store paper metadata and extracted content.

### AI Research
- Intelligent text chunking and embeddings.
- Persistent ChromaDB vector storage.
- Semantic search across multiple papers.
- Single-paper search.
- Retrieval-Augmented Generation (RAG).
- AI-powered research chat with session memory.
- Structured paper summarization.
- Source-aware answers and retrieved evidence.

### Research Analysis
- Compare two research papers.
- Identify explicit and inferred research gaps.
- Extract keywords using TF-IDF.
- View research database analytics.
- Generate citation information and BibTeX exports.

### Frontend
- React-based research workspace.
- Dashboard and paper upload interface.
- Chat, summarization, comparison, and research-gap pages.
- Analytics, citations, and settings pages.

The frontend is currently undergoing a redesign and functionality review.

## Technology Stack

| Area | Technologies |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| Frontend | React, Vite, Tailwind CSS |
| Vector Database | ChromaDB |
| Embeddings | Sentence Transformers |
| Metadata Extraction | GROBID, TEI XML |
| PDF Processing | PyMuPDF |
| NLP | TF-IDF |
| AI Generation | Google Gemini / configured LLM service |
| Version Control | Git, GitHub |

## Research Pipeline

`PDF Upload → Text Extraction → Metadata Extraction → Chunking → Embeddings → ChromaDB → Retrieval → AI Analysis`

## Project Structure

```text
ResearchMate-AI/
├── backend/
│   ├── api/
│   ├── database/
│   ├── models/
│   ├── services/
│   └── main.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── hooks/
│   │   └── lib/
│   └── package.json
├── PROJECT_JOURNAL.md
├── CHANGELOG.md
├── README.md
└── requirements.txt
```

## Running Locally

### Backend

Create and activate a Python virtual environment, install the dependencies, and configure the required environment variables.

Start the API from the project root:

```powershell
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

API documentation:

`http://127.0.0.1:8000/docs`

### Frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Use the environment configuration required by the project to connect the frontend to the backend.

## Current Development Status

### Implemented
- PDF ingestion and metadata extraction.
- Duplicate detection.
- Persistent vector storage.
- Semantic retrieval and RAG.
- Research chat and conversation memory.
- Paper summarization.
- Paper comparison API.
- Research-gap analysis.
- Analytics API.
- Citation and BibTeX functionality.
- TF-IDF keyword extraction.

### In Progress
- Frontend redesign.
- Frontend and backend integration testing.
- Retrieval and answer-quality improvements.
- Reliability and usability improvements.

## License

MIT License
