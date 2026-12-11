import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "../store/auth";
import { Spinner } from "./ui/Spinner";

export function ProtectedRoute() {
  const { user, loading } = useAuth();
  if (loading) return 
  <div className="flex items-center gap-2">
  <Spinner />
  <span>Authenticating...</span>
</div>
 
  if (!user) return <Navigate to="/login" replace />;
  return <Outlet />;
}