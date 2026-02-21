"use client";

interface SearchResult {
  title: string;
  url: string;
  snippet: string;
  date_published: string | null;
}

interface SearchResultsProps {
  results: SearchResult[];
  query: string;
  provider: string;
  totalEstimated: number | null;
  isSearching: boolean;
}

export default function SearchResults({
  results,
  query,
  provider,
  totalEstimated,
  isSearching,
}: SearchResultsProps) {
  if (isSearching) {
    return (
      <div className="space-y-4">
        {[1, 2, 3].map((i) => (
          <div
            key={i}
            className="rounded-lg border border-[var(--border-color)] bg-[var(--bg-card)] p-4 animate-pulse"
          >
            <div className="h-4 bg-gray-200 rounded w-3/4 mb-2" />
            <div className="h-3 bg-gray-100 rounded w-1/2 mb-3" />
            <div className="space-y-1">
              <div className="h-3 bg-gray-100 rounded w-full" />
              <div className="h-3 bg-gray-100 rounded w-5/6" />
            </div>
          </div>
        ))}
      </div>
    );
  }

  if (!query) {
    return (
      <div className="rounded-lg border border-[var(--border-color)] bg-[var(--bg-card)] p-8 text-center">
        <p className="text-[var(--text-muted)] text-sm">
          Enter a search query to get started
        </p>
      </div>
    );
  }

  if (results.length === 0 && query) {
    return (
      <div className="rounded-lg border border-[var(--border-color)] bg-[var(--bg-card)] p-8 text-center">
        <p className="text-[var(--text-primary)] font-medium">No results found</p>
        <p className="text-[var(--text-muted)] text-sm mt-1">
          Try a different search query
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {/* Results header */}
      {totalEstimated !== null && (
        <p className="text-xs text-[var(--text-muted)]">
          About {totalEstimated.toLocaleString()} results via{" "}
          <span className="font-medium capitalize">{provider}</span>
        </p>
      )}

      {/* Results list */}
      {results.map((result, index) => (
        <div
          key={index}
          className="rounded-lg border border-[var(--border-color)] bg-[var(--bg-card)] p-4 hover:shadow-sm transition-shadow"
        >
          <a
            href={result.url}
            target="_blank"
            rel="noopener noreferrer"
            className="group"
          >
            <h3 className="text-sm font-semibold text-cyan-700 group-hover:text-cyan-800 group-hover:underline">
              {result.title}
            </h3>
            <p className="text-xs text-emerald-700 mt-0.5 truncate">
              {result.url}
            </p>
          </a>
          <p className="text-sm text-[var(--text-secondary)] mt-2 leading-relaxed">
            {result.snippet}
          </p>
          {result.date_published && (
            <p className="text-xs text-[var(--text-muted)] mt-2">
              {new Date(result.date_published).toLocaleDateString()}
            </p>
          )}
        </div>
      ))}
    </div>
  );
}
