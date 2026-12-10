import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "../store/auth";
import type { Role } from "../types";

export function RequireRole({ allowed }: { allowed: Role[] }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  if (!allowed.includes(user.role)) return <Navigate to="/forbidden" replace />;
  return <Outlet />;
}