import { Trash2, ExternalLink, Clock, CheckCircle, XCircle, Loader2 } from "lucide-react";
import { useNavigate } from "react-router-dom";
import type { Report } from "../api/research";

const statusConfig = {
  pending:   { icon: Clock,        color: "text-yellow-400", bg: "bg-yellow-400/10" },
  running:   { icon: Loader2,      color: "text-blue-400",   bg: "bg-blue-400/10",  spin: true },
  completed: { icon: CheckCircle,  color: "text-green-400",  bg: "bg-green-400/10" },
  failed:    { icon: XCircle,      color: "text-red-400",    bg: "bg-red-400/10" },
};

interface Props {
  report: Report;
  onDelete: (id: string) => void;
}

export function ReportCard({ report, onDelete }: Props) {
  const navigate = useNavigate();
  const cfg = statusConfig[report.status];
  const Icon = cfg.icon;

  return (
    <div className="card hover:border-gray-700 transition-colors cursor-pointer" onClick={() => navigate(`/report/${report.id}`)}>
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <h3 className="font-medium text-white truncate">{report.topic}</h3>
          <p className="text-xs text-gray-500 mt-1">
            {new Date(report.created_at).toLocaleString()} · {report.depth}
          </p>
          {report.quality_score !== null && (
            <p className="text-xs text-indigo-400 mt-1">
              Quality: {report.quality_score.toFixed(1)} / 10
            </p>
          )}
        </div>
        <div className="flex items-center gap-2 shrink-0">
          <span className={`flex items-center gap-1 text-xs font-medium px-2 py-1 rounded-full ${cfg.bg} ${cfg.color}`}>
            <Icon className={`w-3 h-3 ${(cfg as { spin?: boolean }).spin ? "animate-spin" : ""}`} />
            {report.status}
          </span>
          <button
            onClick={(e) => { e.stopPropagation(); onDelete(report.id); }}
            className="text-gray-600 hover:text-red-400 transition-colors p-1"
          >
            <Trash2 className="w-4 h-4" />
          </button>
          <ExternalLink className="w-4 h-4 text-gray-600" />
        </div>
      </div>
    </div>
  );
}
