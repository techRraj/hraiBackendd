import { useState } from "react";
import { useParams, Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { ArrowLeft } from "lucide-react";
import { employeesApi } from "../api/employees";
import { Spinner } from "../components/ui/Spinner";
import { Badge } from "../components/ui/Badge";
import { DataTable } from "../components/ui/DataTable";

type Tab = "attendance" | "leave" | "payroll" | "balance";

export default function EmployeeDetailPage() {
  const { id } = useParams();
  const empId = Number(id);
  const [tab, setTab] = useState<Tab>("attendance");
  const q = useQuery({ queryKey: ["employee-overview", empId], queryFn: () => employeesApi.overview(empId), enabled: !!empId });

  if (q.isLoading) return <Spinner />;
  const d = q.data;

  const tabs: { key: Tab; label: string }[] = [
    { key: "attendance", label: "Attendance" },
    { key: "leave", label: "Leave" },
    { key: "payroll", label: "Payroll" },
    { key: "balance", label: "Leave balance" },
  ];

  return (
    <div className="space-y-5">
      <Link to="/employees" className="inline-flex items-center gap-1 text-sm text-ink-500 hover:text-ink-800">
        <ArrowLeft size={14} /> Back to employees
      </Link>

      <div className="card p-5">
        <div className="flex items-center gap-4">
          <div className="flex h-14 w-14 items-center justify-center rounded-full bg-brand-100 text-lg font-semibold text-brand-700">
            {d.employee.first_name[0]}{d.employee.last_name[0]}
          </div>
          <div>
            <p className="text-lg font-semibold text-ink-900">
              {d.employee.first_name} {d.employee.last_name}
            </p>
            <p className="text-sm text-ink-500">
              {d.employee.job_title} · {d.employee.employee_code}
            </p>
          </div>
        </div>
        <dl className="mt-4 grid grid-cols-2 gap-3 text-sm sm:grid-cols-4">
          <div><dt className="text-xs uppercase text-ink-500">Hire date</dt><dd>{d.employee.hire_date}</dd></div>
          <div><dt className="text-xs uppercase text-ink-500">Salary</dt><dd>{Number(d.employee.salary).toLocaleString()}</dd></div>
          <div><dt className="text-xs uppercase text-ink-500">Phone</dt><dd>{d.employee.phone || "—"}</dd></div>
          <div><dt className="text-xs uppercase text-ink-500">Department</dt><dd>{d.employee.department_id ?? "—"}</dd></div>
        </dl>
      </div>

      <div className="card">
        <div className="flex gap-1 border-b border-ink-200 px-2">
          {tabs.map((t) => (
            <button
              key={t.key}
              onClick={() => setTab(t.key)}
              className={`px-4 py-2.5 text-sm font-medium transition-colors ${
                tab === t.key
                  ? "border-b-2 border-brand-600 text-brand-700"
                  : "text-ink-500 hover:text-ink-800"
              }`}
            >{t.label}</button>
          ))}
        </div>

        <div className="p-2">
          {tab === "attendance" && (
            <DataTable
              columns={[
                { key: "work_date", header: "Date", sortable: true },
                { key: "status", header: "Status", sortable: true,
                  render: (r: any) => <Badge tone={r.status === "present" ? "green" : r.status === "absent" ? "red" : "yellow"}>{r.status}</Badge> },
              ]}
              rows={d.attendance}
            />
          )}
          {tab === "leave" && (
            <DataTable
              columns={[
                { key: "leave_type", header: "Type", sortable: true },
                { key: "start_date", header: "From", sortable: true },
                { key: "end_date", header: "To", sortable: true },
                { key: "status", header: "Status", sortable: true },
              ]}
              rows={d.leave}
            />
          )}
          {tab === "payroll" && (
            <DataTable
              columns={[
                { key: "year", header: "Year", sortable: true },
                { key: "month", header: "Month", sortable: true },
                { key: "net_salary", header: "Net", sortable: true, align: "right",
                  render: (r: any) => Number(r.net_salary).toLocaleString() },
                { key: "status", header: "Status", sortable: true },
              ]}
              rows={d.payrolls}
            />
          )}
          {tab === "balance" && (
            <div className="grid grid-cols-1 gap-3 p-3 sm:grid-cols-2">
              {d.balances.map((b: any) => (
                <div key={b.leave_type} className="rounded-md border border-ink-200 p-4">
                  <p className="text-xs uppercase text-ink-500">{b.leave_type}</p>
                  <p className="mt-1 text-2xl font-semibold text-ink-900">{b.remaining}
                    <span className="text-sm font-normal text-ink-500"> / {b.entitled}</span>
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}