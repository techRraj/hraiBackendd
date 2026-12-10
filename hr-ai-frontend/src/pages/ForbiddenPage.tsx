import { Link } from "react-router-dom";
import { ShieldAlert } from "lucide-react";

export default function ForbiddenPage() {
  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center text-center">
      <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-red-50 text-red-600">
        <ShieldAlert size={26} />
      </div>
      <p className="text-lg font-semibold text-ink-900">Access denied</p>
      <p className="mt-1 max-w-sm text-sm text-ink-500">
        Your role does not have permission to view this page. Contact an administrator if you
        believe this is a mistake.
      </p>
      <Link className="btn-primary mt-5" to="/">Back to dashboard</Link>
    </div>
  );
}