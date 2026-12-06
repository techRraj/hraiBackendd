import { Link } from "react-router-dom";

export default function NotFoundPage() {
  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center text-center">
      <p className="text-6xl font-bold text-ink-300">404</p>
      <p className="mt-2 text-sm text-ink-600">This page doesn't exist.</p>
      <Link className="btn-primary mt-4" to="/">Back to dashboard</Link>
    </div>
  );
}