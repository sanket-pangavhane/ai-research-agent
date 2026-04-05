import { useState } from "react";
import { Search } from "lucide-react";
import type { ResearchDepth } from "../api/research";

interface Props {
  onSubmit: (topic: string, depth: ResearchDepth) => Promise<void>;
  loading: boolean;
}

export function ResearchForm({ onSubmit, loading }: Props) {
  const [topic, setTopic] = useState("");
  const [depth, setDepth] = useState<ResearchDepth>("quick");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!topic.trim()) return;
    await onSubmit(topic.trim(), depth);
    setTopic("");
  };

  return (
    <form onSubmit={handleSubmit} className="card space-y-4">
      <h2 className="text-xl font-semibold text-white">Start New Research</h2>
      <div>
        <label className="label">Research Topic</label>
        <input
          className="input"
          placeholder="e.g. Quantum Computing, Climate Change, GPT-4..."
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          disabled={loading}
        />
      </div>
      <div>
        <label className="label">Depth</label>
        <div className="flex gap-3">
          {(["quick", "deep"] as ResearchDepth[]).map((d) => (
            <button
              key={d}
              type="button"
              onClick={() => setDepth(d)}
              className={`flex-1 py-2 px-4 rounded-lg border font-medium transition-colors capitalize ${
                depth === d
                  ? "bg-indigo-600 border-indigo-500 text-white"
                  : "bg-gray-800 border-gray-700 text-gray-300 hover:border-gray-600"
              }`}
            >
              {d}
              <span className="block text-xs font-normal opacity-70 mt-0.5">
                {d === "quick" ? "3 queries · ~1 min" : "5 queries · ~3 min"}
              </span>
            </button>
          ))}
        </div>
      </div>
      <button type="submit" disabled={loading || !topic.trim()} className="btn-primary w-full flex items-center justify-center gap-2">
        {loading ? (
          <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
        ) : (
          <Search className="w-4 h-4" />
        )}
        {loading ? "Starting…" : "Start Research"}
      </button>
    </form>
  );
}
