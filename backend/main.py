
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi import UploadFile,File,HTTPException
from rich.prompt import Prompt
from backend.services.pdf_service import process_pdf
from backend.services.document_store import add_document, get_all_documents, get_document
from backend.services.retrieval import retrieve_passages
from backend.services.qa_service import answer_question
from backend.services.comparison_service import compare_documents
from backend.services.graph_service import generate_knowledge_graph


app = FastAPI(
    title="TechIntel API",
    description="AI-powered technical document intelligence platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://127.0.0.1:5500",
    "http://localhost:5500",
    "http://127.0.0.1:5501",
    "http://localhost:5501",
],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "Welcome to TechIntel",
        "status": "running"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "application": "TechIntel"
    }

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    try:
        content = await file.read()
        result = process_pdf(content)
        result["original_filename"] = file.filename
        add_document(result)

        return {
            "message": "PDF uploaded and processed successfully",
            **result
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents")
def list_documents():
    documents = get_all_documents()

    return [
        {
            "document_id": doc["document_id"],
            "original_filename": doc.get("original_filename", doc["filename"]),
            "total_pages": doc["total_pages"]
        }
        for doc in documents
    ]


@app.get("/documents/{document_id}")
def retrieve_document(document_id: str):
    document = get_document(document_id)

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    return document

@app.get("/search")
def search_documents(question: str, top_k: int = 5):
    if not question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    results = retrieve_passages(question, top_k)

    return {
        "question": question,
        "results_found": len(results),
        "results": results
    }

@app.get("/ask")
def ask_question(question: str):
    if not question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    try:
        return answer_question(question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/compare")
def compare_two_documents(document_id_a: str, document_id_b: str):
    try:
        return compare_documents(document_id_a, document_id_b)

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/graph")
def get_knowledge_graph(document_ids: str = None):
    try:
        selected_ids = (
            [item.strip() for item in document_ids.split(",") if item.strip()]
            if document_ids else None
        )

        return generate_knowledge_graph(selected_ids)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))