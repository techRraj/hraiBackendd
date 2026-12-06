import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus, Search, Trash2, Users } from "lucide-react";
import { employeesApi } from "../api/employees";
import { departmentsApi } from "../api/departments";
import { apiErrorMessage } from "../api/client";
import { Button } from "../components/ui/Button";
import { Input } from "../components/ui/Input";
import { Modal } from "../components/ui/Modal";
import { Spinner } from "../components/ui/Spinner";
import { EmptyState } from "../components/ui/EmptyState";

export default function EmployeesPage() {
  const qc = useQueryClient();
  const [q, setQ] = useState("");
  const [page, setPage] = useState(1);
  const [open, setOpen] = useState(false);

  const employees = useQuery({
    queryKey: ["employees", page, q],
    queryFn: () => employeesApi.list({ page, size: 10, q }),
  });
  const departments = useQuery({ queryKey: ["departments"], queryFn: departmentsApi.list });

  const remove = useMutation({
    mutationFn: employeesApi.remove,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["employees"] }),
  });

  const create = useMutation({
    mutationFn: employeesApi.create,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["employees"] });
      setOpen(false);
    },
  });

  const [form, setForm] = useState({
    email: "", password: "Password123!", first_name: "", last_name: "",
    job_title: "", hire_date: new Date().toISOString().slice(0, 10), salary: 0,
    department_id: undefined as number | undefined, phone: "",
  });

  return (
    <div className="space-y-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-xl font-semibold text-ink-900">Employees</h1>
          <p className="text-sm text-ink-500">Manage your team directory.</p>
        </div>
        <Button onClick={() => setOpen(true)}>
          <Plus size={16} /> Add employee
        </Button>
      </div>

      <div className="card">
        <div className="flex items-center gap-2 border-b border-ink-200 p-3">
          <Search size={16} className="text-ink-400" />
          <input
            className="w-full bg-transparent text-sm outline-none placeholder:text-ink-400"
            placeholder="Search by name or code…"
            value={q}
            onChange={(e) => { setQ(e.target.value); setPage(1); }}
          />
        </div>

        {employees.isLoading ? (
          <Spinner />
        ) : employees.data && employees.data.items.length === 0 ? (
          <EmptyState
            icon={<Users size={20} />}
            title="No employees yet"
            description="Add your first employee to get started."
            action={<Button onClick={() => setOpen(true)}><Plus size={16}/>Add employee</Button>}
          />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-ink-50 text-left text-xs uppercase text-ink-500">
                <tr>
                  <th className="px-4 py-3">Code</th>
                  <th className="px-4 py-3">Name</th>
                  <th className="px-4 py-3">Title</th>
                  <th className="hidden px-4 py-3 md:table-cell">Hired</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody>
                {employees.data?.items.map((emp) => (
                  <tr key={emp.id} className="border-t border-ink-100">
                    <td className="px-4 py-3 font-mono text-xs text-ink-600">{emp.employee_code}</td>
                    <td className="px-4 py-3 font-medium text-ink-900">{emp.first_name} {emp.last_name}</td>
                    <td className="px-4 py-3 text-ink-600">{emp.job_title}</td>
                    <td className="hidden px-4 py-3 text-ink-600 md:table-cell">{emp.hire_date}</td>
                    <td className="px-4 py-3 text-right">
                      <Button
                        variant="ghost"
                        onClick={() => { if (confirm("Delete this employee?")) remove.mutate(emp.id); }}
                      >
                        <Trash2 size={15} />
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        <div className="flex items-center justify-between border-t border-ink-200 px-4 py-3 text-sm text-ink-500">
          <span>{employees.data?.total ?? 0} total</span>
          <div className="flex gap-2">
            <Button variant="secondary" disabled={page === 1} onClick={() => setPage((p) => p - 1)}>Previous</Button>
            <Button
              variant="secondary"
              disabled={!!employees.data && page * 10 >= employees.data.total}
              onClick={() => setPage((p) => p + 1)}
            >Next</Button>
          </div>
        </div>
      </div>

      <Modal
        open={open}
        onClose={() => setOpen(false)}
        title="Add employee"
        footer={
          <>
            <Button variant="secondary" onClick={() => setOpen(false)}>Cancel</Button>
            <Button
              loading={create.isPending}
              onClick={() => create.mutate({ ...form, salary: Number(form.salary) })}
            >Create</Button>
          </>
        }
      >
        {create.isError && (
          <p className="mb-3 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
            {apiErrorMessage(create.error)}
          </p>
        )}
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <Input label="First name" value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} />
          <Input label="Last name" value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} />
          <Input label="Email" type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <Input label="Password" type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
          <Input label="Job title" value={form.job_title} onChange={(e) => setForm({ ...form, job_title: e.target.value })} />
          <Input label="Hire date" type="date" value={form.hire_date} onChange={(e) => setForm({ ...form, hire_date: e.target.value })} />
          <Input label="Salary" type="number" value={form.salary} onChange={(e) => setForm({ ...form, salary: Number(e.target.value) })} />
          <div>
            <label className="label">Department</label>
            <select
              className="input"
              value={form.department_id ?? ""}
              onChange={(e) => setForm({ ...form, department_id: e.target.value ? Number(e.target.value) : undefined })}
            >
              <option value="">None</option>
              {departments.data?.map((d) => (
                <option key={d.id} value={d.id}>{d.name}</option>
              ))}
            </select>
          </div>
        </div>
      </Modal>
    </div>
  );
}