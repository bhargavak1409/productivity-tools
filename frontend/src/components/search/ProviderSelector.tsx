"use client";

const PROVIDERS = [
  { value: "bing", label: "Bing", description: "Azure Bing Search API" },
  { value: "brave", label: "Brave", description: "Brave Search API" },
];

interface ProviderSelectorProps {
  value: string;
  onChange: (provider: string) => void;
  disabled?: boolean;
}

export default function ProviderSelector({
  value,
  onChange,
  disabled,
}: ProviderSelectorProps) {
  return (
    <div className="inline-flex rounded-lg border border-[var(--border-color)] bg-[var(--bg-card)] p-1">
      {PROVIDERS.map((provider) => (
        <button
          key={provider.value}
          onClick={() => onChange(provider.value)}
          disabled={disabled}
          title={provider.description}
          className={`px-4 py-2 text-sm font-medium rounded-md transition-all ${
            value === provider.value
              ? "bg-cyan-600 text-white shadow-sm"
              : "text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-secondary)]"
          } ${disabled ? "opacity-50 cursor-not-allowed" : "cursor-pointer"}`}
        >
          {provider.label}
        </button>
      ))}
    </div>
  );
}
