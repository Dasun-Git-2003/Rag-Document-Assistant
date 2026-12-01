import React, { useState, useEffect, useRef } from 'react';
import { Navbar } from './components/Navbar';
import { Sidebar } from './components/Sidebar';
import { ChatContainer } from './components/ChatContainer';
import { ChatInput } from './components/ChatInput';
import { CitationDrawer } from './components/CitationDrawer';
import { StatsModal } from './components/StatsModal';
import { NewCollectionModal } from './components/NewCollectionModal';
import { api } from './services/api';
import type {
  CollectionItem,
  DocumentItem,
  ConversationSummary,
  MessageItem,
  HealthStatus,
  SystemStats,
  RetrievalConfig,
  CitationItem,
  RetrievedSource
} from './types';

export const App: React.FC = () => {
  // System State
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [stats, setStats] = useState<SystemStats | null>(null);
  const [statsModalOpen, setStatsModalOpen] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  // Collections & Documents
  const [collections, setCollections] = useState<CollectionItem[]>([]);
  const [activeCollectionId, setActiveCollectionId] = useState<string>('default');
  const [newCollectionModalOpen, setNewCollectionModalOpen] = useState(false);
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);

  // Conversations & Chat
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<MessageItem[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const stopStreamRef = useRef<(() => void) | null>(null);

  // Citation Inspector Drawer
  const [activeCitation, setActiveCitation] = useState<CitationItem | null>(null);
  const [activeSource, setActiveSource] = useState<RetrievedSource | null>(null);

  // RAG Pipeline Controls
  const [config, setConfig] = useState<RetrievalConfig>({
    top_k: 5,
    enable_hybrid: true,
    enable_reranking: false,
    use_agent_workflow: false,
  });

  // Initial Data Fetch
  useEffect(() => {
    loadHealth();
    loadCollections();
    loadStats();
  }, []);

  // When active collection changes, refresh documents & conversations
  useEffect(() => {
    if (activeCollectionId) {
      loadDocuments(activeCollectionId);
      loadConversations(activeCollectionId);
    }
  }, [activeCollectionId]);

  // When active conversation changes, load messages
  useEffect(() => {
    if (activeConversationId) {
      loadConversationMessages(activeConversationId);
    } else {
      setMessages([]);
    }
  }, [activeConversationId]);

  // API loaders
  const loadHealth = async () => {
    try {
      const data = await api.getHealth();
      setHealth(data);
    } catch {
      console.warn('Backend offline or starting up...');
    }
  };

  const loadStats = async () => {
    try {
      const data = await api.getStats();
      setStats(data);
    } catch (e) {
      console.error('Error fetching stats:', e);
    }
  };

  const loadCollections = async () => {
    try {
      const cols = await api.getCollections();
      setCollections(cols);
      if (cols.length > 0 && !cols.some((c) => c.id === activeCollectionId)) {
        setActiveCollectionId(cols[0].id);
      }
    } catch (e) {
      console.error('Error fetching collections:', e);
    }
  };

  const loadDocuments = async (colId: string) => {
    try {
      const docs = await api.getDocuments(colId);
      setDocuments(docs);
    } catch (e) {
      console.error('Error fetching documents:', e);
    }
  };

  const loadConversations = async (colId: string) => {
    try {
      const convs = await api.getConversations(colId);
      setConversations(convs);
    } catch (e) {
      console.error('Error fetching conversations:', e);
    }
  };

  const loadConversationMessages = async (convId: string) => {
    try {
      const detail = await api.getConversation(convId);
      setMessages(detail.messages);
    } catch (e) {
      console.error('Error fetching conversation messages:', e);
    }
  };

  // Document actions
  const handleUploadFile = async (file: File) => {
    setUploading(true);
    setUploadProgress(0);
    try {
      await api.uploadDocument(file, activeCollectionId, (percent) => {
        setUploadProgress(percent);
      });
      await loadDocuments(activeCollectionId);
      await loadCollections();
      await loadStats();
    } catch (e: any) {
      alert(e?.response?.data?.detail || e.message || 'File upload failed');
    } finally {
      setUploading(false);
      setUploadProgress(0);
    }
  };

  const handleDeleteDocument = async (docId: string) => {
    try {
      await api.deleteDocument(docId);
      await loadDocuments(activeCollectionId);
      await loadCollections();
      await loadStats();
    } catch (e: any) {
      alert(e?.response?.data?.detail || e.message || 'Failed to delete document');
    }
  };

  // Collection actions
  const handleCreateCollection = async (name: string, description: string) => {
    const col = await api.createCollection(name, description);
    await loadCollections();
    setActiveCollectionId(col.id);
  };

  const handleDeleteCollection = async (colId: string) => {
    try {
      await api.deleteCollection(colId);
      await loadCollections();
      setActiveCollectionId('default');
    } catch (e: any) {
      alert(e?.response?.data?.detail || e.message || 'Cannot delete collection');
    }
  };

  // Chat Actions
  const handleNewConversation = () => {
    setActiveConversationId(null);
    setMessages([]);
    setActiveCitation(null);
    setActiveSource(null);
  };

  const handleDeleteConversation = async (convId: string) => {
    try {
      await api.deleteConversation(convId);
      if (activeConversationId === convId) {
        handleNewConversation();
      }
      await loadConversations(activeCollectionId);
      await loadStats();
    } catch (e: any) {
      alert(e?.response?.data?.detail || e.message || 'Failed to delete conversation');
    }
  };

  const handleSendMessage = (text: string) => {
    if (isStreaming) return;

    // 1. Add user message optimistically
    const userMsg: MessageItem = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: text,
      timestamp: new Date().toISOString(),
    };

    const assistantMsgPlaceholder: MessageItem = {
      id: `ast-${Date.now()}`,
      role: 'assistant',
      content: '',
      timestamp: new Date().toISOString(),
      isStreaming: true,
    };

    setMessages((prev) => [...prev, userMsg, assistantMsgPlaceholder]);
    setIsStreaming(true);

    let accumulatedContent = '';

    const stopFn = api.streamChat(
      text,
      activeCollectionId,
      activeConversationId,
      config,
      (token) => {
        accumulatedContent += token;
        setMessages((prev) =>
          prev.map((m) =>
            m.id === assistantMsgPlaceholder.id
              ? { ...m, content: accumulatedContent }
              : m
          )
        );
      },
      (endData) => {
        setIsStreaming(false);
        stopStreamRef.current = null;
        if (!activeConversationId) {
          setActiveConversationId(endData.conversation_id);
        }
        setMessages((prev) =>
          prev.map((m) =>
            m.id === assistantMsgPlaceholder.id
              ? {
                  ...m,
                  content: accumulatedContent,
                  citations: endData.citations,
                  retrieved_sources: endData.sources,
                  isStreaming: false,
                }
              : m
          )
        );
        loadConversations(activeCollectionId);
        loadStats();
      },
      (err) => {
        console.error('Streaming error:', err);
        setIsStreaming(false);
        stopStreamRef.current = null;
        setMessages((prev) =>
          prev.map((m) =>
            m.id === assistantMsgPlaceholder.id
              ? {
                  ...m,
                  content: `An error occurred: ${err.message}`,
                  isStreaming: false,
                }
              : m
          )
        );
      }
    );

    stopStreamRef.current = stopFn;
  };

  const handleStopStreaming = () => {
    if (stopStreamRef.current) {
      stopStreamRef.current();
      stopStreamRef.current = null;
    }
    setIsStreaming(false);
  };

  const handleSelectCitation = (citation: CitationItem) => {
    setActiveCitation(citation);
    const lastAssistantMsg = [...messages].reverse().find((m) => m.role === 'assistant');
    const matchingSource = lastAssistantMsg?.retrieved_sources?.find(
      (s) => s.chunk_id === citation.chunk_id
    );
    setActiveSource(matchingSource || null);
  };

  const activeColObj = collections.find((c) => c.id === activeCollectionId) || null;

  return (
    <div className="notebook-app flex flex-col h-screen w-screen bg-navy-950 text-gray-100 overflow-hidden font-sans">
      <Navbar
        health={health}
        activeCollection={activeColObj}
        onOpenStats={() => setStatsModalOpen(true)}
        onToggleSidebar={() => setSidebarOpen((open) => !open)}
      />

      <div className="flex flex-1 overflow-hidden relative">
        <button
          type="button"
          className={`notebook-sidebar-backdrop${sidebarOpen ? ' is-open' : ''}`}
          onClick={() => setSidebarOpen(false)}
          aria-label="Close navigation"
          tabIndex={sidebarOpen ? 0 : -1}
        />
        <Sidebar
          className={sidebarOpen ? 'is-open' : ''}
          collections={collections}
          activeCollectionId={activeCollectionId}
          onSelectCollection={(id) => setActiveCollectionId(id)}
          onOpenNewCollectionModal={() => setNewCollectionModalOpen(true)}
          onDeleteCollection={handleDeleteCollection}
          documents={documents}
          onUploadFile={handleUploadFile}
          uploading={uploading}
          uploadProgress={uploadProgress}
          onDeleteDocument={handleDeleteDocument}
          conversations={conversations}
          activeConversationId={activeConversationId}
          onSelectConversation={(id) => setActiveConversationId(id)}
          onNewConversation={handleNewConversation}
          onDeleteConversation={handleDeleteConversation}
        />

        <main className="notebook-main flex-1 flex flex-col min-w-0 bg-navy-950">
          <ChatContainer
            messages={messages}
            isStreaming={isStreaming}
            config={config}
            onUpdateConfig={(newConf) => setConfig((prev) => ({ ...prev, ...newConf }))}
            onSelectCitation={handleSelectCitation}
            onSelectSource={(s) => {
              setActiveSource(s);
              setActiveCitation(null);
            }}
            onPromptClick={(prompt) => handleSendMessage(prompt)}
            hasDocuments={documents.length > 0}
          />

          <ChatInput
            onSendMessage={handleSendMessage}
            isStreaming={isStreaming}
            onStopStreaming={handleStopStreaming}
            disabled={documents.length === 0}
          />
        </main>

        <CitationDrawer
          citation={activeCitation}
          source={activeSource}
          onClose={() => {
            setActiveCitation(null);
            setActiveSource(null);
          }}
        />
      </div>

      {statsModalOpen && (
        <StatsModal
          stats={stats}
          onClose={() => setStatsModalOpen(false)}
        />
      )}

      <NewCollectionModal
        isOpen={newCollectionModalOpen}
        onClose={() => setNewCollectionModalOpen(false)}
        onCreate={handleCreateCollection}
      />
    </div>
  );
};

export default App;
