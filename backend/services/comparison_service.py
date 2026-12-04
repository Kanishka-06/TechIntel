
import json
import re

from backend.services.document_store import get_document
from backend.services.llm_service import generate_text


def parse_comparison_response(response):
    """
    Convert the LLM response into a Python dictionary.
    Handles JSON responses wrapped in Markdown or extra text.
    """

    response = response.strip()

    # Remove Markdown JSON code fences if present.
    response = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        response,
        flags=re.IGNORECASE
    ).strip()

    try:
        return json.loads(response)

    except json.JSONDecodeError:
        # Try extracting the JSON object from surrounding text.
        match = re.search(r"\{.*\}", response, re.DOTALL)

        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass

    # Preserve the original response if valid JSON isn't returned.
    return {
        "analysis": response,
        "note": "The model returned a non-JSON response."
    }


def compare_documents(document_id_a, document_id_b):

    doc_a = get_document(document_id_a)
    doc_b = get_document(document_id_b)

    if not doc_a or not doc_b:
        raise ValueError("One or both documents were not found.")

    if document_id_a == document_id_b:
        raise ValueError("Please select two different documents.")

    text_a = "\n".join(
        page["text"] for page in doc_a.get("pages", [])
    )

    text_b = "\n".join(
        page["text"] for page in doc_b.get("pages", [])
    )

    if not text_a.strip() or not text_b.strip():
        raise ValueError(
            "One or both documents contain no extractable text."
        )

    # Limit input size for the current model.
    text_a = text_a[:3000]
    text_b = text_b[:3000]

    prompt = f"""
Compare the following two academic documents.

DOCUMENT A:
{text_a}

DOCUMENT B:
{text_b}

Perform a detailed, evidence-based comparison.

Return ONLY a valid JSON object using exactly this structure:

{{
    "summary": "Overall comparison of both documents",
    "similarities": [
        "Similarity 1"
    ],
    "differences": [
        "Difference 1"
    ],
    "methodology_comparison": "Compare the research methodologies",
    "findings_comparison": "Compare the major findings",
    "limitations_comparison": "Compare limitations mentioned in both documents",
    "conclusion": "Overall conclusion from the comparison"
}}

Instructions:
1. Use only information available in the documents.
2. Never invent methodologies, findings, or limitations.
3. Clearly distinguish information from Document A and Document B.
4. If information is unavailable, explicitly mention that.
5. Do not assume that missing information means the documents disagree.
6. Do not include Markdown formatting or code fences.
7. Return valid JSON only.
"""

    response = generate_text(
        prompt=prompt,
        system_instruction=(
            "You are TechIntel, an academic research comparison assistant. "
            "Compare documents carefully using only supplied evidence. "
            "Never fabricate information. "
            "Return strictly valid JSON without additional commentary."
        )
    )

    comparison = parse_comparison_response(response)

    return {
        "document_a": doc_a.get(
            "original_filename", doc_a["filename"]
        ),
        "document_b": doc_b.get(
            "original_filename", doc_b["filename"]
        ),
        "comparison": comparison
    }
