
import json
import os

STORE_PATH = os.path.join("uploads", "documents.json")


def load_documents():
    if not os.path.exists(STORE_PATH):
        return []

    with open(STORE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_documents(documents):
    os.makedirs("uploads", exist_ok=True)

    with open(STORE_PATH, "w", encoding="utf-8") as f:
        json.dump(documents, f, indent=4, ensure_ascii=False)


def add_document(document):
    documents = load_documents()
    documents.append(document)
    save_documents(documents)
    return document


def get_all_documents():
    return load_documents()


def get_document(document_id):
    documents = load_documents()

    for document in documents:
        if document["document_id"] == document_id:
            return document

    return None
