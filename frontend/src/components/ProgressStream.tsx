import { Bot, CheckCircle, AlertCircle } from "lucide-react";
import type { WsEvent } from "../hooks/useWebSocket";

const AGENT_LABELS: Record<string, string> = {
  orchestrator: "Orchestrator",
  search:       "Search",
  analyzer:     "Analyzer",
  fact_checker: "Fact-Checker",
  writer:       "Writer",
  evaluator:    "Evaluator",
};

interface Props {
  events: WsEvent[];
}

export function ProgressStream({ events }: Props) {
  if (events.length === 0) return null;

  return (
    <div className="card space-y-2">
      <h3 className="text-sm font-semibold text-gray-400 uppercase tracking-wider">
        Live Progress
      </h3>
      <div className="space-y-1">
        {events.map((ev, i) => {
          if (ev.event === "agent_progress") {
            const agent = ev.data.agent as string;
            return (
              <div key={i} className="flex items-center gap-2 text-sm py-1">
                <Bot className="w-4 h-4 text-indigo-400 shrink-0" />
                <span className="text-gray-300">
                  {AGENT_LABELS[agent] ?? agent}
                </span>
                <CheckCircle className="w-3.5 h-3.5 text-green-400 ml-auto" />
              </div>
            );
          }
          if (ev.event === "completed") {
            return (
              <div key={i} className="flex items-center gap-2 text-sm py-1 text-green-400">
                <CheckCircle className="w-4 h-4 shrink-0" />
                <span>Research complete · score {(ev.data.quality_score as number)?.toFixed(1)}/10</span>
              </div>
            );
          }
          if (ev.event === "failed") {
            return (
              <div key={i} className="flex items-center gap-2 text-sm py-1 text-red-400">
                <AlertCircle className="w-4 h-4 shrink-0" />
                <span>{ev.data.error as string}</span>
              </div>
            );
          }
          return null;
        })}
      </div>
    </div>
  );
}
