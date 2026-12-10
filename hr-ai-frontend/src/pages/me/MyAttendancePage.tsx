import { useQuery } from "@tanstack/react-query";
import { meApi } from "../../api/me";
import { Spinner } from "../../components/ui/Spinner";
import { Badge } from "../../components/ui/Badge";

export default function MyAttendancePage() {
  const q = useQuery({ queryKey: ["me-attendance"], queryFn: meApi.attendance });
  if (q.isLoading) return <Spinner />;
  return (
    <div className="space-y-5">
      <h1 className="text-xl font-semibold text-ink-900">My attendance</h1>
      <div className="card">
        {q.data?.length === 0 ? (
          <p className="px-4 py-12 text-center text-sm text-ink-500">No attendance records yet.</p>
        ) : (
          <table className="w-full text-sm">
            <thead className="bg-ink-50 text-left text-xs uppercase text-ink-500">
              <tr>
                <th className="px-4 py-3">Date</th>
                <th className="px-4 py-3">Check-in</th>
                <th className="px-4 py-3">Check-out</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody>
              {q.data?.map((r) => (
                <tr key={r.id} className="border-t border-ink-100">
                  <td className="px-4 py-3">{r.work_date}</td>
                  <td className="px-4 py-3">{r.check_in ? new Date(r.check_in).toLocaleTimeString() : "—"}</td>
                  <td className="px-4 py-3">{r.check_out ? new Date(r.check_out).toLocaleTimeString() : "—"}</td>
                  <td className="px-4 py-3">
                    <Badge tone={r.status === "present" ? "green" : r.status === "absent" ? "red" : "yellow"}>
                      {r.status}
                    </Badge>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}