import { useCallback, useEffect, useRef, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import ReactMarkdown from "react-markdown";
import { ArrowLeft, Download, RefreshCw, FileText, X } from "lucide-react";
import { Navbar } from "../components/Navbar";
import { ProgressStream } from "../components/ProgressStream";
import { researchApi, type Report } from "../api/research";
import { useWebSocket } from "../hooks/useWebSocket";

export function ReportPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [report, setReport] = useState<Report | null>(null);
  const [loading, setLoading] = useState(true);
  const [pdfBlobUrl, setPdfBlobUrl] = useState<string | null>(null);
  const [pdfLoading, setPdfLoading] = useState(false);
  const [showPdf, setShowPdf] = useState(false);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const { events } = useWebSocket(
    report?.status === "pending" || report?.status === "running" ? id ?? null : null
  );

  const fetchReport = useCallback(async () => {
    if (!id) return;
    try {
      const data = await researchApi.get(id);
      setReport(data);
      if (data.status === "completed" || data.status === "failed") {
        if (pollRef.current) clearInterval(pollRef.current);
      }
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    fetchReport();
    pollRef.current = setInterval(fetchReport, 5000);
    return () => {
      if (pollRef.current) clearInterval(pollRef.current);
    };
  }, [fetchReport]);

  useEffect(() => {
    const lastEvent = events[events.length - 1];
    if (lastEvent?.event === "completed" || lastEvent?.event === "failed") {
      fetchReport();
    }
  }, [events, fetchReport]);

  const handleViewPdf = async () => {
    if (!id) return;
    if (showPdf) {
      setShowPdf(false);
      return;
    }
    if (!pdfBlobUrl) {
      setPdfLoading(true);
      try {
        const url = await researchApi.fetchPdfBlob(id);
        setPdfBlobUrl(url);
      } finally {
        setPdfLoading(false);
      }
    }
    setShowPdf(true);
  };

  const handleDownloadPdf = () => {
    if (!pdfBlobUrl || !report) return;
    const a = document.createElement("a");
    a.href = pdfBlobUrl;
    a.download = `${report.topic.replace(/\s+/g, "-")}.pdf`;
    a.click();
  };

  if (loading) {
    return (
      <div className="min-h-screen">
        <Navbar />
        <div className="flex justify-center py-24">
          <div className="w-8 h-8 border-4 border-indigo-500 border-t-transparent rounded-full animate-spin" />
        </div>
      </div>
    );
  }

  if (!report) {
    return (
      <div className="min-h-screen">
        <Navbar />
        <div className="max-w-4xl mx-auto px-4 py-12 text-center text-gray-400">
          Report not found.
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen">
      <Navbar />
      <main className="max-w-4xl mx-auto px-4 py-8 space-y-6">
        <div className="flex items-center gap-3">
          <button onClick={() => navigate("/dashboard")} className="btn-secondary flex items-center gap-1">
            <ArrowLeft className="w-4 h-4" /> Back
          </button>
          <div className="flex-1 min-w-0">
            <h1 className="text-xl font-semibold text-white truncate">{report.topic}</h1>
            <p className="text-xs text-gray-500 mt-0.5">
              {report.depth} · {new Date(report.created_at).toLocaleString()}
              {report.quality_score !== null && ` · Score: ${report.quality_score.toFixed(1)}/10`}
            </p>
          </div>
          {report.status === "completed" && (
            <div className="flex items-center gap-2 shrink-0">
              <button
                onClick={handleViewPdf}
                disabled={pdfLoading}
                className="btn-secondary flex items-center gap-1"
              >
                {pdfLoading ? (
                  <div className="w-4 h-4 border-2 border-gray-400 border-t-transparent rounded-full animate-spin" />
                ) : showPdf ? (
                  <X className="w-4 h-4" />
                ) : (
                  <FileText className="w-4 h-4" />
                )}
                {showPdf ? "Close" : "View PDF"}
              </button>
              {pdfBlobUrl && (
                <button onClick={handleDownloadPdf} className="btn-secondary flex items-center gap-1">
                  <Download className="w-4 h-4" /> Download
                </button>
              )}
            </div>
          )}
          {(report.status === "pending" || report.status === "running") && (
            <div className="flex items-center gap-2 text-sm text-blue-400">
              <RefreshCw className="w-4 h-4 animate-spin" />
              {report.status === "pending" ? "Queued…" : "Running…"}
            </div>
          )}
        </div>

        {(events.length > 0) && (
          <ProgressStream events={events} />
        )}

        {report.status === "failed" && (
          <div className="card border-red-800 bg-red-900/20 text-red-300">
            <p className="font-medium">Research failed</p>
            <p className="text-sm mt-1 opacity-80">{report.error_message}</p>
          </div>
        )}

        {showPdf && pdfBlobUrl && (
          <div className="card p-0 overflow-hidden">
            <div className="flex items-center justify-between px-4 py-2 border-b border-gray-800">
              <span className="text-sm font-medium text-gray-300">PDF Preview</span>
              <button onClick={() => setShowPdf(false)} className="text-gray-500 hover:text-white transition-colors">
                <X className="w-4 h-4" />
              </button>
            </div>
            <iframe
              src={pdfBlobUrl}
              className="w-full"
              style={{ height: "80vh" }}
              title="PDF Preview"
            />
          </div>
        )}

        {report.status === "completed" && report.result_markdown && (
          <div className="card prose prose-invert prose-sm max-w-none
            prose-headings:text-white prose-p:text-gray-300
            prose-li:text-gray-300 prose-strong:text-white
            prose-code:text-indigo-300 prose-code:bg-gray-800
            prose-code:px-1 prose-code:rounded
            prose-blockquote:border-indigo-500 prose-blockquote:text-gray-400">
            <ReactMarkdown>{report.result_markdown}</ReactMarkdown>
          </div>
        )}

        {(report.status === "pending" || report.status === "running") && events.length === 0 && (
          <div className="card text-center text-gray-500 py-12">
            <div className="w-8 h-8 border-4 border-indigo-500 border-t-transparent rounded-full animate-spin mx-auto mb-4" />
            Waiting for agents to start…
          </div>
        )}
      </main>
    </div>
  );
}
