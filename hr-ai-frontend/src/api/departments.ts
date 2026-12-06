import { api } from "./client";
import type { Department } from "../types";

export const departmentsApi = {
  list: () => api.get<Department[]>("/departments/").then((r) => r.data),
  create: (payload: { name: string; description?: string }) =>
    api.post<Department>("/departments/", payload).then((r) => r.data),
  remove: (id: number) => api.delete(`/departments/${id}`),
};