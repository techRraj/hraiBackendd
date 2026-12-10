import { api } from "./client";
import type { Role, User } from "../types";

export const usersApi = {
  list: () => api.get<User[]>("/users/").then((r) => r.data),
  update: (id: number, data: { full_name?: string; role?: Role; is_active?: boolean }) =>
    api.patch<User>(`/users/${id}`, data).then((r) => r.data),
  resetPassword: (id: number, newPassword: string) =>
    api.post<User>(`/users/${id}/reset-password`, { new_password: newPassword }).then((r) => r.data),
};