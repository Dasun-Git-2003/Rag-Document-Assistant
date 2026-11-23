import React, { useState, useRef, useEffect } from 'react';
import { Send, Square } from 'lucide-react';

interface ChatInputProps {
  onSendMessage: (message: string) => void;
  isStreaming: boolean;
  onStopStreaming: () => void;
  disabled?: boolean;
}

export const ChatInput: React.FC<ChatInputProps> = ({
  onSendMessage,
  isStreaming,
  onStopStreaming,
  disabled = false,
}) => {
  const [input, setInput] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 160)}px`;
    }
  }, [input]);

  const handleSubmit = (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (isStreaming) {
      onStopStreaming();
      return;
    }
    const clean = input.trim();
    if (!clean || disabled) return;

    onSendMessage(clean);
    setInput('');
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="p-4 border-t border-navy-800 bg-navy-900/90 backdrop-blur-md">
      <div className="max-w-4xl mx-auto">
        <form
          onSubmit={handleSubmit}
          className="relative flex items-end gap-2 bg-navy-950 border border-navy-700/80 focus-within:border-brand-500 rounded-xl p-2 shadow-inner transition-colors"
        >
          <textarea
            ref={textareaRef}
            rows={1}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            disabled={disabled}
            placeholder={
              disabled
                ? 'Upload a document to begin questioning...'
                : 'Ask a grounded question about your uploaded documents... (Shift+Enter for newline)'
            }
            className="w-full text-sm bg-transparent text-gray-100 placeholder-gray-500 resize-none focus:outline-none px-2 py-1 max-h-40 leading-relaxed"
          />

          {isStreaming ? (
            <button
              type="button"
              onClick={onStopStreaming}
              className="p-2 rounded-lg bg-red-600 hover:bg-red-500 text-white transition-colors flex-shrink-0 shadow-md shadow-red-600/20"
              title="Stop Generation"
            >
              <Square className="w-4 h-4 fill-white" />
            </button>
          ) : (
            <button
              type="submit"
              disabled={!input.trim() || disabled}
              className="p-2 rounded-lg bg-brand-600 hover:bg-brand-500 disabled:opacity-30 disabled:hover:bg-brand-600 text-white transition-all flex-shrink-0 shadow-md shadow-brand-600/30"
              title="Send Message"
            >
              <Send className="w-4 h-4" />
            </button>
          )}
        </form>

        <div className="flex items-center justify-between mt-2 px-1 text-[11px] text-gray-500">
          <span>IntelliDocs synthesizes answers strictly grounded in verified retrieved citations.</span>
          <span className="hidden sm:inline font-mono">Model: Gemini 1.5 Flash</span>
        </div>
      </div>
    </div>
  );
};
