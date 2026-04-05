import { apiClient } from "./client";

export type ReportStatus = "pending" | "running" | "completed" | "failed";
export type ResearchDepth = "quick" | "deep";

export interface Report {
  id: string;
  topic: string;
  depth: ResearchDepth;
  status: ReportStatus;
  result_markdown: string | null;
  quality_score: number | null;
  error_message: string | null;
  created_at: string;
  completed_at: string | null;
}

export const researchApi = {
  start: (topic: string, depth: ResearchDepth) =>
    apiClient
      .post<Report>("/api/research/start", { topic, depth })
      .then((r) => r.data),

  history: () =>
    apiClient.get<Report[]>("/api/research/history").then((r) => r.data),

  get: (id: string) =>
    apiClient.get<Report>(`/api/research/${id}`).then((r) => r.data),

  delete: (id: string) =>
    apiClient.delete(`/api/research/${id}`).then((r) => r.data),

  exportPdfUrl: (id: string) =>
    `${apiClient.defaults.baseURL}/api/research/${id}/export/pdf`,

  fetchPdfBlob: async (id: string): Promise<string> => {
    const res = await apiClient.get(`/api/research/${id}/export/pdf`, {
      responseType: "blob",
    });
    return URL.createObjectURL(res.data as Blob);
  },
};
