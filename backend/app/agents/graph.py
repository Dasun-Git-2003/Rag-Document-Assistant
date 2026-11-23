from langgraph.graph import END, StateGraph

from backend.app.agents.nodes import (
    answer_generator_node,
    citation_validator_node,
    context_builder_node,
    document_retriever_node,
    insufficient_context_node,
    query_rewriter_node,
    question_classifier_node,
    retrieval_evaluator_node,
)
from backend.app.agents.state import RAGAgentState
from backend.app.core.logging import logger


def route_retrieval_evaluation(state: RAGAgentState) -> str:
    """Conditional router based on retrieval relevance and retry limit."""
    is_relevant = state.get("is_relevant", False)
    retry_count = state.get("retry_count", 0)
    max_retries = state.get("max_retries", 2)

    if is_relevant:
        logger.info("[LangGraph Router] Retrieval deemed relevant -> proceeding to context_builder")
        return "context_builder"
    elif retry_count <= max_retries:
        logger.info(f"[LangGraph Router] Relevance insufficient -> retrying retrieval ({retry_count}/{max_retries})")
        return "query_rewriter"
    else:
        logger.info(f"[LangGraph Router] Retries exhausted ({retry_count} > {max_retries}) -> insufficient_context")
        return "insufficient_context"


def build_rag_graph():
    """Build and compile the LangGraph workflow."""
    builder = StateGraph(RAGAgentState)

    # Add all nodes
    builder.add_node("question_classifier", question_classifier_node)
    builder.add_node("query_rewriter", query_rewriter_node)
    builder.add_node("document_retriever", document_retriever_node)
    builder.add_node("retrieval_evaluator", retrieval_evaluator_node)
    builder.add_node("context_builder", context_builder_node)
    builder.add_node("answer_generator", answer_generator_node)
    builder.add_node("citation_validator", citation_validator_node)
    builder.add_node("insufficient_context", insufficient_context_node)

    # Set entry point
    builder.set_entry_point("question_classifier")

    # Define linear transitions
    builder.add_edge("question_classifier", "query_rewriter")
    builder.add_edge("query_rewriter", "document_retriever")
    builder.add_edge("document_retriever", "retrieval_evaluator")

    # Conditional routing after retrieval evaluation
    builder.add_conditional_edges(
        "retrieval_evaluator",
        route_retrieval_evaluation,
        {
            "context_builder": "context_builder",
            "query_rewriter": "query_rewriter",
            "insufficient_context": "insufficient_context",
        },
    )

    # Context -> Generation -> Validation -> END
    builder.add_edge("context_builder", "answer_generator")
    builder.add_edge("answer_generator", "citation_validator")
    builder.add_edge("citation_validator", END)
    builder.add_edge("insufficient_context", END)

    compiled_graph = builder.compile()
    return compiled_graph


# Global compiled instance
_rag_graph = None


def get_rag_graph():
    global _rag_graph
    if _rag_graph is None:
        _rag_graph = build_rag_graph()
    return _rag_graph
