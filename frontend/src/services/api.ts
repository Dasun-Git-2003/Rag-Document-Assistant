import axios from 'axios';
import type {
  DocumentItem,
  CollectionItem,
  ConversationSummary,
  ConversationDetail,
  HealthStatus,
  SystemStats,
  RetrievalConfig,
  CitationItem,
  RetrievedSource
} from '../types';

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000/api';

const apiClient = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const api = {
  // System
  async getHealth(): Promise<HealthStatus> {
    const res = await apiClient.get<HealthStatus>('/health');
    return res.data;
  },

  async getStats(): Promise<SystemStats> {
    const res = await apiClient.get<SystemStats>('/stats');
    return res.data;
  },

  // Collections
  async getCollections(): Promise<CollectionItem[]> {
    const res = await apiClient.get<{ collections: CollectionItem[] }>('/collections');
    return res.data.collections;
  },

  async createCollection(name: string, description?: string): Promise<CollectionItem> {
    const res = await apiClient.post<CollectionItem>('/collections', { name, description });
    return res.data;
  },

  async deleteCollection(collectionId: string): Promise<void> {
    await apiClient.delete(`/collections/${collectionId}`);
  },

  // Documents
  async getDocuments(collectionId?: string): Promise<DocumentItem[]> {
    const params = collectionId ? { collection_id: collectionId } : {};
    const res = await apiClient.get<{ documents: DocumentItem[] }>('/documents', { params });
    return res.data.documents;
  },

  async uploadDocument(
    file: File,
    collectionId: string = 'default',
    onProgress?: (percent: number) => void
  ): Promise<DocumentItem> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('collection_id', collectionId);

    const res = await apiClient.post<{ document: DocumentItem }>('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        if (progressEvent.total && onProgress) {
          const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          onProgress(percent);
        }
      },
    });
    return res.data.document;
  },

  async deleteDocument(documentId: string): Promise<void> {
    await apiClient.delete(`/documents/${documentId}`);
  },

  // Conversations
  async getConversations(collectionId?: string): Promise<ConversationSummary[]> {
    const params = collectionId ? { collection_id: collectionId } : {};
    const res = await apiClient.get<{ conversations: ConversationSummary[] }>('/conversations', { params });
    return res.data.conversations;
  },

  async getConversation(conversationId: string): Promise<ConversationDetail> {
    const res = await apiClient.get<ConversationDetail>(`/conversations/${conversationId}`);
    return res.data;
  },

  async deleteConversation(conversationId: string): Promise<void> {
    await apiClient.delete(`/conversations/${conversationId}`);
  },

  // Chat Streaming via SSE
  streamChat(
    message: string,
    collectionId: string,
    conversationId: string | null,
    config: RetrievalConfig,
    onToken: (token: string) => void,
    onEnd: (data: { conversation_id: string; citations: CitationItem[]; sources: RetrievedSource[] }) => void,
    onError: (error: Error) => void
  ): () => void {
    const controller = new AbortController();

    const payload = {
      message,
      collection_id: collectionId,
      conversation_id: conversationId,
      top_k: config.top_k,
      enable_hybrid: config.enable_hybrid,
      enable_reranking: config.enable_reranking,
      use_agent_workflow: config.use_agent_workflow,
    };

    fetch(`${API_BASE}/chat/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
      signal: controller.signal,
    })
      .then(async (response) => {
        if (!response.ok) {
          throw new Error(`Chat error: ${response.status} ${response.statusText}`);
        }
        if (!response.body) {
          throw new Error('ReadableStream not supported.');
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() || '';

          for (const line of lines) {
            const trimmed = line.trim();
            if (trimmed.startsWith('data: ')) {
              try {
                const eventData = JSON.parse(trimmed.slice(6));
                if (eventData.type === 'token') {
                  onToken(eventData.content);
                } else if (eventData.type === 'end') {
                  onEnd(eventData);
                }
              } catch (e) {
                console.error('Error parsing SSE event:', e);
              }
            }
          }
        }
      })
      .catch((err) => {
        if (err.name !== 'AbortError') {
          onError(err);
        }
      });

    return () => controller.abort();
  },
};
