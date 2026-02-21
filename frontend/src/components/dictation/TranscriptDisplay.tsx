"use client";

import { useState } from "react";

interface TranscriptDisplayProps {
  rawTranscript: string;
  cleanedText: string;
  isStreaming: boolean;
}

export default function TranscriptDisplay({
  rawTranscript,
  cleanedText,
  isStreaming,
}: TranscriptDisplayProps) {
  const [activeTab, setActiveTab] = useState<"cleaned" | "raw">("cleaned");
  const [copied, setCopied] = useState(false);

  const displayText = activeTab === "cleaned" ? cleanedText : rawTranscript;

  const handleCopy = async () => {
    if (!displayText) return;
    try {
      await navigator.clipboard.writeText(displayText);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Clipboard API not available
    }
  };

  if (!rawTranscript && !cleanedText) {
    return (
      <div className="rounded-lg border border-[var(--border-color)] bg-[var(--bg-card)] p-8 text-center">
        <p className="text-[var(--text-muted)] text-sm">
          Record audio to see the transcript here
        </p>
      </div>
    );
  }

  return (
    <div className="rounded-lg border border-[var(--border-color)] bg-[var(--bg-card)] overflow-hidden">
      {/* Tabs */}
      <div className="flex border-b border-[var(--border-color)]">
        <button
          onClick={() => setActiveTab("cleaned")}
          className={`flex-1 px-4 py-2.5 text-sm font-medium transition-colors ${
            activeTab === "cleaned"
              ? "text-violet-600 border-b-2 border-violet-600 bg-violet-50/50"
              : "text-[var(--text-muted)] hover:text-[var(--text-secondary)]"
          }`}
        >
          Cleaned Text
        </button>
        <button
          onClick={() => setActiveTab("raw")}
          className={`flex-1 px-4 py-2.5 text-sm font-medium transition-colors ${
            activeTab === "raw"
              ? "text-violet-600 border-b-2 border-violet-600 bg-violet-50/50"
              : "text-[var(--text-muted)] hover:text-[var(--text-secondary)]"
          }`}
        >
          Raw Transcript
        </button>
      </div>

      {/* Content */}
      <div className="p-4 min-h-[120px]">
        <p className="text-sm text-[var(--text-primary)] leading-relaxed whitespace-pre-wrap">
          {displayText}
          {isStreaming && activeTab === "cleaned" && (
            <span className="inline-block w-2 h-4 bg-violet-500 animate-pulse ml-0.5" />
          )}
        </p>
      </div>

      {/* Actions */}
      {displayText && (
        <div className="px-4 py-3 border-t border-[var(--border-color)] flex justify-end">
          <button
            onClick={handleCopy}
            className="px-3 py-1.5 text-xs font-medium rounded-md bg-[var(--bg-secondary)] text-[var(--text-secondary)] hover:bg-gray-200 transition-colors"
          >
            {copied ? "Copied!" : "Copy to clipboard"}
          </button>
        </div>
      )}
    </div>
  );
}
