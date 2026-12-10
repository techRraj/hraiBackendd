import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {  Plus } from "lucide-react";
import { payrollApi } from "../api/payroll";
import { employeesApi } from "../api/employees";
import { Button } from "../components/ui/Button";
import { Input } from "../components/ui/Input";
import { Modal } from "../components/ui/Modal";
import { Spinner } from "../components/ui/Spinner";
import { Badge } from "../components/ui/Badge";
import { apiErrorMessage } from "../api/client";
import { reportsApi } from "../api/reports";
import { ExportButton } from "../components/ui/ExportButton";
export default function PayrollPage() {
  const qc = useQueryClient();
  const [empId, setEmpId] = useState<number | undefined>();
  const [open, setOpen] = useState(false);
  const now = new Date();
  const [form, setForm] = useState({
    year: now.getFullYear(), month: now.getMonth() + 1,
    base_salary: 0, bonus: 0, deductions: 0,
  });

  const employees = useQuery({ queryKey: ["employees", 1, ""], queryFn: () => employeesApi.list({ size: 100 }) });
  const rows = useQuery({ queryKey: ["payroll", empId], queryFn: () => payrollApi.listFor(empId!), enabled: !!empId });

  const create = useMutation({
    mutationFn: payrollApi.create,
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["payroll", empId] }); setOpen(false); },
  });
  const markPaid = useMutation({
    mutationFn: payrollApi.markPaid,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["payroll", empId] }),
  });
function DeptSalaryTable() {
  const q = useQuery({ queryKey: ["dept-salary"], queryFn: reportsApi.departmentSalary });
  if (q.isLoading) return <Spinner />;
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead className="text-left text-xs uppercase text-ink-500">
          <tr>
            <th className="py-2">Department</th>
            <th className="py-2">People</th>
            <th className="py-2 text-right">Total</th>
            <th className="py-2 text-right">Average</th>
          </tr>
        </thead>
        <tbody>
          {q.data?.map((r) => (
            <tr key={r.department_name} className="border-t border-ink-100">
              <td className="py-2">{r.department_name}</td>
              <td className="py-2 text-ink-600">{r.employee_count}</td>
              <td className="py-2 text-right">{r.total_salary.toLocaleString()}</td>
              <td className="py-2 text-right text-ink-600">{r.average_salary.toLocaleString()}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
  return (
    <div className="space-y-5">
      <div className="card p-5">
  <div className="mb-3 flex items-center justify-between">
    <p className="text-sm font-semibold text-ink-900">Department salary summary</p>
    <ExportButton path="/payroll/export/excel" filename="payroll.xlsx" />
  </div>
  <DeptSalaryTable />
</div>
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-xl font-semibold text-ink-900">Payroll</h1>
          <p className="text-sm text-ink-500">Generate and review monthly payroll.</p>
        </div>
        <Button onClick={() => setOpen(true)} disabled={!empId}><Plus size={16} /> New payroll run</Button>
      </div>

      <div className="card p-4">
        <label className="label">Select employee</label>
        <select className="input max-w-sm" value={empId ?? ""} onChange={(e) => setEmpId(e.target.value ? Number(e.target.value) : undefined)}>
          <option value="">Choose…</option>
          {employees.data?.items.map((e) => (
            <option key={e.id} value={e.id}>{e.employee_code} — {e.first_name} {e.last_name}</option>
          ))}
        </select>
      </div>

      <div className="card">
        {!empId ? (
          <div className="px-4 py-12 text-center text-sm text-ink-500">Select an employee to view payroll.</div>
        ) : rows.isLoading ? <Spinner /> : rows.data?.length === 0 ? (
          <div className="px-4 py-12 text-center text-sm text-ink-500">No payroll records yet.</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-ink-50 text-left text-xs uppercase text-ink-500">
                <tr>
                  <th className="px-4 py-3">Period</th>
                  <th className="px-4 py-3">Base</th>
                  <th className="px-4 py-3">Bonus</th>
                  <th className="px-4 py-3">Deductions</th>
                  <th className="px-4 py-3">Net</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3 text-right"></th>
                </tr>
              </thead>
              <tbody>
                {rows.data?.map((p) => (
                  <tr key={p.id} className="border-t border-ink-100">
                    <td className="px-4 py-3">{p.year}-{String(p.month).padStart(2, "0")}</td>
                    <td className="px-4 py-3">{p.base_salary}</td>
                    <td className="px-4 py-3">{p.bonus}</td>
                    <td className="px-4 py-3">{p.deductions}</td>
                    <td className="px-4 py-3 font-medium">{p.net_salary}</td>
                    <td className="px-4 py-3"><Badge tone={p.status === "paid" ? "green" : "yellow"}>{p.status}</Badge></td>
                    <td className="px-4 py-3 text-right">
                      {p.status !== "paid" && (
                        <Button variant="secondary" onClick={() => markPaid.mutate(p.id)}>Mark paid</Button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <Modal open={open} onClose={() => setOpen(false)} title="New payroll run"
        footer={<>
          <Button variant="secondary" onClick={() => setOpen(false)}>Cancel</Button>
          <Button loading={create.isPending} onClick={() => create.mutate({ employee_id: empId!, ...form })}>Create</Button>
        </>}>
        {create.isError && (
          <p className="mb-3 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
            {apiErrorMessage(create.error)}
          </p>
        )}
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <Input label="Year" type="number" value={form.year} onChange={(e) => setForm({ ...form, year: Number(e.target.value) })} />
          <Input label="Month" type="number" min={1} max={12} value={form.month} onChange={(e) => setForm({ ...form, month: Number(e.target.value) })} />
          <Input label="Base salary" type="number" value={form.base_salary} onChange={(e) => setForm({ ...form, base_salary: Number(e.target.value) })} />
          <Input label="Bonus" type="number" value={form.bonus} onChange={(e) => setForm({ ...form, bonus: Number(e.target.value) })} />
          <Input label="Deductions" type="number" value={form.deductions} onChange={(e) => setForm({ ...form, deductions: Number(e.target.value) })} />
        </div>
      </Modal>
    </div>
  );
}