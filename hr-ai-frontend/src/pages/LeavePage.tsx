import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, X, ClipboardList } from "lucide-react";
import { leaveApi } from "../api/leave";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Spinner } from "../components/ui/Spinner";
import { EmptyState } from "../components/ui/EmptyState";

const tone = (s: string) => s === "approved" ? "green" : s === "rejected" ? "red" : s === "pending" ? "yellow" : "gray";

export default function LeavePage() {
  const qc = useQueryClient();
  const list = useQuery({ queryKey: ["leave"], queryFn: () => leaveApi.list({ size: 50 }) });

  const decide = useMutation({
    mutationFn: ({ id, status }: { id: number; status: string }) => leaveApi.decide(id, status),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["leave"] }),
  });

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-xl font-semibold text-ink-900">Leave requests</h1>
        <p className="text-sm text-ink-500">Review and approve employee leave.</p>
      </div>

      <div className="card">
        {list.isLoading ? (
          <Spinner />
        ) : list.data?.items.length === 0 ? (
          <EmptyState icon={<ClipboardList size={20} />} title="No leave requests" description="Requests will appear here once employees submit them." />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-ink-50 text-left text-xs uppercase text-ink-500">
                <tr>
                  <th className="px-4 py-3">Employee</th>
                  <th className="px-4 py-3">Type</th>
                  <th className="px-4 py-3">Dates</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody>
                {list.data?.items.map((r) => (
                  <tr key={r.id} className="border-t border-ink-100">
                    <td className="px-4 py-3">#{r.employee_id}</td>
                    <td className="px-4 py-3 capitalize">{r.leave_type}</td>
                    <td className="px-4 py-3">{r.start_date} → {r.end_date}</td>
                    <td className="px-4 py-3"><Badge tone={tone(r.status) as any}>{r.status}</Badge></td>
                    <td className="px-4 py-3 text-right">
                      {r.status === "pending" && (
                        <div className="flex justify-end gap-2">
                          <Button variant="secondary" onClick={() => decide.mutate({ id: r.id, status: "approved" })}>
                            <Check size={14} /> Approve
                          </Button>
                          <Button variant="danger" onClick={() => decide.mutate({ id: r.id, status: "rejected" })}>
                            <X size={14} /> Reject
                          </Button>
                        </div>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

