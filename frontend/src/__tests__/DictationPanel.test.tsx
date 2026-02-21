import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";

// Mock the hooks
const mockStartRecording = vi.fn();
const mockStopRecording = vi.fn();
const mockRecorderReset = vi.fn();
const mockTranscribe = vi.fn();
const mockDictationReset = vi.fn();

vi.mock("@/hooks/useAudioRecorder", () => ({
  useAudioRecorder: () => ({
    isRecording: false,
    isPaused: false,
    duration: 0,
    audioBlob: null,
    error: null,
    startRecording: mockStartRecording,
    stopRecording: mockStopRecording,
    reset: mockRecorderReset,
    getAnalyser: () => null,
  }),
}));

vi.mock("@/hooks/useDictation", () => ({
  useDictation: () => ({
    rawTranscript: "",
    cleanedText: "",
    isProcessing: false,
    isStreaming: false,
    error: null,
    transcribe: mockTranscribe,
    reset: mockDictationReset,
  }),
}));

// Mock sub-components to simplify
vi.mock("@/components/dictation/WaveformVisualizer", () => ({
  default: () => <div data-testid="waveform" />,
}));
vi.mock("@/components/dictation/TranscriptDisplay", () => ({
  default: () => <div data-testid="transcript-display" />,
}));
vi.mock("@/components/dictation/ToneSelector", () => ({
  default: ({ value, onChange }: { value: string; onChange: (v: string) => void }) => (
    <select data-testid="tone-selector" value={value} onChange={(e) => onChange(e.target.value)}>
      <option value="professional">Professional</option>
      <option value="casual">Casual</option>
    </select>
  ),
}));
vi.mock("@/components/dictation/DictionaryManager", () => ({
  default: () => <div data-testid="dictionary-manager" />,
}));

import DictationPanel from "@/components/dictation/DictationPanel";

describe("DictationPanel", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders the ready state", () => {
    render(<DictationPanel />);
    expect(screen.getByText("Ready to record")).toBeInTheDocument();
    expect(screen.getByText("Click the microphone to start")).toBeInTheDocument();
  });

  it("starts recording when mic button is clicked", () => {
    render(<DictationPanel />);

    // The mic button is the large round button
    const micButton = screen.getByRole("button", { name: "" });
    fireEvent.click(micButton);

    expect(mockStartRecording).toHaveBeenCalled();
  });

  it("renders tone selector", () => {
    render(<DictationPanel />);
    expect(screen.getByTestId("tone-selector")).toBeInTheDocument();
  });

  it("has a dictionary toggle button", () => {
    render(<DictationPanel />);
    expect(screen.getByText("Show Dictionary")).toBeInTheDocument();
  });

  it("toggles dictionary visibility", () => {
    render(<DictationPanel />);

    const toggleButton = screen.getByText("Show Dictionary");
    fireEvent.click(toggleButton);

    expect(screen.getByTestId("dictionary-manager")).toBeInTheDocument();
  });
});
