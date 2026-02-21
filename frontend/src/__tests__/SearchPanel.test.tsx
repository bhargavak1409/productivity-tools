import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";

const mockSearch = vi.fn();
const mockReset = vi.fn();

vi.mock("@/hooks/useWebSearch", () => ({
  useWebSearch: () => ({
    results: [],
    provider: "bing",
    query: "",
    totalEstimated: null,
    isSearching: false,
    error: null,
    search: mockSearch,
    reset: mockReset,
  }),
}));

// Mock sub-components
vi.mock("@/components/search/ProviderSelector", () => ({
  default: ({
    value,
    onChange,
  }: {
    value: string;
    onChange: (v: string) => void;
  }) => (
    <select
      data-testid="provider-selector"
      value={value}
      onChange={(e) => onChange(e.target.value)}
    >
      <option value="bing">Bing</option>
      <option value="brave">Brave</option>
    </select>
  ),
}));

vi.mock("@/components/search/SearchResults", () => ({
  default: ({
    results,
    query,
  }: {
    results: unknown[];
    query: string;
  }) => (
    <div data-testid="search-results">
      {results.length} results for &quot;{query}&quot;
    </div>
  ),
}));

import SearchPanel from "@/components/search/SearchPanel";

describe("SearchPanel", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders search input", () => {
    render(<SearchPanel />);
    expect(
      screen.getByPlaceholderText("Search the web...")
    ).toBeInTheDocument();
  });

  it("renders search button", () => {
    render(<SearchPanel />);
    expect(screen.getByText("Search")).toBeInTheDocument();
  });

  it("renders provider selector", () => {
    render(<SearchPanel />);
    expect(screen.getByTestId("provider-selector")).toBeInTheDocument();
  });

  it("renders search results area", () => {
    render(<SearchPanel />);
    expect(screen.getByTestId("search-results")).toBeInTheDocument();
  });

  it("calls search on form submit", () => {
    render(<SearchPanel />);

    const input = screen.getByPlaceholderText("Search the web...");
    fireEvent.change(input, { target: { value: "test query" } });

    const form = input.closest("form")!;
    fireEvent.submit(form);

    expect(mockSearch).toHaveBeenCalledWith("test query", "bing");
  });

  it("does not search with empty query", () => {
    render(<SearchPanel />);

    const form = screen.getByPlaceholderText("Search the web...").closest("form")!;
    fireEvent.submit(form);

    expect(mockSearch).not.toHaveBeenCalled();
  });
});
