import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Navbar } from "../components/Navbar";
import { ResearchForm } from "../components/ResearchForm";
import { ReportCard } from "../components/ReportCard";
import { researchApi, type Report, type ResearchDepth } from "../api/research";

export function DashboardPage() {
  const navigate = useNavigate();
  const [reports, setReports] = useState<Report[]>([]);
  const [loadingList, setLoadingList] = useState(true);
  const [starting, setStarting] = useState(false);

  const fetchReports = useCallback(async () => {
    try {
      const data = await researchApi.history();
      setReports(data.sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime()));
    } finally {
      setLoadingList(false);
    }
  }, []);

  useEffect(() => {
    fetchReports();
  }, [fetchReports]);

  const handleStart = async (topic: string, depth: ResearchDepth) => {
    setStarting(true);
    try {
      const report = await researchApi.start(topic, depth);
      navigate(`/report/${report.id}`);
    } finally {
      setStarting(false);
    }
  };

  const handleDelete = async (id: string) => {
    await researchApi.delete(id);
    setReports((prev) => prev.filter((r) => r.id !== id));
  };

  return (
    <div className="min-h-screen">
      <Navbar />
      <main className="max-w-6xl mx-auto px-4 py-8 grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-1">
          <ResearchForm onSubmit={handleStart} loading={starting} />
        </div>

        <div className="lg:col-span-2 space-y-3">
          <h2 className="text-lg font-semibold text-white">Research History</h2>
          {loadingList ? (
            <div className="flex justify-center py-12">
              <div className="w-6 h-6 border-4 border-indigo-500 border-t-transparent rounded-full animate-spin" />
            </div>
          ) : reports.length === 0 ? (
            <div className="card text-center text-gray-500 py-12">
              No research yet. Start your first query →
            </div>
          ) : (
            reports.map((r) => (
              <ReportCard key={r.id} report={r} onDelete={handleDelete} />
            ))
          )}
        </div>
      </main>
    </div>
  );
}
