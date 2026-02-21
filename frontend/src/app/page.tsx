import Header from "@/components/layout/Header";
import Sidebar from "@/components/layout/Sidebar";
import ToolCard from "@/components/layout/ToolCard";
import { tools } from "@/config/tools";

export default function DashboardPage() {
  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <div className="flex-1 flex flex-col">
        <Header title="Dashboard" subtitle="Your AI-powered workspace" />
        <main className="flex-1 p-8 bg-[var(--bg-secondary)]">
          {/* Tool Cards Grid */}
          <div className="mb-8">
            <h2 className="text-lg font-semibold text-[var(--text-primary)] mb-4">
              Available Tools
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {tools.map((tool) => (
                <ToolCard key={tool.id} tool={tool} />
              ))}
            </div>
          </div>

          {/* Quick Stats */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-white rounded-xl p-5 border border-[var(--border-color)]">
              <p className="text-sm text-[var(--text-secondary)] mb-1">
                Active Services
              </p>
              <p className="text-2xl font-bold text-[var(--text-primary)]">
                {tools.filter((t) => t.status === "active").length}
              </p>
            </div>
            <div className="bg-white rounded-xl p-5 border border-[var(--border-color)]">
              <p className="text-sm text-[var(--text-secondary)] mb-1">
                Gateway
              </p>
              <p className="text-2xl font-bold text-emerald-600">Online</p>
            </div>
            <div className="bg-white rounded-xl p-5 border border-[var(--border-color)]">
              <p className="text-sm text-[var(--text-secondary)] mb-1">
                Architecture
              </p>
              <p className="text-2xl font-bold text-[var(--text-primary)]">
                Microservices
              </p>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}
