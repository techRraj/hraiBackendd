import { api } from "./client";

export interface ScreeningResult {
  job_id: number;
  job_title?: string;
  semantic_score: number;
  keyword_score: number;
  final_score: number;
  matched_keywords: string[];
  candidate_name?: string;
  application_id?: number;
}

export interface RankedApplication {
  application_id: number;
  candidate_name: string;
  candidate_email: string;
  status: string;
  final_score: number;
  semantic_score: number;
  keyword_score: number;
  matched_keywords: string[];
}

export const screeningApi = {
  jobs: () => api.get<{ id: number; title: string; description: string }[]>("/screening/jobs").then((r) => r.data),
  score: (jobId: number, file: File) => {
    const fd = new FormData();
    fd.append("job_id", String(jobId));
    fd.append("file", file);
    return api.post<ScreeningResult>("/screening/score", fd, {
      headers: { "Content-Type": "multipart/form-data" },
    }).then((r) => r.data);
  },
  upload: (jobId: number, name: string, email: string, file: File) => {
    const fd = new FormData();
    fd.append("job_id", String(jobId));
    fd.append("candidate_name", name);
    fd.append("candidate_email", email);
    fd.append("file", file);
    return api.post<ScreeningResult>("/screening/upload", fd, {
      headers: { "Content-Type": "multipart/form-data" },
    }).then((r) => r.data);
  },
  rank: (jobId: number) => api.get<RankedApplication[]>(`/screening/rank/${jobId}`).then((r) => r.data),
    aiMode: () => api.get<{ embedding_provider: string }>("/reports/ai-mode").then((r) => r.data),
};