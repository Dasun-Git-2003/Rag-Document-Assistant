import React, { useState, useRef } from 'react';
import {
  Folder,
  Plus,
  UploadCloud,
  FileText,
  Trash2,
  MessageSquare,
  ChevronDown,
  Layers
} from 'lucide-react';
import type { CollectionItem, DocumentItem, ConversationSummary } from '../types';

interface SidebarProps {
  collections: CollectionItem[];
  activeCollectionId: string;
  onSelectCollection: (id: string) => void;
  onOpenNewCollectionModal: () => void;
  onDeleteCollection: (id: string) => void;
  documents: DocumentItem[];
  onUploadFile: (file: File) => Promise<void>;
  uploading: boolean;
  uploadProgress: number;
  onDeleteDocument: (id: string) => void;
  conversations: ConversationSummary[];
  activeConversationId: string | null;
  onSelectConversation: (id: string) => void;
  onNewConversation: () => void;
  onDeleteConversation: (id: string) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  collections,
  activeCollectionId,
  onSelectCollection,
  onOpenNewCollectionModal,
  onDeleteCollection,
  documents,
  onUploadFile,
  uploading,
  uploadProgress,
  onDeleteDocument,
  conversations,
  activeConversationId,
  onSelectConversation,
  onNewConversation,
  onDeleteConversation,
}) => {
  const [activeTab, setActiveTab] = useState<'documents' | 'conversations'>('documents');
  const [dragActive, setDragActive] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      onUploadFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      onUploadFile(e.target.files[0]);
      e.target.value = '';
    }
  };

  return (
    <aside className="w-80 h-[calc(100vh-3.5rem)] bg-navy-900 border-r border-navy-800 flex flex-col flex-shrink-0 select-none">
      {/* 1. Collection Selector */}
      <div className="p-3.5 border-b border-navy-800 bg-navy-950/40">
        <div className="flex items-center justify-between mb-1.5">
          <label className="text-[11px] font-semibold text-gray-400 uppercase tracking-wider flex items-center gap-1">
            <Folder className="w-3.5 h-3.5 text-brand-400" />
            Collection
          </label>
          <div className="flex items-center gap-2">
            {activeCollectionId !== 'default' && (
              <button
                onClick={() => {
                  if (confirm('Delete this collection and all its documents?')) {
                    onDeleteCollection(activeCollectionId);
                  }
                }}
                className="text-[11px] text-red-400 hover:text-red-300 font-medium transition-colors"
                title="Delete Collection"
              >
                Delete
              </button>
            )}
            <button
              onClick={onOpenNewCollectionModal}
              className="text-xs text-brand-400 hover:text-brand-300 flex items-center gap-0.5 font-medium transition-colors"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>New</span>
            </button>
          </div>
        </div>

        <div className="relative">
          <select
            value={activeCollectionId}
            onChange={(e) => onSelectCollection(e.target.value)}
            className="w-full text-xs font-medium bg-navy-950 border border-navy-700/80 hover:border-navy-600 rounded-lg px-2.5 py-2 text-white appearance-none cursor-pointer focus:outline-none focus:border-brand-500 transition-colors pr-8"
          >
            {collections.map((c) => (
              <option key={c.id} value={c.id} className="bg-navy-900 text-white">
                {c.name} ({c.document_count} docs)
              </option>
            ))}
          </select>
          <ChevronDown className="w-3.5 h-3.5 text-gray-400 absolute right-2.5 top-2.5 pointer-events-none" />
        </div>
      </div>

      {/* 2. Tabs: Documents vs Conversations */}
      <div className="flex border-b border-navy-800 bg-navy-950/30 text-xs">
        <button
          onClick={() => setActiveTab('documents')}
          className={`flex-1 py-2.5 font-medium flex items-center justify-center gap-1.5 transition-colors border-b-2 ${
            activeTab === 'documents'
              ? 'text-brand-400 border-brand-500 bg-navy-900/50'
              : 'text-gray-400 border-transparent hover:text-gray-200'
          }`}
        >
          <FileText className="w-3.5 h-3.5" />
          <span>Documents ({documents.length})</span>
        </button>

        <button
          onClick={() => setActiveTab('conversations')}
          className={`flex-1 py-2.5 font-medium flex items-center justify-center gap-1.5 transition-colors border-b-2 ${
            activeTab === 'conversations'
              ? 'text-brand-400 border-brand-500 bg-navy-900/50'
              : 'text-gray-400 border-transparent hover:text-gray-200'
          }`}
        >
          <MessageSquare className="w-3.5 h-3.5" />
          <span>Chats ({conversations.length})</span>
        </button>
      </div>

      {/* 3. Tab Content */}
      <div className="flex-1 overflow-y-auto p-3 space-y-3">
        {activeTab === 'documents' ? (
          <>
            {/* Drag & Drop Upload Zone */}
            <div
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
              onClick={() => fileInputRef.current?.click()}
              className={`border-2 border-dashed rounded-xl p-4 text-center cursor-pointer transition-all ${
                dragActive
                  ? 'border-brand-500 bg-brand-500/10'
                  : 'border-navy-700/80 hover:border-brand-500/50 bg-navy-950/30'
              } ${uploading ? 'pointer-events-none opacity-80' : ''}`}
            >
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,.docx"
                onChange={handleFileInputChange}
                className="hidden"
              />
              <UploadCloud className="w-6 h-6 text-brand-400 mx-auto mb-1.5" />
              <p className="text-xs font-semibold text-gray-200">
                {uploading ? 'Processing Document...' : 'Upload PDF or DOCX'}
              </p>
              <p className="text-[10px] text-gray-500 mt-0.5">
                Drag and drop or click to browse (Max 25MB)
              </p>

              {uploading && (
                <div className="mt-3">
                  <div className="w-full bg-navy-800 rounded-full h-1.5 overflow-hidden">
                    <div
                      className="bg-brand-500 h-1.5 rounded-full transition-all duration-300"
                      style={{ width: `${uploadProgress}%` }}
                    />
                  </div>
                  <span className="text-[10px] text-brand-300 mt-1 block">
                    Extracting, chunking & embedding...
                  </span>
                </div>
              )}
            </div>

            {/* Ingested Documents List */}
            <div className="space-y-2 mt-3">
              {documents.length === 0 ? (
                <div className="text-center py-8 text-gray-500 text-xs">
                  <FileText className="w-8 h-8 mx-auto mb-2 opacity-30" />
                  No documents in this collection.
                  <br />
                  Upload a PDF or Word document to begin.
                </div>
              ) : (
                documents.map((doc) => (
                  <div
                    key={doc.id}
                    className="p-2.5 rounded-lg bg-navy-950/60 border border-navy-800/80 hover:border-navy-700 transition-colors group relative"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex items-start gap-2 min-w-0">
                        <span
                          className={`px-1.5 py-0.5 rounded text-[9px] font-bold uppercase mt-0.5 ${
                            doc.file_type === 'pdf'
                              ? 'bg-red-500/20 text-red-300 border border-red-500/30'
                              : 'bg-blue-500/20 text-blue-300 border border-blue-500/30'
                          }`}
                        >
                          {doc.file_type}
                        </span>
                        <div className="min-w-0">
                          <p
                            className="text-xs font-medium text-gray-200 truncate"
                            title={doc.original_filename}
                          >
                            {doc.original_filename}
                          </p>
                          <div className="flex items-center gap-2 mt-1 text-[10px] text-gray-400">
                            <span>{formatFileSize(doc.file_size_bytes)}</span>
                            <span>•</span>
                            <span className="flex items-center gap-0.5 text-brand-400">
                              <Layers className="w-2.5 h-2.5" />
                              {doc.total_chunks} chunks
                            </span>
                          </div>
                        </div>
                      </div>

                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          if (confirm(`Delete '${doc.original_filename}' and all its vector embeddings?`)) {
                            onDeleteDocument(doc.id);
                          }
                        }}
                        className="opacity-0 group-hover:opacity-100 p-1 text-gray-400 hover:text-red-400 rounded transition-opacity"
                        title="Delete Document"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>
                ))
              )}
            </div>
          </>
        ) : (
          /* Conversations List */
          <div className="space-y-2">
            <button
              onClick={onNewConversation}
              className="w-full py-2 px-3 rounded-lg bg-brand-600 hover:bg-brand-500 text-white text-xs font-medium flex items-center justify-center gap-1.5 transition-colors shadow-sm shadow-brand-600/30"
            >
              <Plus className="w-4 h-4" />
              <span>New Conversation</span>
            </button>

            <div className="space-y-1.5 mt-2">
              {conversations.length === 0 ? (
                <div className="text-center py-8 text-gray-500 text-xs">
                  <MessageSquare className="w-8 h-8 mx-auto mb-2 opacity-30" />
                  No conversations yet.
                  <br />
                  Ask a question to start.
                </div>
              ) : (
                conversations.map((conv) => (
                  <div
                    key={conv.id}
                    onClick={() => onSelectConversation(conv.id)}
                    className={`p-2.5 rounded-lg border text-xs cursor-pointer flex items-center justify-between group transition-colors ${
                      activeConversationId === conv.id
                        ? 'bg-navy-800 border-brand-500/50 text-white'
                        : 'bg-navy-950/50 border-navy-800/80 text-gray-400 hover:text-gray-200 hover:bg-navy-800/60'
                    }`}
                  >
                    <div className="flex items-center gap-2 min-w-0">
                      <MessageSquare className="w-3.5 h-3.5 flex-shrink-0 text-brand-400" />
                      <span className="truncate font-medium">{conv.title}</span>
                    </div>

                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        onDeleteConversation(conv.id);
                      }}
                      className="opacity-0 group-hover:opacity-100 p-1 hover:text-red-400 rounded transition-opacity"
                      title="Delete Conversation"
                    >
                      <Trash2 className="w-3 h-3" />
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>
        )}
      </div>
    </aside>
  );
};
