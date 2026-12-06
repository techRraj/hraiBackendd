import { api } from "./client";
import type { LeaveRequest, Page } from "../types";

export const leaveApi = {
  list: (params: { page?: number; size?: number; status?: string } = {}) =>
    api.get<Page<LeaveRequest>>("/leave/", { params }).then((r) => r.data),
  create: (payload: {
    employee_id: number;
    leave_type?: string;
    start_date: string;
    end_date: string;
    reason?: string;
  }) => api.post<LeaveRequest>("/leave/", payload).then((r) => r.data),
  decide: (id: number, status: string, note?: string) =>
    api
      .post<LeaveRequest>(`/leave/${id}/decision`, { status, decision_note: note })
      .then((r) => r.data),
};