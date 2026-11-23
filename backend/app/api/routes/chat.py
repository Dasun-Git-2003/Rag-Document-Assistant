from typing import Optional
from fastapi import APIRouter, HTTPException, status
from sse_starlette.sse import EventSourceResponse
from backend.app.schemas.chat import (
    ChatRequest, ChatResponse, ConversationDetailResponse,
    ConversationListResponse, ConversationSummaryResponse, MessageSchema,
    CitationSchema, RetrievedSourceSchema
)
from backend.app.services.rag_service import get_rag_service
from backend.app.services.conversation_service import get_conversation_service
from backend.app.agents.graph import get_rag_graph
from backend.app.core.logging import logger

router = APIRouter(tags=["Chat & Conversations"])


@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(payload: ChatRequest):
    """Ask a question grounded in uploaded documents with verifiable citations."""
    rag_service = get_rag_service()

    if payload.use_agent_workflow:
        logger.info(f"Executing chat with LangGraph Agent workflow: '{payload.message}'")
        conv_service = get_conversation_service()
        conv_id = payload.conversation_id
        if not conv_id:
            conv = conv_service.create_conversation(collection_id=payload.collection_id)
            conv_id = conv.id

        history = conv_service.get_recent_history(conv_id)

        initial_state = {
            "question": payload.message,
            "collection_id": payload.collection_id,
            "conversation_history": history,
            "rewritten_query": "",
            "question_category": "",
            "retrieved_chunks": [],
            "evaluation_score": 0.0,
            "is_relevant": False,
            "retry_count": 0,
            "max_retries": 2,
            "context_text": "",
            "available_citations": [],
            "answer": "",
            "citations": [],
            "error": None
        }

        graph = get_rag_graph()
        final_state = graph.invoke(initial_state)

        # Convert citations & sources
        citations = [CitationSchema(**c) for c in final_state.get("citations", [])]
        retrieved_sources = [
            RetrievedSourceSchema(
                chunk_id=c.get(
                    "chunk_id", ""), document_id=c.get(
                    "metadata", {}).get(
                    "document_id", ""), document_name=c.get(
                        "metadata", {}).get(
                            "document_name", ""), page_number=c.get(
                                "metadata", {}).get("page_number") if c.get(
                                    "metadata", {}).get(
                                        "page_number", -1) > 0 else None, section_title=c.get(
                                            "metadata", {}).get("section_title") or None, content=c.get(
                                                "content", ""), score=c.get(
                                                    "score", 0.0), retrieval_method=c.get(
                                                        "retrieval_method", "dense")) for c in final_state.get(
                                                            "retrieved_chunks", [])]

        # Record in conversation
        answer = final_state.get("answer", "")
        conv_service.add_message(conv_id, "user", payload.message)
        conv_service.add_message(
            conv_id, "assistant", answer,
            citations=[c.model_dump() for c in citations],
            retrieved_sources=[s.model_dump() for s in retrieved_sources]
        )

        return ChatResponse(
            answer=answer,
            conversation_id=conv_id,
            citations=citations,
            retrieved_sources=retrieved_sources,
            relevance_info={
                "retries": final_state.get("retry_count", 0),
                "evaluation_score": final_state.get("evaluation_score", 0.0),
                "rewritten_query": final_state.get("rewritten_query", payload.message)
            },
            used_workflow="langgraph_agent"
        )

    # Standard fast RAG
    return rag_service.generate_answer(payload)


@router.post("/chat/stream")
async def chat_stream_endpoint(payload: ChatRequest):
    """Stream answer generation token-by-token using Server-Sent Events (SSE)."""
    rag_service = get_rag_service()
    return EventSourceResponse(rag_service.generate_answer_stream(payload))


@router.get("/conversations", response_model=ConversationListResponse)
def list_conversations(collection_id: Optional[str] = None):
    """List conversation threads."""
    conv_service = get_conversation_service()
    convs = conv_service.list_conversations(collection_id=collection_id)
    summaries = [
        ConversationSummaryResponse(
            id=c.id,
            title=c.title,
            collection_id=c.collection_id,
            created_at=c.created_at,
            updated_at=c.updated_at,
            message_count=len(c.messages)
        )
        for c in convs
    ]
    return ConversationListResponse(conversations=summaries, total=len(summaries))


@router.get("/conversations/{conversation_id}", response_model=ConversationDetailResponse)
def get_conversation(conversation_id: str):
    """Retrieve full message history for a conversation."""
    conv_service = get_conversation_service()
    conv = conv_service.get_conversation(conversation_id)
    if not conv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation '{conversation_id}' not found."
        )

    messages = [
        MessageSchema(
            id=m.id,
            role=m.role,
            content=m.content,
            timestamp=m.timestamp,
            citations=[CitationSchema(**c.model_dump() if hasattr(c, "model_dump") else c) for c in m.citations],
            retrieved_sources=[
                RetrievedSourceSchema(**s.model_dump() if hasattr(s, "model_dump") else s)
                for s in m.retrieved_sources
            ]
        )
        for m in conv.messages
    ]

    return ConversationDetailResponse(
        id=conv.id,
        title=conv.title,
        collection_id=conv.collection_id,
        created_at=conv.created_at,
        updated_at=conv.updated_at,
        messages=messages
    )


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_200_OK)
def delete_conversation(conversation_id: str):
    """Delete a conversation thread."""
    conv_service = get_conversation_service()
    deleted = conv_service.delete_conversation(conversation_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation '{conversation_id}' not found."
        )
    return {"message": f"Conversation '{conversation_id}' deleted."}
