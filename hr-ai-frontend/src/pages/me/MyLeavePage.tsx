// src/pages/MyLeavePage.tsx
import { useQuery } from "@tanstack/react-query";
import { meApi } from "../../api/me";
import { Spinner } from "../../components/ui/Spinner";
import { Link } from "react-router-dom";
import { Button } from "../../components/ui/Button";
import { Badge } from "../../components/ui/Badge";

interface LeaveRecord {
  id: number;
  leave_type: string;
  start_date: string;
  end_date: string;
  status: "pending" | "approved" | "rejected";
}

export default function MyLeavePage() {
  const q = useQuery<LeaveRecord[]>({ 
    queryKey: ["me-leave"], 
    queryFn: meApi.leaves 
  });

  if (q.isLoading) return <Spinner />;

  // Exact same isError guard as MyProfilePage
  if (q.isError || !q.data) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <h2 className="text-lg font-semibold text-ink-900">No Leave Records Found</h2>
        <p className="mt-2 text-sm text-ink-500 max-w-md">
          Your login account is not linked to an Employee record. This is normal for the super-admin system account.
        </p>
        <Link to="/" className="mt-4">
          <Button variant="secondary">Back to Dashboard</Button>
        </Link>
      </div>
    );
  }

  const leaves = q.data;

  return (
    <div className="space-y-5">
      <h1 className="text-xl font-semibold text-ink-900">My leave</h1>
      <div className="card p-5">
        {leaves.length === 0 ? (
          <p className="text-sm text-ink-500">No leave requests yet.</p>
        ) : (
          <ul className="divide-y divide-ink-100">
            {leaves.map((l) => (
              <li key={l.id} className="flex items-center justify-between py-3">
                <div>
                  <p className="text-sm font-medium text-ink-900">{l.leave_type}</p>
                  <p className="text-xs text-ink-500">{l.start_date} → {l.end_date}</p>
                </div>
                <Badge tone={l.status === "approved" ? "green" : l.status === "rejected" ? "red" : "yellow"}>
                  {l.status}
                </Badge>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}