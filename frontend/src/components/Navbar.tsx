import React from 'react';
import { BookOpen, BarChart3, Database, Menu } from 'lucide-react';
import type { HealthStatus, CollectionItem } from '../types';

interface NavbarProps {
  health: HealthStatus | null;
  activeCollection: CollectionItem | null;
  onOpenStats: () => void;
  onToggleSidebar: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  health,
  activeCollection,
  onOpenStats,
  onToggleSidebar,
}) => {
  return (
    <header className="notebook-header border-b border-navy-800 flex items-center justify-between select-none z-30">
      {/* Brand */}
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={onToggleSidebar}
          className="notebook-mobile-menu"
          aria-label="Open sources and conversations"
          title="Open navigation"
        >
          <Menu className="w-5 h-5" />
        </button>
        <div className="notebook-brand-mark flex items-center justify-center">
          <BookOpen className="w-[18px] h-[18px]" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <span className="font-semibold text-[15px] tracking-tight text-white">IntelliDocs</span>
            <span className="hidden sm:inline text-[10px] font-medium px-2 py-1 rounded-full bg-navy-850 text-gray-500">
              Research workspace
            </span>
          </div>
        </div>
      </div>

      {/* Center: Active Collection Badge */}
      <div className="hidden md:flex items-center gap-2 text-xs text-gray-400 px-3 py-1.5 rounded-full">
        <Database className="w-3.5 h-3.5 text-brand-400" aria-hidden="true" />
        <span>Notebook</span>
        <span className="font-semibold text-gray-200">
          {activeCollection ? activeCollection.name : 'Default'}
        </span>
      </div>

      {/* Right Controls */}
      <div className="flex items-center gap-3">
        {/* Health Indicator */}
        <div className="flex items-center gap-1.5 text-xs px-2.5 py-1.5 rounded-full bg-navy-850 text-gray-500">
          <div
            className={`w-2 h-2 rounded-full ${
              health?.status === 'healthy' ? 'bg-emerald-500' : 'bg-amber-500'
            }`}
          />
          <span className="hidden sm:inline">
            {!health
              ? 'Connecting'
              : health.gemini_configured
                ? 'AI ready'
                : 'AI unavailable'}
          </span>
        </div>

        {/* System Stats Button */}
        <button
          onClick={onOpenStats}
          className="flex items-center gap-1.5 text-xs px-3 py-2 rounded-full bg-navy-850 hover:bg-navy-800 text-gray-300 border border-transparent hover:border-navy-700 transition-colors"
          title="System Architecture & Vector Stats"
        >
          <BarChart3 className="w-3.5 h-3.5 text-brand-400" aria-hidden="true" />
          <span className="font-medium">Workspace stats</span>
        </button>
      </div>
    </header>
  );
};
