export interface DocumentItem {
  id: string;
  filename: string;
  original_filename: string;
  file_type: string;
  file_size_bytes: number;
  collection_id: string;
  upload_timestamp: string;
  total_pages?: number | null;
  total_chunks: number;
  status: string;
  error_message?: string | null;
}

export interface CollectionItem {
  id: string;
  name: string;
  description?: string;
  created_at: string;
  document_count: number;
  chunk_count: number;
}

export interface CitationItem {
  citation_id: number;
  document_id: string;
  document_name: string;
  page_number?: number | null;
  section_title?: string | null;
  chunk_id: string;
  snippet: string;
  relevance_score?: number | null;
}

export interface RetrievedSource {
  chunk_id: string;
  document_id: string;
  document_name: string;
  page_number?: number | null;
  section_title?: string | null;
  content: string;
  score: number;
  retrieval_method: string;
}

export interface MessageItem {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: string;
  citations?: CitationItem[];
  retrieved_sources?: RetrievedSource[];
  isStreaming?: boolean;
}

export interface ConversationSummary {
  id: string;
  title: string;
  collection_id: string;
  created_at: string;
  updated_at: string;
  message_count: number;
}

export interface ConversationDetail {
  id: string;
  title: string;
  collection_id: string;
  created_at: string;
  updated_at: string;
  messages: MessageItem[];
}

export interface HealthStatus {
  status: string;
  version: string;
  gemini_configured: boolean;
  embedding_model: string;
  embedding_dimension: number;
  chromadb_status: string;
  total_collections: number;
  total_documents: number;
}

export interface SystemStats {
  total_documents: number;
  total_chunks: number;
  total_collections: number;
  total_conversations: number;
  embedding_model: string;
  embedding_dimension: number;
  reranker_model: string;
  upload_storage_mb: number;
}

export interface RetrievalConfig {
  top_k: number;
  enable_hybrid: boolean;
  enable_reranking: boolean;
  use_agent_workflow: boolean;
}
