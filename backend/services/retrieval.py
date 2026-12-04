
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from backend.services.document_store import get_all_documents



def retrieve_passages(question, top_k=5):
    documents = get_all_documents()

    if not documents:
        return []

    question_lower = question.lower()

    # Detect whether the question explicitly mentions an experiment number.
    import re

    experiment_match = re.search(
        r"\b(?:experiment|exp)\s*[-_ ]*0*(\d+)\b",
        question_lower
    )

    target_experiment = (
        experiment_match.group(1)
        if experiment_match
        else None
    )

    # Restrict retrieval to the matching experiment document when identified.
    if target_experiment:
        matching_documents = []

        for document in documents:
            filename = document.get(
                "original_filename",
                document.get("filename", "")
            ).lower()

            filename_match = re.search(
                r"(?:experiment|exp)[\s_-]*0*(\d+)\b",
                filename
            )

            if filename_match and filename_match.group(1) == target_experiment:
                matching_documents.append(document)

        if not matching_documents:
            return []

        documents = matching_documents
    passages = []

    for document in documents:
        for page in document.get("pages", []):
            text = page.get("text", "").strip()

            if text:
                passages.append({
                    "document_id": document["document_id"],
                    "filename": document.get(
                        "original_filename",
                        document["filename"]
                    ),
                    "page": page["page"],
                    "text": text
                })

    if not passages:
        return []

    texts = [p["text"] for p in passages]

    # Expand common research questions with related keywords.
    expanded_question = question.lower()

    question_expansions = {
        "objective": "aim purpose goal",
        "aim": "objective purpose goal",
        "purpose": "aim objective goal",
        "explain": "describe discuss",
        "summary": "overview key points",
        "architecture": "model layers network structure",
        "methodology": "method procedure implementation",
        "performance": "evaluation results metrics accuracy"
}

    for keyword, expansion in question_expansions.items():
        if keyword in expanded_question:
            expanded_question += " " + expansion

    try:
        vectorizer = TfidfVectorizer(stop_words="english")
        matrix = vectorizer.fit_transform(texts + [expanded_question])
        scores = cosine_similarity(
            matrix[-1],
            matrix[:-1]
        ).flatten()

    except ValueError:
        return []

    for passage, score in zip(passages, scores):
        passage["score"] = round(float(score), 4)

    # Remove passages with no meaningful textual match.
    relevant_passages = [
        passage for passage in passages
        if passage["score"] >= 0.01
    ]

    relevant_passages.sort(
        key=lambda p: p["score"],
        reverse=True
    )

    return relevant_passages[:top_k]
