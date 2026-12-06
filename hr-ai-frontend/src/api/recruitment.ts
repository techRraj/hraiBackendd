import { api } from "./client";
import type { Job } from "../types";

export const recruitmentApi = {
  jobs: () => api.get<Job[]>("/recruitment/jobs").then((r) => r.data),
  createJob: (payload: {
    title: string;
    description: string;
    location?: string;
    department_id?: number | null;
  }) => api.post<Job>("/recruitment/jobs", payload).then((r) => r.data),
};