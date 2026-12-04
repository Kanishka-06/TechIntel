# TechIntel — AI-Powered Research Intelligence Workspace

TechIntel is an AI-powered research workspace designed to help users explore, analyze, compare, and understand technical and academic PDF documents.

It combines PDF text extraction, TF-IDF-based information retrieval, LLM-powered question answering, document comparison, and knowledge graph generation in a unified web application.

## Features

- **PDF Document Management:** Upload and manage academic papers and technical PDFs.
- **Multi-Document Research:** Retrieve relevant passages across multiple uploaded documents.
- **Evidence-Based Q&A:** Ask questions about uploaded documents and receive answers supported by document names and page references.
- **Document Comparison:** Compare two documents across their methodologies, findings, similarities, differences, and limitations.
- **Knowledge Graph Generation:** Extract concepts and relationships from research documents and represent them as a graph.
- **Research Dashboard:** Access document management and research tools through a unified interface.

## Technology Stack

### Backend
- Python
- FastAPI
- Uvicorn
- PyMuPDF
- Scikit-learn
- Groq API
- Python-dotenv

### Frontend
- HTML
- CSS
- JavaScript

### AI and Information Retrieval
- Groq-hosted Large Language Model
- TF-IDF vectorization
- Cosine similarity
- Retrieval-augmented question answering
- LLM-based document comparison
- LLM-based knowledge graph extraction

### Storage
- Local PDF file storage
- JSON-based document metadata storage

## System Architecture

TechIntel follows a frontend-backend architecture.

1. Users interact with the web interface.
2. The frontend sends HTTP requests to the FastAPI backend.
3. Uploaded PDFs are processed using PyMuPDF.
4. Extracted page text and document metadata are stored locally.
5. The retrieval module uses TF-IDF and cosine similarity to identify relevant passages.
6. The Q&A module supplies retrieved evidence to a Groq-hosted language model.
7. The comparison and graph modules use the language model to generate structured research insights.
8. Results are returned to the frontend for display.

## Project Structure

```text
TechIntel/
│
├── backend/
│   ├── main.py
│   └── services/
│       ├── comparison_service.py
│       ├── document_store.py
│       ├── graph_service.py
│       ├── llm_service.py
│       ├── pdf_service.py
│       ├── qa_service.py
│       └── retrieval.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   └── config.js
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Kanishka-06/TechIntel.git
cd TechIntel
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
```

Replace the placeholder with your own Groq API key. Never commit `.env` or expose API credentials publicly.

### 5. Start the backend

From the project root, run:

```bash
python -m uvicorn backend.main:app --reload
```

The backend will be available at:

`http://127.0.0.1:8000`

### 6. Open the frontend

Open `frontend/index.html` using the VS Code Live Server extension.

The frontend is configured to communicate with the local backend at:

`http://127.0.0.1:8000`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome and status |
| GET | `/health` | Backend health check |
| POST | `/upload` | Upload and process a PDF |
| GET | `/documents` | List uploaded documents |
| GET | `/documents/{document_id}` | Retrieve document details |
| GET | `/search` | Search relevant document passages |
| GET | `/ask` | Ask questions using document evidence |
| GET | `/compare` | Compare two uploaded documents |
| GET | `/graph` | Generate a knowledge graph |

Interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

## Core Modules

- **pdf_service.py:** Extracts text from PDF documents page by page.
- **document_store.py:** Manages document metadata and local storage.
- **retrieval.py:** Retrieves relevant passages using TF-IDF and cosine similarity.
- **qa_service.py:** Generates evidence-based answers using retrieved document context.
- **comparison_service.py:** Compares documents and generates structured research insights.
- **graph_service.py:** Extracts concepts and relationships to construct a knowledge graph.
- **llm_service.py:** Handles communication with the Groq-hosted language model.

## Current Limitations

- Scanned PDFs without an embedded text layer are not processed through OCR.
- Retrieval uses TF-IDF and lexical similarity rather than dense semantic embeddings.
- Document metadata is stored locally in JSON rather than a database.
- Language model outputs depend on the quality of extracted text and retrieved context.
- Document comparison currently limits the text supplied from each document.
- Knowledge graph quality depends on language model extraction.

## Future Improvements

- Semantic retrieval using embedding models and vector databases.
- OCR support for scanned documents.
- Advanced RAG pipelines and reranking.
- Persistent database integration.
- Improved knowledge graph exploration and filtering.
- More comprehensive research synthesis across larger document collections.

## Author

**Kanishka Bhandari**

AI/ML Engineering Student

GitHub: https://github.com/Kanishka-06