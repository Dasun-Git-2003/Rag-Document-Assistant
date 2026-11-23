import React from 'react';
import { X, Layers, FileText, Database, Cpu, MessageSquare } from 'lucide-react';
import type { SystemStats } from '../types';

interface StatsModalProps {
  stats: SystemStats | null;
  onClose: () => void;
}

export const StatsModal: React.FC<StatsModalProps> = ({ stats, onClose }) => {
  if (!stats) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm animate-fade-in">
      <div className="bg-navy-900 border border-navy-700/80 rounded-xl max-w-lg w-full p-6 shadow-2xl relative text-gray-200">
        <button
          onClick={onClose}
          className="absolute top-4 right-4 text-gray-400 hover:text-white p-1 rounded-md hover:bg-navy-800 transition-colors"
        >
          <X className="w-5 h-5" />
        </button>

        <div className="flex items-center gap-2 mb-5">
          <div className="p-2 rounded-lg bg-brand-600/20 text-brand-400 border border-brand-500/30">
            <Cpu className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-white">System & Architecture Metrics</h3>
            <p className="text-xs text-gray-400">IntelliDocs RAG Pipeline Diagnostics</p>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-3 mb-6">
          <div className="bg-navy-950/70 border border-navy-800 p-3.5 rounded-lg flex items-center gap-3">
            <FileText className="w-6 h-6 text-brand-400" />
            <div>
              <p className="text-xs text-gray-400">Total Documents</p>
              <p className="text-xl font-bold text-white">{stats.total_documents}</p>
            </div>
          </div>

          <div className="bg-navy-950/70 border border-navy-800 p-3.5 rounded-lg flex items-center gap-3">
            <Layers className="w-6 h-6 text-purple-400" />
            <div>
              <p className="text-xs text-gray-400">Total Chunks Indexed</p>
              <p className="text-xl font-bold text-white">{stats.total_chunks}</p>
            </div>
          </div>

          <div className="bg-navy-950/70 border border-navy-800 p-3.5 rounded-lg flex items-center gap-3">
            <Database className="w-6 h-6 text-indigo-400" />
            <div>
              <p className="text-xs text-gray-400">Collections</p>
              <p className="text-xl font-bold text-white">{stats.total_collections}</p>
            </div>
          </div>

          <div className="bg-navy-950/70 border border-navy-800 p-3.5 rounded-lg flex items-center gap-3">
            <MessageSquare className="w-6 h-6 text-emerald-400" />
            <div>
              <p className="text-xs text-gray-400">Conversations</p>
              <p className="text-xl font-bold text-white">{stats.total_conversations}</p>
            </div>
          </div>
        </div>

        {/* Detailed specs */}
        <div className="space-y-2.5 text-xs bg-navy-950/50 p-4 rounded-lg border border-navy-800">
          <div className="flex justify-between py-1 border-b border-navy-800/80">
            <span className="text-gray-400">Embedding Model:</span>
            <span className="font-mono text-brand-300 font-medium">{stats.embedding_model}</span>
          </div>
          <div className="flex justify-between py-1 border-b border-navy-800/80">
            <span className="text-gray-400">Embedding Dimensionality:</span>
            <span className="font-mono text-gray-200 font-semibold">{stats.embedding_dimension} dimensions</span>
          </div>
          <div className="flex justify-between py-1 border-b border-navy-800/80">
            <span className="text-gray-400">Re-ranker Model:</span>
            <span className="font-mono text-purple-300">{stats.reranker_model}</span>
          </div>
          <div className="flex justify-between py-1 border-b border-navy-800/80">
            <span className="text-gray-400">Vector Storage Engine:</span>
            <span className="text-gray-200 font-medium">ChromaDB (HNSW Cosine Space)</span>
          </div>
          <div className="flex justify-between py-1">
            <span className="text-gray-400">Disk Storage Used:</span>
            <span className="text-gray-200 font-medium">{stats.upload_storage_mb} MB</span>
          </div>
        </div>

        <div className="mt-5 flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-2 bg-navy-800 hover:bg-navy-700 text-sm font-medium rounded-lg text-gray-200 transition-colors"
          >
            Close Diagnostics
          </button>
        </div>
      </div>
    </div>
  );
};
