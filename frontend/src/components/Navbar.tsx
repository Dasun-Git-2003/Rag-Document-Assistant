import React from 'react';
import { Bot, BarChart3, Database } from 'lucide-react';
import type { HealthStatus, CollectionItem } from '../types';

interface NavbarProps {
  health: HealthStatus | null;
  activeCollection: CollectionItem | null;
  onOpenStats: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  health,
  activeCollection,
  onOpenStats,
}) => {
  return (
    <header className="h-14 border-b border-navy-800 bg-navy-900/90 backdrop-blur-md px-4 flex items-center justify-between select-none z-30">
      {/* Brand */}
      <div className="flex items-center gap-3">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-brand-600 via-brand-500 to-purple-400 flex items-center justify-center shadow-lg shadow-brand-500/20">
          <Bot className="w-5 h-5 text-white" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <span className="font-bold text-base tracking-tight text-white">IntelliDocs</span>
            <span className="text-[10px] uppercase font-semibold px-1.5 py-0.5 rounded bg-brand-500/20 text-brand-300 border border-brand-500/30">
              RAG Assistant
            </span>
          </div>
        </div>
      </div>

      {/* Center: Active Collection Badge */}
      <div className="hidden md:flex items-center gap-2 text-xs text-gray-400 bg-navy-950/80 px-3 py-1.5 rounded-full border border-navy-800">
        <Database className="w-3.5 h-3.5 text-brand-400" />
        <span>Active Collection:</span>
        <span className="font-semibold text-gray-200">
          {activeCollection ? activeCollection.name : 'Default'}
        </span>
      </div>

      {/* Right Controls */}
      <div className="flex items-center gap-3">
        {/* Health Indicator */}
        <div className="flex items-center gap-1.5 text-xs px-2.5 py-1 rounded-md bg-navy-800/80 border border-navy-700/60 text-gray-300">
          <div
            className={`w-2 h-2 rounded-full ${
              health?.status === 'healthy' ? 'bg-emerald-400 animate-pulse' : 'bg-amber-400'
            }`}
          />
          <span className="hidden sm:inline">
            {health?.gemini_configured ? 'Gemini 1.5 Flash' : 'LLM Initialized'}
          </span>
        </div>

        {/* System Stats Button */}
        <button
          onClick={onOpenStats}
          className="flex items-center gap-1.5 text-xs px-3 py-1.5 rounded-md bg-navy-800 hover:bg-navy-700 text-gray-200 border border-navy-700 hover:border-brand-500/40 transition-colors shadow-sm"
          title="System Architecture & Vector Stats"
        >
          <BarChart3 className="w-3.5 h-3.5 text-brand-400" />
          <span className="font-medium">System Stats</span>
        </button>
      </div>
    </header>
  );
};
