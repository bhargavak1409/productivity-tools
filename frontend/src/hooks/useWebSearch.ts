"use client";

import { useCallback, useState } from "react";
import { apiPost } from "@/lib/api";

interface SearchResultItem {
  title: string;
  url: string;
  snippet: string;
  date_published: string | null;
}

interface SearchState {
  results: SearchResultItem[];
  provider: string;
  query: string;
  totalEstimated: number | null;
  isSearching: boolean;
  error: string | null;
}

export function useWebSearch() {
  const [state, setState] = useState<SearchState>({
    results: [],
    provider: "bing",
    query: "",
    totalEstimated: null,
    isSearching: false,
    error: null,
  });

  const search = useCallback(
    async (query: string, provider: string = "bing", count: number = 10) => {
      setState((prev) => ({
        ...prev,
        isSearching: true,
        error: null,
        query,
        provider,
      }));

      try {
        const response = await apiPost<{
          provider: string;
          query: string;
          results: SearchResultItem[];
          total_estimated: number | null;
        }>("/api/search/search", { query, provider, count });

        setState({
          results: response.results,
          provider: response.provider,
          query: response.query,
          totalEstimated: response.total_estimated,
          isSearching: false,
          error: null,
        });
      } catch (err) {
        setState((prev) => ({
          ...prev,
          isSearching: false,
          error: err instanceof Error ? err.message : "Search failed",
        }));
      }
    },
    [],
  );

  const reset = useCallback(() => {
    setState({
      results: [],
      provider: "bing",
      query: "",
      totalEstimated: null,
      isSearching: false,
      error: null,
    });
  }, []);

  return { ...state, search, reset };
}
