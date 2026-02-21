"use client";

import { useCallback, useState } from "react";
import { apiStreamPost } from "@/lib/api";

interface DictationResult {
  rawTranscript: string;
  cleanedText: string;
  isProcessing: boolean;
  isStreaming: boolean;
  error: string | null;
}

export function useDictation() {
  const [result, setResult] = useState<DictationResult>({
    rawTranscript: "",
    cleanedText: "",
    isProcessing: false,
    isStreaming: false,
    error: null,
  });

  const transcribe = useCallback(
    (audioBlob: Blob, tone: string = "professional") => {
      setResult({
        rawTranscript: "",
        cleanedText: "",
        isProcessing: true,
        isStreaming: true,
        error: null,
      });

      const formData = new FormData();
      formData.append("audio", audioBlob, "recording.webm");
      formData.append("tone", tone);
      formData.append("stream", "true");

      apiStreamPost(
        "/api/dictation/transcribe",
        formData,
        (event) => {
          if (event.type === "transcript") {
            setResult((prev) => ({
              ...prev,
              rawTranscript: event.text || "",
            }));
          } else if (event.type === "cleanup") {
            if (event.done) {
              setResult((prev) => ({
                ...prev,
                isProcessing: false,
                isStreaming: false,
              }));
            } else {
              setResult((prev) => ({
                ...prev,
                cleanedText: prev.cleanedText + (event.delta || ""),
              }));
            }
          }
        },
        (error) => {
          setResult((prev) => ({
            ...prev,
            isProcessing: false,
            isStreaming: false,
            error: error.message,
          }));
        },
      );
    },
    [],
  );

  const reset = useCallback(() => {
    setResult({
      rawTranscript: "",
      cleanedText: "",
      isProcessing: false,
      isStreaming: false,
      error: null,
    });
  }, []);

  return { ...result, transcribe, reset };
}
