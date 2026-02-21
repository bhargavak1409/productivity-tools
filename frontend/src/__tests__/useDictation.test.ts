import { describe, it, expect, vi, beforeEach } from "vitest";
import { renderHook, act } from "@testing-library/react";
import { useDictation } from "@/hooks/useDictation";

// Mock the api module
vi.mock("@/lib/api", () => ({
  apiStreamPost: vi.fn(),
}));

import { apiStreamPost } from "@/lib/api";

const mockApiStreamPost = apiStreamPost as ReturnType<typeof vi.fn>;

describe("useDictation", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("initializes with default state", () => {
    const { result } = renderHook(() => useDictation());

    expect(result.current.rawTranscript).toBe("");
    expect(result.current.cleanedText).toBe("");
    expect(result.current.isProcessing).toBe(false);
    expect(result.current.isStreaming).toBe(false);
    expect(result.current.error).toBeNull();
  });

  it("sets processing state when transcribe is called", () => {
    const { result } = renderHook(() => useDictation());
    const blob = new Blob(["audio"], { type: "audio/webm" });

    act(() => {
      result.current.transcribe(blob, "professional");
    });

    expect(result.current.isProcessing).toBe(true);
    expect(result.current.isStreaming).toBe(true);
  });

  it("calls apiStreamPost with correct params", () => {
    const { result } = renderHook(() => useDictation());
    const blob = new Blob(["audio"], { type: "audio/webm" });

    act(() => {
      result.current.transcribe(blob, "casual");
    });

    expect(mockApiStreamPost).toHaveBeenCalledWith(
      "/api/dictation/transcribe",
      expect.any(FormData),
      expect.any(Function),
      expect.any(Function),
    );

    // Verify FormData contents
    const formData = mockApiStreamPost.mock.calls[0][1] as FormData;
    expect(formData.get("tone")).toBe("casual");
    expect(formData.get("stream")).toBe("true");
  });

  it("handles transcript events", () => {
    const { result } = renderHook(() => useDictation());
    const blob = new Blob(["audio"], { type: "audio/webm" });

    act(() => {
      result.current.transcribe(blob);
    });

    // Simulate transcript event from the callback
    const onEvent = mockApiStreamPost.mock.calls[0][2];

    act(() => {
      onEvent({ type: "transcript", text: "hello world" });
    });

    expect(result.current.rawTranscript).toBe("hello world");
  });

  it("handles cleanup events with deltas", () => {
    const { result } = renderHook(() => useDictation());
    const blob = new Blob(["audio"], { type: "audio/webm" });

    act(() => {
      result.current.transcribe(blob);
    });

    const onEvent = mockApiStreamPost.mock.calls[0][2];

    act(() => {
      onEvent({ type: "cleanup", delta: "Hello " });
      onEvent({ type: "cleanup", delta: "world." });
    });

    expect(result.current.cleanedText).toBe("Hello world.");
  });

  it("handles cleanup done event", () => {
    const { result } = renderHook(() => useDictation());
    const blob = new Blob(["audio"], { type: "audio/webm" });

    act(() => {
      result.current.transcribe(blob);
    });

    const onEvent = mockApiStreamPost.mock.calls[0][2];

    act(() => {
      onEvent({ type: "cleanup", done: true });
    });

    expect(result.current.isProcessing).toBe(false);
    expect(result.current.isStreaming).toBe(false);
  });

  it("handles errors", () => {
    const { result } = renderHook(() => useDictation());
    const blob = new Blob(["audio"], { type: "audio/webm" });

    act(() => {
      result.current.transcribe(blob);
    });

    const onError = mockApiStreamPost.mock.calls[0][3];

    act(() => {
      onError(new Error("Network error"));
    });

    expect(result.current.error).toBe("Network error");
    expect(result.current.isProcessing).toBe(false);
  });

  it("resets state", () => {
    const { result } = renderHook(() => useDictation());

    act(() => {
      result.current.reset();
    });

    expect(result.current.rawTranscript).toBe("");
    expect(result.current.cleanedText).toBe("");
    expect(result.current.isProcessing).toBe(false);
    expect(result.current.error).toBeNull();
  });
});
