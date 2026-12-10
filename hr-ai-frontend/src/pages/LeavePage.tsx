import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, X, ClipboardList } from "lucide-react";
import { leaveApi } from "../api/leave";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Spinner } from "../components/ui/Spinner";
import { EmptyState } from "../components/ui/EmptyState";
import { ExportButton } from "../components/ui/ExportButton";
import { DataTable } from "../components/ui/DataTable";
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
            <DataTable
  columns={[
    { key: "employee_id", header: "Employee", sortable: true, render: (r) => `#${r.employee_id}` },
    { key: "leave_type", header: "Type", sortable: true,
      render: (r) => <span className="capitalize">{r.leave_type}</span> },
    { key: "start_date", header: "From", sortable: true },
    { key: "end_date", header: "To", sortable: true },
    { key: "status", header: "Status", sortable: true,
      render: (r) => <Badge tone={tone(r.status) as any}>{r.status}</Badge> },
    { key: "actions", header: "", align: "right", render: (r) =>
      r.status === "pending" ? (
        <div className="flex justify-end gap-2">
          <Button variant="secondary" onClick={() => decide.mutate({ id: r.id, status: "approved" })}>
            <Check size={14} /> Approve
          </Button>
          <Button variant="danger" onClick={() => decide.mutate({ id: r.id, status: "rejected" })}>
            <X size={14} /> Reject
          </Button>
        </div>
      ) : null },
  ]}
  rows={list.data?.items ?? []}
  empty={<EmptyState icon={<ClipboardList size={20} />} title="No leave requests" />}
/>
          </div>
        )}
        <ExportButton path="/leave/export/excel" filename="leave_requests.xlsx" />
      </div>
    </div>
  );
}

