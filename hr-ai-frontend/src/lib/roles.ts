import type { Role } from "../types";

export const ADMIN_ROLES: Role[] = ["admin", "hr"];
export const MANAGER_ROLES: Role[] = ["admin", "hr", "manager"];

export function canManagePeople(role?: Role | null): boolean {
  return !!role && ADMIN_ROLES.includes(role);
}

export function canApproveLeave(role?: Role | null): boolean {
  return !!role && MANAGER_ROLES.includes(role);
}

export function canScreenResumes(role?: Role | null): boolean {
  return !!role && ADMIN_ROLES.includes(role);
}

export function isAdmin(role?: Role | null): boolean {
  return role === "admin";
}