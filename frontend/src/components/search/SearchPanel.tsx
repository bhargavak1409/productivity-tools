"use client";

import { useState } from "react";
import { useWebSearch } from "@/hooks/useWebSearch";
import ProviderSelector from "./ProviderSelector";
import SearchResults from "./SearchResults";

export default function SearchPanel() {
  const [query, setQuery] = useState("");
  const [provider, setProvider] = useState("bing");
  const search = useWebSearch();

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    search.search(query.trim(), provider);
  };

  return (
    <div className="space-y-6">
      {/* Search Form */}
      <div className="rounded-xl border border-[var(--border-color)] bg-[var(--bg-card)] p-6">
        <form onSubmit={handleSearch} className="space-y-4">
          {/* Search input */}
          <div className="relative">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search the web..."
              className="w-full px-4 py-3 pr-12 text-sm rounded-lg border border-[var(--border-color)] bg-white text-[var(--text-primary)] placeholder:text-[var(--text-muted)] focus:outline-none focus:ring-2 focus:ring-cyan-500/20 focus:border-cyan-500 transition-colors"
            />
            <button
              type="submit"
              disabled={!query.trim() || search.isSearching}
              className="absolute right-2 top-1/2 -translate-y-1/2 p-2 rounded-md text-[var(--text-muted)] hover:text-cyan-600 disabled:opacity-50 transition-colors"
            >
              <svg
                className="w-5 h-5"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
                />
              </svg>
            </button>
          </div>

          {/* Provider + Search button */}
          <div className="flex items-center justify-between">
            <ProviderSelector
              value={provider}
              onChange={setProvider}
              disabled={search.isSearching}
            />
            <button
              type="submit"
              disabled={!query.trim() || search.isSearching}
              className="px-6 py-2.5 text-sm font-medium rounded-lg bg-cyan-600 text-white hover:bg-cyan-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {search.isSearching ? "Searching..." : "Search"}
            </button>
          </div>
        </form>
      </div>

      {/* Error */}
      {search.error && (
        <div className="px-4 py-3 rounded-lg bg-red-50 border border-red-200">
          <p className="text-sm text-red-600">{search.error}</p>
        </div>
      )}

      {/* Results */}
      <SearchResults
        results={search.results}
        query={search.query}
        provider={search.provider}
        totalEstimated={search.totalEstimated}
        isSearching={search.isSearching}
      />
    </div>
  );
}
