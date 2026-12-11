import { useQuery } from "@tanstack/react-query";
import { meApi } from "../../api/me";
import { Spinner } from "../../components/ui/Spinner";
import { Link } from "react-router-dom";
import { Button } from "../../components/ui/Button";

export default function MyProfilePage() {
  const q = useQuery({ queryKey: ["me-profile"], queryFn: meApi.profile });

  if (q.isLoading) return <Spinner />;

  // Catch the 404 (Admin has no employee record)
  if (q.isError || !q.data) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <h2 className="text-lg font-semibold text-ink-900">No Employee Profile Found</h2>
        <p className="mt-2 text-sm text-ink-500 max-w-md">
          Your login account is not linked to an Employee record. This is normal for the super-admin system account.
        </p>
        <Link to="/" className="mt-4">
          <Button variant="secondary">Back to Dashboard</Button>
        </Link>
      </div>
    );
  }

  const { employee, user } = q.data;

  // Safe initials fallback in case first/last name is missing
  const initials = `${(employee.first_name?.[0] ?? "")}${(employee.last_name?.[0] ?? "")}`.toUpperCase();

  const fields = [
    ["Employee code", employee.code],
    ["Job title", employee.job_title],
    ["Hire date", employee.hire_date],
    ["Salary", Number(employee.salary).toLocaleString()],
    ["Phone", employee.phone || "—"],
    ["Email", user.email],
    ["Role", user.role],
  ];

  return (
    <div className="space-y-5">
      <h1 className="text-xl font-semibold text-ink-900">My profile</h1>
      <div className="card p-5">
        <div className="mb-4 flex items-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-full bg-brand-100 text-base font-semibold text-brand-700">
            {initials || "?"}
          </div>
          <div>
            <p className="text-base font-semibold text-ink-900">
              {employee.first_name} {employee.last_name}
            </p>
            <p className="text-xs text-ink-500">{employee.job_title}</p>
          </div>
        </div>
        <dl className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          {fields.map(([k, v]) => (
            <div key={k} className="rounded-md bg-ink-50 px-3 py-2">
              <dt className="text-[11px] uppercase tracking-wide text-ink-500">{k}</dt>
              <dd className="text-sm text-ink-900 capitalize">{v}</dd>
            </div>
          ))}
        </dl>
      </div>
    </div>
  );
}