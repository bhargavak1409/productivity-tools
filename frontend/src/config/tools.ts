export interface ToolDefinition {
  id: string;
  name: string;
  description: string;
  icon: string;
  route: string;
  gradient: string;
  apiPrefix: string;
  status: "active" | "coming-soon";
}

export const tools: ToolDefinition[] = [
  {
    id: "dictation",
    name: "AI Dictation",
    description: "Voice-to-text with AI cleanup. Speak naturally and get polished text instantly.",
    icon: "🎙️",
    route: "/tools/dictation",
    gradient: "gradient-violet",
    apiPrefix: "/api/dictation",
    status: "active",
  },
  {
    id: "search",
    name: "Web Search",
    description: "Search the web with Bing or Brave. Get structured results with snippets.",
    icon: "🔍",
    route: "/tools/search",
    gradient: "gradient-cyan",
    apiPrefix: "/api/search",
    status: "active",
  },
];
