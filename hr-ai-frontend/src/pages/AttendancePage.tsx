import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CalendarCheck, Plus } from "lucide-react";
import { attendanceApi } from "../api/attendance";
import { employeesApi } from "../api/employees";
import { Button } from "../components/ui/Button";
import { Input } from "../components/ui/Input";
import { Modal } from "../components/ui/Modal";
import { Spinner } from "../components/ui/Spinner";
import { Badge } from "../components/ui/Badge";
import { apiErrorMessage } from "../api/client";

export default function AttendancePage() {
  const qc = useQueryClient();
  const [empId, setEmpId] = useState<number | undefined>();
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({ work_date: new Date().toISOString().slice(0, 10), status: "present", note: "" });

  const employees = useQuery({ queryKey: ["employees", 1, ""], queryFn: () => employeesApi.list({ size: 100 }) });
  const rows = useQuery({
    queryKey: ["attendance", empId],
    queryFn: () => attendanceApi.listFor(empId!),
    enabled: !!empId,
  });

  const create = useMutation({
    mutationFn: attendanceApi.create,
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["attendance", empId] }); setOpen(false); },
  });

  return (
    <div className="space-y-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-xl font-semibold text-ink-900">Attendance</h1>
          <p className="text-sm text-ink-500">Track daily attendance per employee.</p>
        </div>
        <Button onClick={() => setOpen(true)} disabled={!empId}><Plus size={16} /> Mark attendance</Button>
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
          <div className="px-4 py-12 text-center text-sm text-ink-500">Select an employee to view attendance.</div>
        ) : rows.isLoading ? (
          <Spinner />
        ) : rows.data && rows.data.length === 0 ? (
          <div className="px-4 py-12 text-center text-sm text-ink-500">
            No attendance records for this employee yet.
          </div>
        ) : (
          <div className="overflow-x-auto">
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
                {rows.data?.map((r) => (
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
          </div>
        )}
      </div>

      <Modal open={open} onClose={() => setOpen(false)} title="Mark attendance"
        footer={<>
          <Button variant="secondary" onClick={() => setOpen(false)}>Cancel</Button>
          <Button loading={create.isPending} onClick={() => create.mutate({ employee_id: empId!, ...form })}>Save</Button>
        </>}>
        {create.isError && (
          <p className="mb-3 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
            {apiErrorMessage(create.error)}
          </p>
        )}
        <div className="space-y-3">
          <Input label="Date" type="date" value={form.work_date} onChange={(e) => setForm({ ...form, work_date: e.target.value })} />
          <div>
            <label className="label">Status</label>
            <select className="input" value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })}>
              <option value="present">Present</option>
              <option value="absent">Absent</option>
              <option value="late">Late</option>
              <option value="leave">Leave</option>
            </select>
          </div>
          <Input label="Note" value={form.note} onChange={(e) => setForm({ ...form, note: e.target.value })} />
        </div>
      </Modal>
    </div>
  );
}