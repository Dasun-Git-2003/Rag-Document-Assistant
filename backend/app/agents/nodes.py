import re
from typing import Dict, Any, List
from langchain_core.messages import SystemMessage, HumanMessage
from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.agents.state import RAGAgentState
from backend.app.services.retrieval_service import get_retrieval_service
from backend.app.services.citation_service import get_citation_service
from backend.app.services.rag_service import SYSTEM_PROMPT, REWRITE_PROMPT, get_rag_service, extract_text

def question_classifier_node(state: RAGAgentState) -> Dict[str, Any]:
    """Classify the incoming question intent."""
    question = state["question"].lower().strip()
    logger.info(f"[LangGraph Node] Classifying question: '{question}'")

    # Fast heuristic checks
    conversational_greetings = {"hello", "hi", "hey", "good morning", "good evening", "how are you"}
    if question in conversational_greetings:
        return {"question_category": "conversational"}

    if any(k in question for k in ["summarize", "overview", "summary", "give me a brief"]):
        return {"question_category": "summarization"}

    return {"question_category": "factual"}

def query_rewriter_node(state: RAGAgentState) -> Dict[str, Any]:
    """Rewrite query to resolve coreference, and expand if this is a retry."""
    question = state["question"]
    history = state.get("conversation_history", [])
    retry_count = state.get("retry_count", 0)

    rag = get_rag_service()
    rewritten = rag.rewrite_query(question, history)

    # If retrying because initial retrieval was insufficient, expand query keywords
    if retry_count > 0:
        logger.info(f"[LangGraph Node] Query Rewriter (Retry #{retry_count}): expanding keywords")
        rewritten = f"{rewritten} overview key concepts definitions details"

    logger.info(f"[LangGraph Node] Query Rewriter resolved: '{rewritten}'")
    return {"rewritten_query": rewritten}

def document_retriever_node(state: RAGAgentState) -> Dict[str, Any]:
    """Retrieve relevant chunks from vector store and BM25."""
    query = state.get("rewritten_query") or state["question"]
    collection_id = state.get("collection_id", "default")
    logger.info(f"[LangGraph Node] Retrieving documents for query: '{query}' in collection '{collection_id}'")

    retriever = get_retrieval_service()
    chunks = retriever.retrieve(
        query=query,
        collection_id=collection_id,
        top_k=settings.DEFAULT_TOP_K,
        enable_hybrid=True,
        enable_reranking=True
    )
    return {"retrieved_chunks": chunks}

def retrieval_evaluator_node(state: RAGAgentState) -> Dict[str, Any]:
    """Evaluate whether retrieved chunks are relevant enough to answer the question."""
    chunks = state.get("retrieved_chunks", [])
    retry_count = state.get("retry_count", 0)

    if not chunks:
        logger.info(f"[LangGraph Node] Evaluator: No chunks found. Retry count: {retry_count}")
        return {
            "is_relevant": False,
            "evaluation_score": 0.0,
            "retry_count": retry_count + 1
        }

    # Evaluate relevance score
    scores = [c.get("score", 0.0) for c in chunks]
    avg_score = sum(scores) / len(scores) if scores else 0.0
    max_score = max(scores) if scores else 0.0

    # Minimum relevance threshold (dense cosine or rerank score)
    threshold = settings.SIMILARITY_THRESHOLD
    is_rel = (max_score >= threshold) or (avg_score >= threshold * 0.8)

    logger.info(
        f"[LangGraph Node] Evaluator score: avg={avg_score:.3f}, max={max_score:.3f}, "
        f"threshold={threshold:.3f} -> Relevant: {is_rel}"
    )

    if not is_rel:
        return {
            "is_relevant": False,
            "evaluation_score": avg_score,
            "retry_count": retry_count + 1
        }

    return {
        "is_relevant": True,
        "evaluation_score": avg_score
    }

def context_builder_node(state: RAGAgentState) -> Dict[str, Any]:
    """Format context passages with clear source identification."""
    chunks = state.get("retrieved_chunks", [])
    citation_service = get_citation_service()
    context_text, citations_lookup = citation_service.format_sources_for_context(chunks)

    logger.info(f"[LangGraph Node] Context Builder constructed {len(chunks)} sources")
    return {
        "context_text": context_text,
        "available_citations": [c.model_dump() for c in citations_lookup]
    }

def answer_generator_node(state: RAGAgentState) -> Dict[str, Any]:
    """Generate grounded answer using Gemini LLM."""
    context = state.get("context_text", "")
    question = state["question"]
    history = state.get("conversation_history", [])

    rag = get_rag_service()
    prompt = SYSTEM_PROMPT.format(context=context)

    messages = [SystemMessage(content=prompt)]
    for h in history[-4:]:
        if h["role"] == "user":
            messages.append(HumanMessage(content=h["content"]))
        elif h["role"] == "assistant":
            messages.append(HumanMessage(content=h["content"]))
    messages.append(HumanMessage(content=f"Question: {question}\nProvide an answer with citations based strictly on the provided context."))

    try:
        if rag._llm:
            res = rag._llm.invoke(messages)
            answer_text = extract_text(res.content)
        else:
            answer_text = f"[Fallback Mode] Context: {context[:300]}"
    except Exception as e:
        logger.error(f"[LangGraph Node] Answer Generator error: {e}")
        answer_text = f"An error occurred while generating the answer: {str(e)}"

    logger.info("[LangGraph Node] Answer generated successfully")
    return {"answer": answer_text}

def citation_validator_node(state: RAGAgentState) -> Dict[str, Any]:
    """Validate in-text citations against retrieved source IDs."""
    answer = state.get("answer", "")
    available_dicts = state.get("available_citations", [])
    citation_service = get_citation_service()

    from backend.app.schemas.chat import CitationSchema
    available_objs = [CitationSchema(**c) for c in available_dicts]

    cleaned_answer, active_citations = citation_service.validate_and_filter_citations(
        answer, available_objs
    )

    logger.info(f"[LangGraph Node] Citation Validator kept {len(active_citations)} valid citations")
    return {
        "answer": cleaned_answer,
        "citations": [c.model_dump() for c in active_citations]
    }

def insufficient_context_node(state: RAGAgentState) -> Dict[str, Any]:
    """Return explicit insufficient-context response when retries are exhausted."""
    ans = (
        "I could not find sufficient information in the uploaded documents to accurately answer your question. "
        "Please ensure the relevant documents have been uploaded to this collection, or try rephrasing your question."
    )
    logger.info("[LangGraph Node] Insufficient context terminal node reached.")
    return {
        "answer": ans,
        "citations": [],
        "retrieved_chunks": []
    }
