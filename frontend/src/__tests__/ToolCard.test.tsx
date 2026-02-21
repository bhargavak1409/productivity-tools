import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import ToolCard from "@/components/layout/ToolCard";
import type { ToolDefinition } from "@/config/tools";

// Mock next/link
vi.mock("next/link", () => ({
  default: ({
    children,
    href,
  }: {
    children: React.ReactNode;
    href: string;
  }) => <a href={href}>{children}</a>,
}));

const activeTool: ToolDefinition = {
  id: "dictation",
  name: "AI Dictation",
  description: "Voice-to-text with AI cleanup.",
  icon: "🎙️",
  route: "/tools/dictation",
  gradient: "gradient-violet",
  apiPrefix: "/api/dictation",
  status: "active",
};

const comingSoonTool: ToolDefinition = {
  id: "future",
  name: "Future Tool",
  description: "This tool is coming soon.",
  icon: "🚀",
  route: "/tools/future",
  gradient: "gradient-amber",
  apiPrefix: "/api/future",
  status: "coming-soon",
};

describe("ToolCard", () => {
  it("renders tool name and description", () => {
    render(<ToolCard tool={activeTool} />);

    expect(screen.getByText("AI Dictation")).toBeInTheDocument();
    expect(
      screen.getByText("Voice-to-text with AI cleanup.")
    ).toBeInTheDocument();
  });

  it("renders icon", () => {
    render(<ToolCard tool={activeTool} />);
    expect(screen.getByText("🎙️")).toBeInTheDocument();
  });

  it('shows "Active" badge for active tools', () => {
    render(<ToolCard tool={activeTool} />);
    expect(screen.getByText("Active")).toBeInTheDocument();
  });

  it('shows "Coming Soon" badge for coming-soon tools', () => {
    render(<ToolCard tool={comingSoonTool} />);
    expect(screen.getByText("Coming Soon")).toBeInTheDocument();
  });

  it("links to the correct route", () => {
    render(<ToolCard tool={activeTool} />);
    const link = screen.getByRole("link");
    expect(link).toHaveAttribute("href", "/tools/dictation");
  });
});
