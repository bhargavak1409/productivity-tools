"use client";

import Sidebar from "@/components/layout/Sidebar";
import Header from "@/components/layout/Header";
import DictationPanel from "@/components/dictation/DictationPanel";

export default function DictationPage() {
  return (
    <div className="flex min-h-screen bg-[var(--bg-primary)]">
      <Sidebar />
      <div className="flex-1 flex flex-col">
        <Header
          title="AI Dictation"
          subtitle="Record audio and get clean, polished text powered by Azure OpenAI"
        />
        <main className="flex-1 p-6 max-w-3xl mx-auto w-full">
          <DictationPanel />
        </main>
      </div>
    </div>
  );
}
