"use client";

import { useEffect, useRef, useState } from "react";
import { useAudioRecorder } from "@/hooks/useAudioRecorder";
import { useDictation } from "@/hooks/useDictation";
import WaveformVisualizer from "./WaveformVisualizer";
import TranscriptDisplay from "./TranscriptDisplay";
import ToneSelector from "./ToneSelector";
import DictionaryManager from "./DictionaryManager";

function formatDuration(seconds: number): string {
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins}:${secs.toString().padStart(2, "0")}`;
}

export default function DictationPanel() {
  const [tone, setTone] = useState("professional");
  const [showDictionary, setShowDictionary] = useState(false);
  const pendingTranscribe = useRef(false);

  const recorder = useAudioRecorder();
  const dictation = useDictation();

  // When audioBlob becomes available after stopping, auto-transcribe
  useEffect(() => {
    if (recorder.audioBlob && pendingTranscribe.current) {
      pendingTranscribe.current = false;
      dictation.transcribe(recorder.audioBlob, tone);
    }
  }, [recorder.audioBlob, tone, dictation]);

  const handleStopAndTranscribe = () => {
    pendingTranscribe.current = true;
    recorder.stopRecording();
  };

  const handleReset = () => {
    recorder.reset();
    dictation.reset();
  };

  const isIdle = !recorder.isRecording && !dictation.isProcessing && !dictation.rawTranscript;
  const hasResults = !!dictation.rawTranscript || !!dictation.cleanedText;

  return (
    <div className="space-y-6">
      {/* Recording Controls */}
      <div className="rounded-xl border border-[var(--border-color)] bg-[var(--bg-card)] p-6">
        <div className="flex flex-col items-center gap-4">
          {/* Mic Button */}
          <button
            onClick={
              recorder.isRecording
                ? handleStopAndTranscribe
                : recorder.startRecording
            }
            disabled={dictation.isProcessing}
            className={`w-20 h-20 rounded-full flex items-center justify-center transition-all shadow-lg ${
              recorder.isRecording
                ? "bg-red-500 hover:bg-red-600 animate-pulse"
                : dictation.isProcessing
                  ? "bg-gray-300 cursor-not-allowed"
                  : "bg-violet-600 hover:bg-violet-700"
            }`}
          >
            {recorder.isRecording ? (
              <svg
                className="w-8 h-8 text-white"
                fill="currentColor"
                viewBox="0 0 24 24"
              >
                <rect x="6" y="6" width="12" height="12" rx="2" />
              </svg>
            ) : (
              <svg
                className="w-8 h-8 text-white"
                fill="currentColor"
                viewBox="0 0 24 24"
              >
                <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z" />
                <path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z" />
              </svg>
            )}
          </button>

          {/* Status */}
          <div className="text-center">
            {recorder.isRecording ? (
              <div className="space-y-1">
                <p className="text-sm font-medium text-red-600">Recording...</p>
                <p className="text-2xl font-mono text-[var(--text-primary)]">
                  {formatDuration(recorder.duration)}
                </p>
                <p className="text-xs text-[var(--text-muted)]">
                  Click to stop and transcribe
                </p>
              </div>
            ) : dictation.isProcessing ? (
              <div className="space-y-1">
                <p className="text-sm font-medium text-violet-600">
                  {dictation.isStreaming ? "Processing..." : "Transcribing..."}
                </p>
                <div className="flex items-center justify-center gap-1">
                  <span className="w-1.5 h-1.5 bg-violet-500 rounded-full animate-bounce" />
                  <span
                    className="w-1.5 h-1.5 bg-violet-500 rounded-full animate-bounce"
                    style={{ animationDelay: "0.1s" }}
                  />
                  <span
                    className="w-1.5 h-1.5 bg-violet-500 rounded-full animate-bounce"
                    style={{ animationDelay: "0.2s" }}
                  />
                </div>
              </div>
            ) : isIdle ? (
              <div className="space-y-1">
                <p className="text-sm font-medium text-[var(--text-primary)]">
                  Ready to record
                </p>
                <p className="text-xs text-[var(--text-muted)]">
                  Click the microphone to start
                </p>
              </div>
            ) : null}
          </div>

          {/* Waveform */}
          {recorder.isRecording && (
            <WaveformVisualizer
              getAnalyser={recorder.getAnalyser}
              isRecording={recorder.isRecording}
            />
          )}

          {/* Error */}
          {(recorder.error || dictation.error) && (
            <div className="w-full px-4 py-2 rounded-md bg-red-50 border border-red-200">
              <p className="text-sm text-red-600">
                {recorder.error || dictation.error}
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Results */}
      {(hasResults || dictation.isProcessing) && (
        <TranscriptDisplay
          rawTranscript={dictation.rawTranscript}
          cleanedText={dictation.cleanedText}
          isStreaming={dictation.isStreaming}
        />
      )}

      {/* Reset button */}
      {hasResults && !dictation.isProcessing && (
        <div className="flex justify-center">
          <button
            onClick={handleReset}
            className="px-4 py-2 text-sm font-medium rounded-lg border border-[var(--border-color)] text-[var(--text-secondary)] hover:bg-[var(--bg-secondary)] transition-colors"
          >
            New Recording
          </button>
        </div>
      )}

      {/* Settings */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ToneSelector
          value={tone}
          onChange={setTone}
          disabled={recorder.isRecording || dictation.isProcessing}
        />
        <div className="space-y-2">
          <button
            onClick={() => setShowDictionary(!showDictionary)}
            className="text-sm font-medium text-[var(--text-secondary)] flex items-center gap-2 hover:text-[var(--text-primary)] transition-colors"
          >
            <span>{showDictionary ? "Hide" : "Show"} Dictionary</span>
            <svg
              className={`w-4 h-4 transition-transform ${showDictionary ? "rotate-180" : ""}`}
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M19 9l-7 7-7-7"
              />
            </svg>
          </button>
          {showDictionary && <DictionaryManager />}
        </div>
      </div>
    </div>
  );
}
