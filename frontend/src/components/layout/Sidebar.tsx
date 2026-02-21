"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { tools } from "@/config/tools";

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="w-64 min-h-screen bg-[var(--bg-sidebar)] border-r border-[var(--border-color)] flex flex-col">
      {/* Logo */}
      <div className="p-6 border-b border-[var(--border-color)]">
        <Link href="/" className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg gradient-violet flex items-center justify-center text-white font-bold text-sm">
            AI
          </div>
          <span className="text-lg font-semibold text-[var(--text-primary)]">
            Workspace
          </span>
        </Link>
      </div>

      {/* Navigation */}
      <nav className="flex-1 p-4 space-y-1">
        <Link
          href="/"
          className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
            pathname === "/"
              ? "bg-white text-[var(--text-primary)] shadow-sm"
              : "text-[var(--text-secondary)] hover:bg-white/60"
          }`}
        >
          <span>📊</span>
          Dashboard
        </Link>

        <div className="pt-4 pb-2">
          <span className="px-3 text-xs font-semibold uppercase tracking-wider text-[var(--text-muted)]">
            Tools
          </span>
        </div>

        {tools.map((tool) => (
          <Link
            key={tool.id}
            href={tool.route}
            className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
              pathname === tool.route
                ? "bg-white text-[var(--text-primary)] shadow-sm"
                : "text-[var(--text-secondary)] hover:bg-white/60"
            }`}
          >
            <span>{tool.icon}</span>
            {tool.name}
            {tool.status === "coming-soon" && (
              <span className="ml-auto text-xs bg-gray-200 text-gray-500 px-1.5 py-0.5 rounded">
                Soon
              </span>
            )}
          </Link>
        ))}
      </nav>

      {/* Footer */}
      <div className="p-4 border-t border-[var(--border-color)]">
        <p className="text-xs text-[var(--text-muted)]">AI Workspace v0.1.0</p>
      </div>
    </aside>
  );
}
