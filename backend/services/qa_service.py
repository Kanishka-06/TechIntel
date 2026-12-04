
from backend.services.retrieval import retrieve_passages
from backend.services.llm_service import generate_text



def answer_question(question):
    passages = retrieve_passages(question, top_k=10)

    if not passages:
        return {
            "answer": "No relevant information was found in the uploaded documents.",
            "sources": []
        }

    # Combine evidence from all retrieved documents.
    context_parts = []
    sources = []

    for p in passages:
        context_parts.append(
            f"""
Document: {p['filename']}
Page: {p['page']}
Relevance: {p['score']}

Evidence:
{p['text']}
"""
        )

        sources.append({
            "filename": p["filename"],
            "page": p["page"],
            "relevance_score": p["score"],
            "supporting_text": p["text"]
        })

    context = "\n\n".join(context_parts)

    prompt = f"""
You are analyzing multiple academic experiment documents.

User's question:
{question}

Evidence from the uploaded documents:
{context}

Instructions:
1. Answer the question using only the supplied evidence.
2. Consider evidence from ALL relevant documents.
3. When comparing experiments, organize the answer by aspects
   such as objectives, datasets, architectures, and training.
4. Clearly identify which document each finding comes from.
5. Include page references for factual claims.
6. Do not assume missing information.
7. If a detail is unavailable, explicitly state that it
   is not provided in the supplied evidence.
8. Do not repeat the same information unnecessarily.
9. Use clear headings, tables, and bullet points where useful.

Provide one unified answer, not separate answers for each document.
"""

    answer = generate_text(
        prompt=prompt,
        system_instruction=(
            "You are TechIntel, an academic research assistant. "
            "Analyze evidence across multiple documents carefully. "
            "Be accurate, concise, and evidence-based. "
            "Never fabricate facts or references."
        )
    )

    return {
        "answer": answer,
        "sources": sources
    }
