import { useQuery } from "@tanstack/react-query";
import { meApi } from "../../api/me";
import { Spinner } from "../../components/ui/Spinner";
import { Link } from "react-router-dom";
import { Button } from "../../components/ui/Button";
import { Badge } from "../../components/ui/Badge";

interface AttendanceRecord {
  id: number;
  work_date: string;
  check_in: string | null;
  check_out: string | null;
  status: "present" | "absent" | "late" | "leave";
}

export default function MyAttendancePage() {
  const q = useQuery<AttendanceRecord[]>({ queryKey: ["me-attendance"], queryFn: meApi.attendance });

  if (q.isLoading) return <Spinner />;

  if (q.isError || !q.data) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <h2 className="text-lg font-semibold text-ink-900">No Attendance Records Found</h2>
        <p className="mt-2 text-sm text-ink-500 max-w-md">
          Your login account is not linked to an Employee record. This is normal for the super-admin system account.
        </p>
        <Link to="/" className="mt-4"><Button variant="secondary">Back to Dashboard</Button></Link>
      </div>
    );
  }

  const attendance = q.data;

  return (
    <div className="space-y-5">
      <h1 className="text-xl font-semibold text-ink-900">My attendance</h1>
      <div className="card p-5">
        {attendance.length === 0 ? (
          <p className="text-sm text-ink-500">No attendance records yet.</p>
        ) : (
          <ul className="divide-y divide-ink-100">
            {attendance.map((a) => (
              <li key={a.id} className="flex items-center justify-between py-3">
                <div>
                  <p className="text-sm font-medium text-ink-900">{a.work_date}</p>
                  <p className="text-xs text-ink-500">
                    {a.check_in ?? "—"} → {a.check_out ?? "—"}
                  </p>
                </div>
                <Badge tone={a.status === "present" ? "green" : a.status === "absent" ? "red" : "yellow"}>
                  {a.status}
                </Badge>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}