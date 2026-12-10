import { api } from "./client";

export interface AuditEntry {
  id: number;
  created_at: string;
  actor_email: string | null;
  action: string;
  resource_type: string;
  resource_id: string | null;
  detail: string | null;
}

export interface AuditPage {
  total: number;
  page: number;
  size: number;
  items: AuditEntry[];
}

export const auditApi = {
  list: (params: { page?: number; size?: number; action?: string; actor_email?: string } = {}) =>
    api.get<AuditPage>("/audit/", { params }).then((r) => r.data),
};