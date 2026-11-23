import React, { useRef, useEffect } from 'react';
import {
  Bot,
  User,
  Sliders,
  Sparkles,
  BookOpen,
  Cpu,
  Layers,
  ArrowRight,
  GitBranch
} from 'lucide-react';
import type { MessageItem, RetrievalConfig, CitationItem, RetrievedSource } from '../types';

interface ChatContainerProps {
  messages: MessageItem[];
  isStreaming: boolean;
  config: RetrievalConfig;
  onUpdateConfig: (newConfig: Partial<RetrievalConfig>) => void;
  onSelectCitation: (citation: CitationItem) => void;
  onSelectSource: (source: RetrievedSource) => void;
  onPromptClick: (prompt: string) => void;
  hasDocuments: boolean;
}

export const ChatContainer: React.FC<ChatContainerProps> = ({
  messages,
  isStreaming,
  config,
  onUpdateConfig,
  onSelectCitation,
  onPromptClick,
  hasDocuments,
}) => {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isStreaming]);

  // Render message text with interactive citation pills: replaces "[1]", "[2]" etc with clickable badges
  const renderFormattedContent = (content: string, citations?: CitationItem[]) => {
    return (
      <div className="space-y-2 text-sm leading-relaxed text-gray-200 select-text">
        {content.split('\n\n').map((paragraph, pIdx) => {
          // If paragraph is a heading
          if (paragraph.startsWith('### ')) {
            return (
              <h4 key={pIdx} className="font-bold text-white text-base mt-2 mb-1">
                {paragraph.replace('### ', '')}
              </h4>
            );
          }
          if (paragraph.startsWith('## ')) {
            return (
              <h3 key={pIdx} className="font-bold text-white text-lg mt-3 mb-1 border-b border-navy-800 pb-1">
                {paragraph.replace('## ', '')}
              </h3>
            );
          }

          // Handle bullet lists
          if (paragraph.includes('\n- ') || paragraph.startsWith('- ') || paragraph.startsWith('* ')) {
            const items = paragraph.split(/\n(?=[-|\*]\s)/g);
            return (
              <ul key={pIdx} className="list-disc list-inside space-y-1 my-1.5 pl-1">
                {items.map((item, iIdx) => {
                  const cleanedItem = item.replace(/^[-|\*]\s+/, '');
                  return <li key={iIdx}>{renderInlineCitations(cleanedItem, citations)}</li>;
                })}
              </ul>
            );
          }

          return <p key={pIdx}>{renderInlineCitations(paragraph, citations)}</p>;
        })}
      </div>
    );
  };

  const renderInlineCitations = (text: string, citations?: CitationItem[]) => {
    const parts = text.split(/(\[\d+\])/g);
    return parts.map((part, idx) => {
      const match = part.match(/^\[(\d+)\]$/);
      if (match) {
        const citationNum = parseInt(match[1], 10);
        const citation = citations?.find((c) => c.citation_id === citationNum);
        return (
          <button
            key={idx}
            onClick={() => citation && onSelectCitation(citation)}
            className="inline-flex items-center justify-center text-[10px] font-bold px-1.5 py-0.2 mx-0.5 rounded bg-brand-500/25 hover:bg-brand-500/40 text-brand-300 border border-brand-500/40 hover:border-brand-400 transition-all cursor-pointer shadow-sm"
            title={citation ? `View Citation [${citationNum}]: ${citation.document_name}` : `Citation [${citationNum}]`}
          >
            [{citationNum}]
          </button>
        );
      }
      return part;
    });
  };

  return (
    <div className="flex-1 flex flex-col h-[calc(100vh-3.5rem)] bg-navy-950 overflow-hidden relative">
      {/* 1. Retrieval Configuration Bar */}
      <div className="h-11 border-b border-navy-800 bg-navy-900/60 px-4 flex items-center justify-between text-xs text-gray-300 flex-shrink-0">
        <div className="flex items-center gap-4">
          <span className="font-semibold text-gray-400 flex items-center gap-1.5">
            <Sliders className="w-3.5 h-3.5 text-brand-400" />
            RAG Pipeline Controls:
          </span>

          {/* Hybrid Search Toggle */}
          <button
            onClick={() => onUpdateConfig({ enable_hybrid: !config.enable_hybrid })}
            className={`px-2.5 py-1 rounded-md text-[11px] font-medium border transition-colors flex items-center gap-1.5 ${
              config.enable_hybrid
                ? 'bg-brand-500/20 text-brand-300 border-brand-500/40'
                : 'bg-navy-950 text-gray-400 border-navy-800 hover:text-gray-200'
            }`}
            title="Dense Embeddings + BM25 Sparse Search via Reciprocal Rank Fusion"
          >
            <Layers className="w-3 h-3" />
            <span>Hybrid Search (Dense + BM25)</span>
          </button>

          {/* Cross-Encoder Reranker Toggle */}
          <button
            onClick={() => onUpdateConfig({ enable_reranking: !config.enable_reranking })}
            className={`px-2.5 py-1 rounded-md text-[11px] font-medium border transition-colors flex items-center gap-1.5 ${
              config.enable_reranking
                ? 'bg-purple-500/20 text-purple-300 border-purple-500/40'
                : 'bg-navy-950 text-gray-400 border-navy-800 hover:text-gray-200'
            }`}
            title="Re-rank top retrieved candidates using MS MARCO Cross-Encoder"
          >
            <Cpu className="w-3 h-3" />
            <span>Cross-Encoder Reranker</span>
          </button>

          {/* LangGraph Agent Workflow Toggle */}
          <button
            onClick={() => onUpdateConfig({ use_agent_workflow: !config.use_agent_workflow })}
            className={`hidden lg:flex px-2.5 py-1 rounded-md text-[11px] font-medium border transition-colors items-center gap-1.5 ${
              config.use_agent_workflow
                ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40'
                : 'bg-navy-950 text-gray-400 border-navy-800 hover:text-gray-200'
            }`}
            title="Multi-step LangGraph StateGraph agent with query rewriting and retrieval evaluation loops"
          >
            <GitBranch className="w-3 h-3" />
            <span>LangGraph Agent</span>
          </button>
        </div>

        {/* Top-K Slider */}
        <div className="flex items-center gap-2">
          <span className="text-[11px] text-gray-400">Top-K:</span>
          <span className="font-mono text-brand-300 font-bold w-4 text-center">{config.top_k}</span>
          <input
            type="range"
            min={3}
            max={10}
            value={config.top_k}
            onChange={(e) => onUpdateConfig({ top_k: parseInt(e.target.value, 10) })}
            className="w-16 accent-brand-500 cursor-pointer"
          />
        </div>
      </div>

      {/* 2. Messages Stream */}
      <div className="flex-1 overflow-y-auto p-4 md:p-6 space-y-6">
        {messages.length === 0 ? (
          <div className="max-w-2xl mx-auto py-12 text-center space-y-6">
            <div className="w-14 h-14 rounded-2xl bg-gradient-to-tr from-brand-600 to-purple-500 flex items-center justify-center mx-auto shadow-xl shadow-brand-500/20">
              <Sparkles className="w-7 h-7 text-white" />
            </div>

            <div>
              <h2 className="text-xl font-bold text-white tracking-tight">
                Welcome to IntelliDocs
              </h2>
              <p className="text-xs text-gray-400 mt-1 max-w-md mx-auto">
                AI-Powered RAG Assistant with verifiable source citations, multi-turn context memory, and hybrid search.
              </p>
            </div>

            {/* Suggested Starter Prompts */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-left pt-2">
              {[
                'What are the core technical findings or concepts presented in the documents?',
                'Summarize the methodology and key architecture described.',
                'Are there any limitations or potential risks discussed in the text?',
                'Extract the primary metrics, statistics, and conclusions.'
              ].map((prompt, idx) => (
                <button
                  key={idx}
                  disabled={!hasDocuments}
                  onClick={() => onPromptClick(prompt)}
                  className="p-3 rounded-xl bg-navy-900 border border-navy-800 hover:border-brand-500/50 hover:bg-navy-850 text-left transition-all group disabled:opacity-40 disabled:pointer-events-none"
                >
                  <div className="flex items-start justify-between gap-2">
                    <p className="text-xs text-gray-300 group-hover:text-white leading-relaxed">
                      "{prompt}"
                    </p>
                    <ArrowRight className="w-3.5 h-3.5 text-gray-500 group-hover:text-brand-400 mt-0.5 flex-shrink-0 transition-colors" />
                  </div>
                </button>
              ))}
            </div>

            {!hasDocuments && (
              <p className="text-xs text-amber-400/90 bg-amber-950/30 border border-amber-900/50 px-4 py-2 rounded-lg inline-block">
                Please upload a PDF or Word document in the sidebar to begin querying.
              </p>
            )}
          </div>
        ) : (
          messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex gap-3 max-w-4xl mx-auto ${
                msg.role === 'user' ? 'justify-end' : 'justify-start'
              }`}
            >
              {msg.role === 'assistant' && (
                <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-brand-600 to-purple-500 flex items-center justify-center flex-shrink-0 shadow-md shadow-brand-600/20 mt-0.5">
                  <Bot className="w-4 h-4 text-white" />
                </div>
              )}

              <div
                className={`rounded-2xl p-4 max-w-[85%] sm:max-w-[78%] ${
                  msg.role === 'user'
                    ? 'bg-brand-600 text-white shadow-md shadow-brand-600/20'
                    : 'bg-navy-900 border border-navy-800 text-gray-200 shadow-sm'
                }`}
              >
                {msg.role === 'user' ? (
                  <p className="text-sm leading-relaxed whitespace-pre-wrap">{msg.content}</p>
                ) : (
                  <>
                    {renderFormattedContent(msg.content, msg.citations)}

                    {/* Sources Badge Row */}
                    {msg.citations && msg.citations.length > 0 && (
                      <div className="mt-4 pt-3 border-t border-navy-800/80">
                        <div className="flex items-center gap-1.5 text-xs font-semibold text-gray-400 mb-2">
                          <BookOpen className="w-3.5 h-3.5 text-brand-400" />
                          <span>Grounded Source Citations ({msg.citations.length}):</span>
                        </div>
                        <div className="flex flex-wrap gap-1.5">
                          {msg.citations.map((c) => (
                            <button
                              key={c.citation_id}
                              onClick={() => onSelectCitation(c)}
                              className="flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-navy-950 hover:bg-navy-800 text-xs text-gray-300 border border-navy-800 hover:border-brand-500/50 transition-colors"
                            >
                              <span className="font-bold text-brand-400">[{c.citation_id}]</span>
                              <span className="truncate max-w-[150px]">{c.document_name}</span>
                              {c.page_number && (
                                <span className="text-[10px] text-gray-500">p.{c.page_number}</span>
                              )}
                            </button>
                          ))}
                        </div>
                      </div>
                    )}
                  </>
                )}
              </div>

              {msg.role === 'user' && (
                <div className="w-8 h-8 rounded-lg bg-navy-800 border border-navy-700 flex items-center justify-center flex-shrink-0 mt-0.5">
                  <User className="w-4 h-4 text-gray-300" />
                </div>
              )}
            </div>
          ))
        )}

        {isStreaming && (
          <div className="flex gap-3 max-w-4xl mx-auto">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-brand-600 to-purple-500 flex items-center justify-center flex-shrink-0 animate-pulse">
              <Bot className="w-4 h-4 text-white" />
            </div>
            <div className="rounded-2xl p-4 bg-navy-900 border border-navy-800 text-gray-400 text-sm flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-brand-400 animate-ping" />
              <span>Retrieving passages & synthesizing grounded answer...</span>
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>
    </div>
  );
};
