import { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
// import { api, apiErrorMessage } from "../api/client";
import { api, apiErrorMessage } from "../../api/client";
// import { Button } from "../components/ui/Button";
import{Button} from "../../components/ui/Button";
import { Input } from "../../components/ui/Input";
import { Spinner } from "../../components/ui/Spinner";

interface Settings {
  org_name: string;
  working_days_per_week: number;
  annual_leave_days: number;
  sick_leave_days: number;
  payroll_currency: string;
}

export default function SettingsPage() {
  const qc = useQueryClient();
  const q = useQuery({ queryKey: ["settings"], queryFn: () => api.get<Settings>("/settings/").then(r => r.data) });
  const [form, setForm] = useState<Settings | null>(null);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);

  useEffect(() => { if (q.data) setForm(q.data); }, [q.data]);

  const save = useMutation({
    mutationFn: () => api.patch<Settings>("/settings/", form).then(r => r.data),
    onSuccess: (data) => {
      setForm(data);
      qc.invalidateQueries({ queryKey: ["settings"] });
      setMsg({ ok: true, text: "Settings saved." });
    },
    onError: (e) => setMsg({ ok: false, text: apiErrorMessage(e) }),
  });

  if (q.isLoading || !form) return <Spinner />;

  const set = <K extends keyof Settings>(k: K, v: Settings[K]) => setForm({ ...form, [k]: v });

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-xl font-semibold text-ink-900">Settings</h1>
        <p className="text-sm text-ink-500">Organisation-wide defaults.</p>
      </div>

      <div className="card p-5">
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <Input label="Organisation name" value={form.org_name} onChange={(e) => set("org_name", e.target.value)} />
          <Input label="Working days / week" type="number" value={form.working_days_per_week} onChange={(e) => set("working_days_per_week", Number(e.target.value))} />
          <Input label="Annual leave days" type="number" value={form.annual_leave_days} onChange={(e) => set("annual_leave_days", Number(e.target.value))} />
          <Input label="Sick leave days" type="number" value={form.sick_leave_days} onChange={(e) => set("sick_leave_days", Number(e.target.value))} />
          <Input label="Currency" value={form.payroll_currency} onChange={(e) => set("payroll_currency", e.target.value.toUpperCase())} />
        </div>
        {msg && (
          <p className={`mt-3 rounded-md px-3 py-2 text-sm ${msg.ok ? "bg-emerald-50 text-emerald-700" : "bg-red-50 text-red-700"}`}>
            {msg.text}
          </p>
        )}
        <Button className="mt-3" loading={save.isPending} onClick={() => save.mutate()}>Save changes</Button>
      </div>

      <p className="text-xs text-ink-500">
        Annual and sick leave values above are applied to <strong>new</strong> employees and any employee who
        has not yet had a leave balance created for the current year. Existing balances are not modified.
      </p>
    </div>
  );
}