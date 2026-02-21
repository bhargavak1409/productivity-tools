"use client";

import Sidebar from "@/components/layout/Sidebar";
import Header from "@/components/layout/Header";
import SearchPanel from "@/components/search/SearchPanel";

export default function SearchPage() {
  return (
    <div className="flex min-h-screen bg-[var(--bg-primary)]">
      <Sidebar />
      <div className="flex-1 flex flex-col">
        <Header
          title="Web Search"
          subtitle="Search the web using Bing or Brave search engines"
        />
        <main className="flex-1 p-6 max-w-3xl mx-auto w-full">
          <SearchPanel />
        </main>
      </div>
    </div>
  );
}
