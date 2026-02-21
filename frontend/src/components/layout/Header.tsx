"use client";

interface HeaderProps {
  title: string;
  subtitle?: string;
}

export default function Header({ title, subtitle }: HeaderProps) {
  return (
    <header className="h-16 bg-white border-b border-[var(--border-color)] flex items-center justify-between px-8">
      <div>
        <h1 className="text-xl font-semibold text-[var(--text-primary)]">
          {title}
        </h1>
        {subtitle && (
          <p className="text-sm text-[var(--text-secondary)]">{subtitle}</p>
        )}
      </div>
      <div className="flex items-center gap-3">
        <div className="w-8 h-8 rounded-full bg-[var(--bg-sidebar)] flex items-center justify-center text-sm">
          👤
        </div>
      </div>
    </header>
  );
}
