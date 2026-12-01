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
    <div className="notebook-chat-footer border-t">
      <div className="max-w-4xl mx-auto">
        <form
          onSubmit={handleSubmit}
          className="notebook-chat-input relative flex items-end gap-2 border transition-all"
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
                : 'Ask anything about your sources…'
            }
            className="w-full text-sm bg-transparent text-gray-100 placeholder-gray-500 resize-none focus:outline-none px-2 py-1 max-h-40 leading-relaxed"
          />

          {isStreaming ? (
            <button
              type="button"
              onClick={onStopStreaming}
              className="notebook-send-button p-2 bg-red-600 hover:bg-red-500 text-white transition-colors flex-shrink-0"
              title="Stop Generation"
            >
              <Square className="w-4 h-4 fill-white" />
            </button>
          ) : (
            <button
              type="submit"
              disabled={!input.trim() || disabled}
              className="notebook-send-button p-2 bg-brand-600 hover:bg-brand-500 disabled:opacity-35 disabled:hover:bg-brand-600 text-white transition-colors flex-shrink-0"
              title="Send Message"
            >
              <Send className="w-4 h-4" />
            </button>
          )}
        </form>

        <div className="flex items-center justify-center mt-2 px-1 text-[11px] text-gray-500">
          <span>Your answers are grounded in the sources in this notebook.</span>
        </div>
      </div>
    </div>
  );
};
