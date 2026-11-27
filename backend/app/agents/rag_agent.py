import time
from typing import Dict, Any, List
from backend.app.config import settings
from backend.app.graph.state import AgentState
from backend.app.memory.vector_store import vector_store

def rag_node(state: AgentState) -> Dict[str, Any]:
    """Agentic RAG with self-correction: queries vector store and rewrites if confidence is low."""
    email = state["email"]
    subject = email.get("subject", "")
    trace_events = list(state.get("trace_events", []))
    
    initial_query = f"{subject} {email.get('body', '')[:100]}"
    results = vector_store.search_knowledge(initial_query, n_results=2)
    top_sim = results[0]["similarity"] if results else 0.0

    retry_count = state.get("rag_retry_count", 0)
    rewritten_query = initial_query

    # Agentic RAG Self-Correction: If similarity is below threshold, re-write query with expanded keywords
    if top_sim < settings.RAG_SIMILARITY_THRESHOLD and retry_count == 0:
        rewritten_query = f"{subject} board review NRR metrics guidelines protocol corporate policy"
        trace_events.append({
            "agent": "Research (Agentic RAG)",
            "action": "rag_self_correction_triggered",
            "data": {
                "initial_similarity": round(top_sim, 2),
                "threshold": settings.RAG_SIMILARITY_THRESHOLD,
                "reason": "Top retrieval similarity below confidence threshold. Rewriting search query with expanded semantic terms.",
                "original_query": initial_query[:60] + "...",
                "rewritten_query": rewritten_query
            },
            "timestamp": time.time()
        })
        
        # Retry with rewritten query
        results = vector_store.search_knowledge(rewritten_query, n_results=2)
        retry_count = 1

    # Also fetch past sent emails for authentic user tone modeling
    tone_samples = vector_store.get_tone_samples(subject, n_results=2)

    trace_events.append({
        "agent": "Research (Agentic RAG)",
        "action": "knowledge_retrieved",
        "data": {
            "matched_docs": [r["metadata"].get("title") for r in results],
            "top_similarity": round(results[0]["similarity"], 2) if results else 0.0,
            "tone_samples_loaded": len(tone_samples)
        },
        "timestamp": time.time()
    })

    return {
        "rag_context": results,
        "rag_query": rewritten_query,
        "rag_retry_count": retry_count,
        "tone_context": tone_samples,
        "current_step": "rag",
        "trace_events": trace_events
    }
