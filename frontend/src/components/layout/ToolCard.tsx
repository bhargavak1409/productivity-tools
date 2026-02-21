"use client";

import Link from "next/link";
import type { ToolDefinition } from "@/config/tools";

interface ToolCardProps {
  tool: ToolDefinition;
}

export default function ToolCard({ tool }: ToolCardProps) {
  return (
    <Link href={tool.route} className="block group">
      <div
        className="rounded-xl overflow-hidden bg-white border border-[var(--border-color)] transition-all duration-200 hover:shadow-lg hover:-translate-y-0.5"
        style={{ boxShadow: "var(--shadow-card)" }}
      >
        {/* Gradient header */}
        <div className={`${tool.gradient} p-6`}>
          <span className="text-4xl">{tool.icon}</span>
        </div>

        {/* Card body */}
        <div className="p-5">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-lg font-semibold text-[var(--text-primary)]">
              {tool.name}
            </h3>
            <span
              className={`text-xs font-medium px-2 py-0.5 rounded-full ${
                tool.status === "active"
                  ? "bg-emerald-100 text-emerald-700"
                  : "bg-gray-100 text-gray-500"
              }`}
            >
              {tool.status === "active" ? "Active" : "Coming Soon"}
            </span>
          </div>
          <p className="text-sm text-[var(--text-secondary)] leading-relaxed">
            {tool.description}
          </p>
        </div>
      </div>
    </Link>
  );
}
