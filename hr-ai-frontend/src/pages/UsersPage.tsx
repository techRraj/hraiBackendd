import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ShieldCheck } from "lucide-react";
import { usersApi } from "../api/users";
import { DataTable } from "../components/ui/DataTable";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Spinner } from "../components/ui/Spinner";
import type { Role, User } from "../types";

const roleTone: Record<string, any> = {
  admin: "red", hr: "blue", manager: "yellow", employee: "gray",
};

export default function UsersPage() {
  const qc = useQueryClient();
  const q = useQuery({ queryKey: ["users"], queryFn: usersApi.list });
  const upd = useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<User> }) => usersApi.update(id, data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["users"] }),
  });

  if (q.isLoading) return <Spinner />;

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-xl font-semibold text-ink-900">Users</h1>
        <p className="text-sm text-ink-500">Manage login accounts, roles and status.</p>
      </div>

      <div className="card">
        <DataTable
          columns={[
            { key: "full_name", header: "Name", sortable: true },
            { key: "email", header: "Email", sortable: true },
            { key: "role", header: "Role", sortable: true,
              render: (u: User) => <Badge tone={roleTone[u.role]}>{u.role}</Badge> },
            { key: "is_active", header: "Status", sortable: true,
              render: (u: User) => (
                <Badge tone={u.is_active ? "green" : "red"}>
                  {u.is_active ? "active" : "disabled"}
                </Badge>
              ) },
            { key: "actions", header: "", align: "right", render: (u: User) => (
              <div className="flex justify-end gap-2">
                <select
                  className="rounded border border-ink-200 px-2 py-1 text-xs"
                  value={u.role}
                  onChange={(e) => upd.mutate({ id: u.id, data: { role: e.target.value as Role } })}
                >
                  {["admin", "hr", "manager", "employee"].map((r) => (
                    <option key={r} value={r}>{r}</option>
                  ))}
                </select>
                <Button
                  variant={u.is_active ? "secondary" : "primary"}
                  onClick={() => upd.mutate({ id: u.id, data: { is_active: !u.is_active } })}
                >
                  {u.is_active ? "Disable" : "Enable"}
                </Button>
              </div>
            ) },
          ]}
          rows={q.data ?? []}
          empty={
            <div className="flex flex-col items-center gap-2 px-4 py-12 text-center text-sm text-ink-500">
              <ShieldCheck size={20} className="text-ink-300" />
              No users yet.
            </div>
          }
        />
      </div>
    </div>
  );
}