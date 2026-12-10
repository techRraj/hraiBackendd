import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { ScrollText } from "lucide-react";
import { auditApi } from "../api/audit";
import { DataTable } from "../components/ui/DataTable";
import { Input } from "../components/ui/Input";
import { Spinner } from "../components/ui/Spinner";
import { Badge } from "../components/ui/Badge";

const tone = (action: string) =>
  action.includes("create") ? "green" :
  action.includes("delete") ? "red" :
  action.includes("approve") || action.includes("paid") ? "blue" : "gray";

export default function AuditPage() {
  const [action, setAction] = useState("");
  const [actor, setActor] = useState("");
  const [page, setPage] = useState(1);

  const q = useQuery({
    queryKey: ["audit", page, action, actor],
    queryFn: () => auditApi.list({ page, size: 50, action: action || undefined, actor_email: actor || undefined }),
  });

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-xl font-semibold text-ink-900">Audit log</h1>
        <p className="text-sm text-ink-500">Every sensitive action is recorded here.</p>
      </div>

      <div className="card p-3">
        <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
          <Input placeholder="Filter by action (e.g. employee.create)" value={action} onChange={(e) => { setAction(e.target.value); setPage(1); }} />
          <Input placeholder="Filter by actor email" value={actor} onChange={(e) => { setActor(e.target.value); setPage(1); }} />
        </div>
      </div>

      <div className="card">
        {q.isLoading ? <Spinner /> : (
          <>
            <DataTable
              columns={[
                { key: "created_at", header: "When", sortable: true,
                  render: (r) => new Date(r.created_at).toLocaleString() },
                { key: "actor_email", header: "Actor", sortable: true },
                { key: "action", header: "Action", sortable: true,
                  render: (r) => <Badge tone={tone(r.action) as any}>{r.action}</Badge> },
                { key: "resource_type", header: "Resource", sortable: true,
                  render: (r) => `${r.resource_type}${r.resource_id ? ` #${r.resource_id}` : ""}` },
                { key: "detail", header: "Detail", render: (r) => (
                  <span className="block max-w-xs truncate font-mono text-xs text-ink-600" title={r.detail ?? ""}>
                    {r.detail || "—"}
                  </span>
                ) },
              ]}
              rows={q.data?.items ?? []}
              empty={<div className="flex flex-col items-center gap-2 px-4 py-12 text-center text-sm text-ink-500"><ScrollText size={20} className="text-ink-300" />No log entries yet.</div>}
            />
            <div className="flex items-center justify-between border-t border-ink-200 px-4 py-3 text-sm text-ink-500">
              <span>{q.data?.total} entries</span>
              <div className="flex gap-2">
                <button className="btn-secondary" disabled={page === 1} onClick={() => setPage(p => p - 1)}>Previous</button>
                <button className="btn-secondary" disabled={(q.data?.total ?? 0) <= page * 50} onClick={() => setPage(p => p + 1)}>Next</button>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}