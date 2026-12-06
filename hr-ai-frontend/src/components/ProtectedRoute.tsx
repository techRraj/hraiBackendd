import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "../store/auth";
import { Spinner } from "./ui/Spinner";

export function ProtectedRoute() {
  const { user, loading } = useAuth();
  if (loading) return <Spinner label="Authenticating…" />;
  if (!user) return <Navigate to="/login" replace />;
  return <Outlet />;
}