"use client";

const TONES = [
  { value: "professional", label: "Professional", description: "Formal business communication" },
  { value: "casual", label: "Casual", description: "Relaxed, everyday language" },
  { value: "technical", label: "Technical", description: "Precise, domain-specific terms" },
  { value: "friendly", label: "Friendly", description: "Warm and approachable" },
];

interface ToneSelectorProps {
  value: string;
  onChange: (tone: string) => void;
  disabled?: boolean;
}

export default function ToneSelector({ value, onChange, disabled }: ToneSelectorProps) {
  return (
    <div className="space-y-2">
      <label className="text-sm font-medium text-[var(--text-secondary)]">
        Tone
      </label>
      <div className="grid grid-cols-2 gap-2">
        {TONES.map((tone) => (
          <button
            key={tone.value}
            onClick={() => onChange(tone.value)}
            disabled={disabled}
            className={`p-3 rounded-lg border text-left transition-all ${
              value === tone.value
                ? "border-violet-500 bg-violet-50 ring-1 ring-violet-500"
                : "border-[var(--border-color)] bg-[var(--bg-card)] hover:border-violet-300"
            } ${disabled ? "opacity-50 cursor-not-allowed" : "cursor-pointer"}`}
          >
            <div className="text-sm font-medium text-[var(--text-primary)]">
              {tone.label}
            </div>
            <div className="text-xs text-[var(--text-muted)] mt-0.5">
              {tone.description}
            </div>
          </button>
        ))}
      </div>
    </div>
  );
}
