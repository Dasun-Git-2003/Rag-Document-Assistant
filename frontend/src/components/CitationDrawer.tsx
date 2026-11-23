import React from 'react';
import { X, BookOpen, FileText, CheckCircle2, Award } from 'lucide-react';
import type { CitationItem, RetrievedSource } from '../types';

interface CitationDrawerProps {
  citation: CitationItem | null;
  source: RetrievedSource | null;
  onClose: () => void;
}

export const CitationDrawer: React.FC<CitationDrawerProps> = ({
  citation,
  source,
  onClose,
}) => {
  if (!citation && !source) return null;

  const docName = citation?.document_name || source?.document_name || 'Document';
  const pageNum = citation?.page_number || source?.page_number;
  const sectionTitle = citation?.section_title || source?.section_title;
  const chunkId = citation?.chunk_id || source?.chunk_id;
  const passage = source?.content || citation?.snippet || '';
  const score = source?.score || citation?.relevance_score;
  const method = source?.retrieval_method || 'hybrid';

  const getMethodBadge = (m: string) => {
    switch (m) {
      case 'dense':
        return <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-blue-500/20 text-blue-300 border border-blue-500/30">Vector Similarity</span>;
      case 'bm25':
        return <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-amber-500/20 text-amber-300 border border-amber-500/30">BM25 Keyword</span>;
      case 'hybrid':
        return <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-brand-500/20 text-brand-300 border border-brand-500/30">Hybrid RRF</span>;
      case 'reranked':
        return <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">Cross-Encoder Reranked</span>;
      default:
        return <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-gray-700 text-gray-300">{m}</span>;
    }
  };

  return (
    <aside className="fixed inset-y-0 right-0 z-40 w-full sm:w-96 md:w-[450px] bg-navy-900 border-l border-navy-800 shadow-2xl flex flex-col animate-slide-left text-gray-200">
      {/* Drawer Header */}
      <div className="p-4 border-b border-navy-800 flex items-center justify-between bg-navy-950/60">
        <div className="flex items-center gap-2">
          <div className="p-1.5 rounded-md bg-brand-600/20 text-brand-400 border border-brand-500/30">
            <BookOpen className="w-4 h-4" />
          </div>
          <div>
            <div className="flex items-center gap-1.5">
              <span className="font-bold text-sm text-white">Source Citation Inspector</span>
              {citation && (
                <span className="px-1.5 py-0.2 rounded text-[10px] font-bold bg-brand-600 text-white">
                  [{citation.citation_id}]
                </span>
              )}
            </div>
            <p className="text-[11px] text-gray-400">Verifiable Ground-Truth Evidence</p>
          </div>
        </div>

        <button
          onClick={onClose}
          className="text-gray-400 hover:text-white p-1 rounded-md hover:bg-navy-800 transition-colors"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      {/* Drawer Body */}
      <div className="p-4 flex-1 overflow-y-auto space-y-4">
        {/* Document Info Card */}
        <div className="bg-navy-950/70 border border-navy-800 p-3.5 rounded-lg">
          <div className="flex items-start gap-2.5">
            <FileText className="w-5 h-5 text-brand-400 mt-0.5 flex-shrink-0" />
            <div className="flex-1 min-w-0">
              <p className="text-sm font-semibold text-white truncate" title={docName}>
                {docName}
              </p>
              <div className="flex flex-wrap items-center gap-2 mt-1 text-xs text-gray-400">
                {pageNum && (
                  <span className="bg-navy-800 px-2 py-0.5 rounded text-gray-300 font-medium">
                    Page {pageNum}
                  </span>
                )}
                {sectionTitle && (
                  <span className="bg-navy-800 px-2 py-0.5 rounded text-gray-300 font-medium truncate max-w-[180px]">
                    {sectionTitle}
                  </span>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Retrieval Metadata */}
        <div className="bg-navy-950/40 border border-navy-800/80 p-3 rounded-lg space-y-2 text-xs">
          <div className="flex items-center justify-between">
            <span className="text-gray-400">Retrieval Method:</span>
            {getMethodBadge(method)}
          </div>
          {score !== undefined && score !== null && (
            <div className="flex items-center justify-between">
              <span className="text-gray-400">Relevance Alignment:</span>
              <span className="font-mono font-medium text-brand-300">
                {(score * 100).toFixed(1)}% ({score.toFixed(4)})
              </span>
            </div>
          )}
          <div className="flex items-center justify-between">
            <span className="text-gray-400">Chunk Identifier:</span>
            <span className="font-mono text-[11px] text-gray-400 truncate max-w-[200px]" title={chunkId}>
              {chunkId}
            </span>
          </div>
        </div>

        {/* Verifiable Passage */}
        <div>
          <div className="flex items-center justify-between mb-1.5">
            <span className="text-xs font-semibold text-gray-300 flex items-center gap-1">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
              Retrieved Ground-Truth Passage
            </span>
            <span className="text-[10px] text-gray-500 font-mono">
              {passage.length} chars
            </span>
          </div>
          <div className="bg-navy-950 p-3.5 rounded-lg border border-navy-800 text-xs text-gray-300 leading-relaxed font-sans select-text whitespace-pre-wrap max-h-96 overflow-y-auto">
            {passage}
          </div>
        </div>

        <div className="bg-brand-950/20 border border-brand-900/40 p-3 rounded-lg text-[11px] text-brand-300/80 flex items-start gap-2">
          <Award className="w-4 h-4 text-brand-400 flex-shrink-0 mt-0.5" />
          <span>
            Every factual statement in IntelliDocs responses is grounded in retrieved chunks like this, validated before rendering to eliminate hallucinations.
          </span>
        </div>
      </div>
    </aside>
  );
};
