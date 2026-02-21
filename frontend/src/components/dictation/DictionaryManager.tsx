"use client";

import { useCallback, useEffect, useState } from "react";
import { apiGet, apiPost, apiDelete } from "@/lib/api";

interface DictionaryEntry {
  term: string;
  replacement: string;
}

export default function DictionaryManager() {
  const [entries, setEntries] = useState<DictionaryEntry[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [newTerm, setNewTerm] = useState("");
  const [newReplacement, setNewReplacement] = useState("");
  const [error, setError] = useState<string | null>(null);

  const loadEntries = useCallback(async () => {
    setIsLoading(true);
    try {
      const response = await apiGet<{ entries: DictionaryEntry[] }>(
        "/api/dictation/dictionary"
      );
      setEntries(response.entries);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load dictionary");
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    loadEntries();
  }, [loadEntries]);

  const handleAdd = async () => {
    if (!newTerm.trim() || !newReplacement.trim()) return;

    try {
      await apiPost("/api/dictation/dictionary", {
        term: newTerm.trim(),
        replacement: newReplacement.trim(),
      });
      setNewTerm("");
      setNewReplacement("");
      loadEntries();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to add entry");
    }
  };

  const handleDelete = async (term: string) => {
    try {
      await apiDelete(`/api/dictation/dictionary/${encodeURIComponent(term)}`);
      loadEntries();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete entry");
    }
  };

  return (
    <div className="rounded-lg border border-[var(--border-color)] bg-[var(--bg-card)] overflow-hidden">
      <div className="px-4 py-3 border-b border-[var(--border-color)]">
        <h3 className="text-sm font-semibold text-[var(--text-primary)]">
          Personal Dictionary
        </h3>
        <p className="text-xs text-[var(--text-muted)] mt-0.5">
          Add custom terms for better transcription accuracy
        </p>
      </div>

      {/* Add new entry */}
      <div className="p-4 border-b border-[var(--border-color)] bg-[var(--bg-secondary)]">
        <div className="flex gap-2">
          <input
            type="text"
            placeholder="Term"
            value={newTerm}
            onChange={(e) => setNewTerm(e.target.value)}
            className="flex-1 px-3 py-2 text-sm rounded-md border border-[var(--border-color)] bg-white text-[var(--text-primary)] placeholder:text-[var(--text-muted)] focus:outline-none focus:ring-2 focus:ring-violet-500/20 focus:border-violet-500"
          />
          <input
            type="text"
            placeholder="Replacement"
            value={newReplacement}
            onChange={(e) => setNewReplacement(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleAdd()}
            className="flex-1 px-3 py-2 text-sm rounded-md border border-[var(--border-color)] bg-white text-[var(--text-primary)] placeholder:text-[var(--text-muted)] focus:outline-none focus:ring-2 focus:ring-violet-500/20 focus:border-violet-500"
          />
          <button
            onClick={handleAdd}
            disabled={!newTerm.trim() || !newReplacement.trim()}
            className="px-4 py-2 text-sm font-medium rounded-md bg-violet-600 text-white hover:bg-violet-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            Add
          </button>
        </div>
      </div>

      {/* Entries list */}
      <div className="max-h-48 overflow-y-auto">
        {error && (
          <div className="px-4 py-2 text-xs text-red-600 bg-red-50">
            {error}
          </div>
        )}

        {isLoading ? (
          <div className="px-4 py-6 text-center text-sm text-[var(--text-muted)]">
            Loading...
          </div>
        ) : entries.length === 0 ? (
          <div className="px-4 py-6 text-center text-sm text-[var(--text-muted)]">
            No dictionary entries yet
          </div>
        ) : (
          <div className="divide-y divide-[var(--border-color)]">
            {entries.map((entry) => (
              <div
                key={entry.term}
                className="px-4 py-2.5 flex items-center justify-between hover:bg-[var(--bg-secondary)]"
              >
                <div className="flex items-center gap-3 text-sm">
                  <span className="text-[var(--text-primary)] font-medium">
                    {entry.term}
                  </span>
                  <span className="text-[var(--text-muted)]">&rarr;</span>
                  <span className="text-[var(--text-secondary)]">
                    {entry.replacement}
                  </span>
                </div>
                <button
                  onClick={() => handleDelete(entry.term)}
                  className="text-xs text-red-500 hover:text-red-700 transition-colors"
                >
                  Remove
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
