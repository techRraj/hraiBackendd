// frontend/src/pages/EmployeesPage.tsx
import { useState } from "react";
import { Link } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus, Search, Trash2, Upload, Users } from "lucide-react";

import { employeesApi } from "../api/employees";
import { departmentsApi } from "../api/departments";
import { apiErrorMessage } from "../api/client";

import { Button } from "../components/ui/Button";
import { Input } from "../components/ui/Input";
import { Modal } from "../components/ui/Modal";
import { Spinner } from "../components/ui/Spinner";
import { EmptyState } from "../components/ui/EmptyState";
import { ExportButton } from "../components/ui/ExportButton";
import { DataTable } from "../components/ui/DataTable";
import { ImportEmployeesModal } from "../components/ImportEmployeesModal";

type Role = "admin" | "manager" | "employee";

export default function EmployeesPage() {
  const qc = useQueryClient();

  const [q, setQ] = useState("");
  const [page, setPage] = useState(1);
  const [open, setOpen] = useState(false);
  const [importOpen, setImportOpen] = useState(false);

  const employees = useQuery({
    queryKey: ["employees", page, q],
    queryFn: () => employeesApi.list({ page, size: 10, q }),
  });

  const departments = useQuery({
    queryKey: ["departments"],
    queryFn: departmentsApi.list,
  });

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

  // ✅ Production-ready defaults: empty strings instead of 0, today's date in YYYY-MM-DD
  const [form, setForm] = useState({
    email: "",
    password: "",
    first_name: "",
    last_name: "",
    job_title: "",
    hire_date: new Date().toISOString().slice(0, 10),
    salary: "" as string | number,
    department_id: undefined as number | undefined,
    phone: "",
    role: "employee" as Role, // ✅ NEW: Default to employee for safety
  });

  const resetForm = () => {
    setForm({
      email: "",
      password: "",
      first_name: "",
      last_name: "",
      job_title: "",
      hire_date: new Date().toISOString().slice(0, 10),
      salary: "",
      department_id: undefined,
      phone: "",
      role: "employee",
    });
  };

  const handleCreate = () => {
    create.mutate({
      ...form,
      salary: form.salary === "" ? 0 : Number(form.salary),
    });
  };

  const handleClose = () => {
    setOpen(false);
    resetForm();
  };

  return (
    <div className="space-y-5">
      {/* Header */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-xl font-semibold text-ink-900">Employees</h1>
          <p className="text-sm text-ink-500">Manage your team directory.</p>
        </div>
        <div className="flex gap-2">
          <Button variant="secondary" onClick={() => setImportOpen(true)}>
            <Upload size={15} /> Import CSV
          </Button>
          <ExportButton path="/employees/export/excel" filename="employees.xlsx" />
          <Button onClick={() => setOpen(true)}>
            <Plus size={16} /> Add Employee
          </Button>
        </div>
      </div>

      {/* Search + Table Card */}
      <div className="card">
        <div className="flex items-center gap-2 border-b border-ink-200 p-3">
          <Search size={16} className="text-ink-400" />
          <input
            className="w-full bg-transparent text-sm outline-none placeholder:text-ink-400"
            placeholder="Search by name or code..."
            value={q}
            onChange={(e) => {
              setQ(e.target.value);
              setPage(1);
            }}
          />
        </div>

        {employees.isLoading ? (
          <div className="py-12"><Spinner /></div>
        ) : employees.data?.items.length === 0 ? (
          <EmptyState
            icon={<Users size={20} />}
            title="No employees yet"
            description="Add your first employee to get started."
            action={
              <Button onClick={() => setOpen(true)}>
                <Plus size={16} /> Add Employee
              </Button>
            }
          />
        ) : (
          <div className="overflow-x-auto">
            <DataTable
              columns={[
                {
                  key: "employee_code",
                  header: "Code",
                  sortable: true,
                  render: (e) => (
                    <span className="font-mono text-xs text-ink-600">{e.employee_code}</span>
                  ),
                },
                {
                  key: "name",
                  header: "Name",
                  sortable: true,
                  sortValue: (e) => `${e.first_name} ${e.last_name}`,
                  render: (e) => (
                    <Link to={`/employees/${e.id}`} className="font-medium text-brand-700 hover:underline">
                      {e.first_name} {e.last_name}
                    </Link>
                  ),
                },
                { key: "job_title", header: "Title", sortable: true },
                { key: "hire_date", header: "Hired", sortable: true, render: (e) => e.hire_date },
                {
                  key: "actions",
                  header: "",
                  align: "right",
                  render: (e) => (
                    <Button
                      variant="ghost"
                      onClick={() => confirm("Delete this employee?") && remove.mutate(e.id)}
                    >
                      <Trash2 size={15} />
                    </Button>
                  ),
                },
              ]}
              rows={employees.data?.items ?? []}
              empty={
                <EmptyState icon={<Users size={20} />} title="No employees yet" description="Add your first employee." />
              }
            />
          </div>
        )}

        {/* Pagination */}
        <div className="flex items-center justify-between border-t border-ink-200 px-4 py-3 text-sm text-ink-500">
          <span>{employees.data?.total ?? 0} total</span>
          <div className="flex gap-2">
            <Button variant="secondary" disabled={page === 1} onClick={() => setPage((p) => p - 1)}>
              Previous
            </Button>
            <Button
              variant="secondary"
              disabled={!!employees.data && page * 10 >= employees.data.total}
              onClick={() => setPage((p) => p + 1)}
            >
              Next
            </Button>
          </div>
        </div>
      </div>

      {/* Modals */}
      <ImportEmployeesModal open={importOpen} onClose={() => setImportOpen(false)} />

      <Modal open={open} onClose={handleClose} title="Add Employee" footer={
        <>
          <Button variant="secondary" onClick={handleClose}>Cancel</Button>
          <Button loading={create.isPending} onClick={handleCreate}>Create</Button>
        </>
      }>
        {create.isError && (
          <p className="mb-3 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
            {apiErrorMessage(create.error)}
          </p>
        )}

        {/* ✅ Improved grid spacing & added Role dropdown */}
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <Input label="First Name" value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} />
          <Input label="Last Name" value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} />
          <Input label="Email" type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <Input label="Password" type="password" placeholder="Leave blank to auto-generate" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
          <Input label="Job Title" value={form.job_title} onChange={(e) => setForm({ ...form, job_title: e.target.value })} />
          <Input label="Hire Date" type="date" value={form.hire_date} onChange={(e) => setForm({ ...form, hire_date: e.target.value })} />
          <Input label="Salary" type="number" min="0" placeholder="0" value={form.salary} onChange={(e) => setForm({ ...form, salary: e.target.value })} />
          <Input label="Phone" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />

          {/* ✅ NEW: Role Dropdown */}
          <div>
            <label className="label">Role</label>
            <select
              className="input"
              value={form.role}
              onChange={(e) => setForm({ ...form, role: e.target.value as Role })}
            >
              <option value="employee">Employee</option>
              <option value="manager">Manager</option>
              <option value="admin">Admin</option>
            </select>
          </div>

          {/* Department */}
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