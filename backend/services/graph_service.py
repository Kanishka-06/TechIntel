
import json
import re

from backend.services.document_store import get_all_documents
from backend.services.llm_service import generate_text


# Number of pages processed in a single API request
PAGES_PER_BATCH = 3


def parse_triplets(response):
    """Safely extract JSON triplets from the LLM response."""

    response = response.strip()

    response = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        response,
        flags=re.IGNORECASE
    ).strip()

    try:
        result = json.loads(response)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", response, re.DOTALL)

        if not match:
            return []

        try:
            result = json.loads(match.group())
        except json.JSONDecodeError:
            return []

    if not isinstance(result, dict):
        return []

    triplets = result.get("triplets", [])

    return triplets if isinstance(triplets, list) else []


def is_meaningful_entity(entity):
    """Remove obvious code fragments and meaningless entities."""

    entity = str(entity).strip()

    if len(entity) < 3 or len(entity) > 100:
        return False

    if entity.lower() in {
        "none", "null", "true", "false",
        "unknown", "n/a", "not available"
    }:
        return False

    # Ignore entities that are only numbers.
    if re.fullmatch(r"[\d.\-]+", entity):
        return False

    # Ignore common code-like expressions.
    if any(symbol in entity for symbol in ["()", "[]", "{}", "=>", "=="]):
        return False

    return True
# ==========================================
# ENTITY NORMALIZATION
# ==========================================

def normalize_entity(entity):
    """Convert common variations of research concepts into canonical names."""

    entity = re.sub(r"\s+", " ", str(entity)).strip()

    normalized = re.sub(
        r"[^a-z0-9]+",
        " ",
        entity.casefold()
    ).strip()

    aliases = {
    # Convolutional Neural Networks
    "cnn": "Convolutional Neural Network",
    "cnn model": "Convolutional Neural Network",
    "cnn architecture": "Convolutional Neural Network",
    "convolutional neural network": "Convolutional Neural Network",
    "convolutional neural network model": "Convolutional Neural Network",
    "convolutional neural network cnn": "Convolutional Neural Network",

    # Pooling
    "maxpooling2d": "Max Pooling",
    "maxpooling2d layer": "Max Pooling",
    "max pooling": "Max Pooling",
    "max pooling layer": "Max Pooling",

    # Fully connected / Dense layers
    "fully connected layer": "Dense Layer",
    "fully connected layers": "Dense Layer",
    "dense layer": "Dense Layer",
    "dense layers": "Dense Layer",

    # Artificial Neural Networks
    "ann": "Artificial Neural Network",
    "artificial neural network": "Artificial Neural Network",
    "artificial neural network model": "Artificial Neural Network",

    # Recurrent Neural Networks
    "rnn": "Recurrent Neural Network",
    "recurrent neural network": "Recurrent Neural Network",

    # Long Short-Term Memory
    "lstm": "Long Short-Term Memory",
    "long short term memory": "Long Short-Term Memory",
    "lstm network": "Long Short-Term Memory"
}

    return aliases.get(normalized, entity)

def extract_batch_triplets(document_name, pages):
    """Extract research-level relationships from multiple pages."""

    page_text = "\n\n".join(
        f"PAGE {page.get('page')}:\n{page.get('text', '')[:2500]}"
        for page in pages
        if page.get("text", "").strip()
    )

    if not page_text.strip():
        return []

    allowed_pages = {
        page.get("page") for page in pages
    }

    prompt = f"""
You are extracting a research knowledge graph from an academic document.

DOCUMENT: {document_name}

DOCUMENT PASSAGES:
{page_text}

Extract only meaningful academic and research-level entities.

Prioritize:
- Research topics and concepts
- Machine learning and deep learning models
- Algorithms and architectures
- Datasets
- Research methodologies
- Applications
- Experimental findings
- Evaluation metrics
- Important limitations

DO NOT extract:
- Python variables or function names
- Imports, libraries, or plotting commands
- Individual code statements
- Generic programming operations
- Numbers without research significance
- Repeated or meaningless entities

Return ONLY valid JSON in this exact structure:

{{
    "triplets": [
        {{
            "subject": "Convolutional Neural Network",
            "relation": "used for",
            "object": "Brain MRI classification",
            "page": 1
        }}
    ]
}}

Rules:
1. Every relationship must be supported by the supplied passages.
2. Keep entity names concise and consistent.
3. Use meaningful relationship labels.
4. Use the correct page number from the supplied passages.
5. Do not invent findings, results, or relationships.
6. Avoid extracting implementation-level code details.
7. Return an empty triplets array if no meaningful relationships exist.
8. Return valid JSON only.
"""

    response = generate_text(
        prompt=prompt,
        system_instruction=(
            "You are an academic knowledge graph extraction system. "
            "Extract only meaningful research concepts and explicitly "
            "supported relationships. Never invent information. "
            "Return strictly valid JSON."
        )
    )

    triplets = parse_triplets(response)

    valid_triplets = []

    for triplet in triplets:
        if not isinstance(triplet, dict):
            continue

        subject = str(triplet.get("subject", "")).strip()
        relation = str(triplet.get("relation", "")).strip()
        obj = str(triplet.get("object", "")).strip()
        page = triplet.get("page")

        if not (
            is_meaningful_entity(subject)
            and is_meaningful_entity(obj)
            and relation
        ):
            continue

        try:
            page = int(page)
        except (TypeError, ValueError):
            continue

        if page not in allowed_pages:
            continue

        valid_triplets.append({
            "subject": subject,
            "relation": relation,
            "object": obj,
            "page": page
        })

    return valid_triplets


def generate_knowledge_graph(document_ids=None):

    documents = get_all_documents()

    if document_ids:
        documents = [
            doc for doc in documents
            if doc.get("document_id") in document_ids
        ]

    nodes = {}
    edges = []
    seen_edges = set()

    for document in documents:

        filename = document.get(
            "original_filename",
            document.get("filename", "Unknown document")
        )

        pages = [
            page for page in document.get("pages", [])
            if page.get("text", "").strip()
        ]

        # Process pages in batches instead of individually.
        for start in range(0, len(pages), PAGES_PER_BATCH):

            batch = pages[start:start + PAGES_PER_BATCH]

            try:
                triplets = extract_batch_triplets(
                    filename,
                    batch
                )

                for triplet in triplets:

                    subject = triplet["subject"]
                    relation = triplet["relation"]
                    obj = triplet["object"]
                    page_number = triplet["page"]
                    # Normalize entity names before creating graph nodes
                    subject = normalize_entity(subject)
                    obj = normalize_entity(obj)

                    # Merge entities regardless of capitalization.
                    subject_key = subject.casefold()
                    object_key = obj.casefold()

                    nodes.setdefault(subject_key, {
                        "id": subject_key,
                        "label": subject
                    })

                    nodes.setdefault(object_key, {
                        "id": object_key,
                        "label": obj
                    })

                    edge_key = (
                        subject_key,
                        relation.casefold(),
                        object_key,
                        filename,
                        page_number
                    )

                    if edge_key in seen_edges:
                        continue

                    seen_edges.add(edge_key)

                    edges.append({
                        "source": subject_key,
                        "target": object_key,
                        "label": relation,
                        "document": filename,
                        "page": page_number
                    })

            except Exception as e:
                print(
                    f"Graph extraction error in {filename}, "
                    f"batch starting at page index {start}: {e}"
                )

    return {
        "nodes": list(nodes.values()),
        "edges": edges
    }
