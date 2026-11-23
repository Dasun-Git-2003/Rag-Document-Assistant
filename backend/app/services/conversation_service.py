import os
import json
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.models.chat import Conversation, Message, Citation

class ConversationService:
    _instance: Optional["ConversationService"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ConversationService, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        self.storage_path = os.path.join(settings.METADATA_DIRECTORY, "conversations.json")
        self._conversations: Dict[str, Conversation] = {}
        self._load()

    def _load(self):
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for cid, cdata in data.items():
                        self._conversations[cid] = Conversation(**cdata)
                logger.info(f"Loaded {len(self._conversations)} conversations from storage.")
            except Exception as e:
                logger.error(f"Failed to load conversations: {e}")
                self._conversations = {}

    def _save(self):
        try:
            os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
            serializable = {
                cid: c.model_dump() for cid, c in self._conversations.items()
            }
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump(serializable, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save conversations: {e}")

    def create_conversation(self, collection_id: str, title: Optional[str] = None) -> Conversation:
        cid = str(uuid.uuid4())
        conv = Conversation(
            id=cid,
            title=title or "New Document Query",
            collection_id=collection_id,
            created_at=datetime.utcnow().isoformat(),
            updated_at=datetime.utcnow().isoformat(),
            messages=[]
        )
        self._conversations[cid] = conv
        self._save()
        return conv

    def get_conversation(self, conversation_id: str) -> Optional[Conversation]:
        return self._conversations.get(conversation_id)

    def list_conversations(self, collection_id: Optional[str] = None) -> List[Conversation]:
        convs = list(self._conversations.values())
        if collection_id:
            convs = [c for c in convs if c.collection_id == collection_id]
        # Sort by updated_at descending
        convs.sort(key=lambda x: x.updated_at, reverse=True)
        return convs

    def delete_conversation(self, conversation_id: str) -> bool:
        if conversation_id in self._conversations:
            del self._conversations[conversation_id]
            self._save()
            return True
        return False

    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        citations: Optional[List[Citation]] = None,
        retrieved_sources: Optional[List[Dict[str, Any]]] = None,
        confidence_info: Optional[Dict[str, Any]] = None
    ) -> Message:
        conv = self.get_conversation(conversation_id)
        if not conv:
            conv = self.create_conversation(collection_id="default")
            conversation_id = conv.id

        mid = str(uuid.uuid4())
        msg = Message(
            id=mid,
            role=role,
            content=content,
            timestamp=datetime.utcnow().isoformat(),
            citations=citations or [],
            retrieved_sources=retrieved_sources or [],
            confidence_info=confidence_info or {}
        )
        conv.messages.append(msg)
        conv.updated_at = datetime.utcnow().isoformat()

        # Update title if it's the first user message
        if role == "user" and len(conv.messages) <= 2:
            snippet = content.strip().split("\n")[0][:40]
            conv.title = snippet + ("..." if len(snippet) >= 40 else "")

        self._save()
        return msg

    def get_recent_history(self, conversation_id: str, max_turns: Optional[int] = None) -> List[Dict[str, str]]:
        """Return sliding window of recent messages formatted for context."""
        conv = self.get_conversation(conversation_id)
        if not conv or not conv.messages:
            return []

        turns = max_turns or settings.MAX_HISTORY_TURNS
        # each turn has user + assistant, so count up to turns * 2
        history_msgs = conv.messages[-(turns * 2):]
        return [{"role": m.role, "content": m.content} for m in history_msgs]

def get_conversation_service() -> ConversationService:
    return ConversationService()
