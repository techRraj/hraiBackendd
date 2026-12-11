// src/pages/DashboardPage.tsx
import { useQuery } from "@tanstack/react-query";
import { Users, Building2, ClipboardList, Wallet, CalendarCheck } from "lucide-react";
import { reportsApi } from "../api/reports";
import { Spinner } from "../components/ui/Spinner";
import { Badge } from "../components/ui/Badge";

function Stat({ label, value, icon: Icon }: { label: string; value: string | number; icon: React.ElementType }) {
  return (
    <div className="card p-5">
      <div className="flex items-center justify-between">
        <p className="text-sm text-ink-500">{label}</p>
        <span className="rounded-md bg-ink-100 p-2 text-ink-600"><Icon size={16} strokeWidth={1.8} /></span>
      </div>
      <p className="mt-2 text-2xl font-semibold text-ink-900">{value}</p>
    </div>
  );
}

export default function DashboardPage() {
  const kpi = useQuery({ queryKey: ["dashboard-kpi"], queryFn: reportsApi.dashboard });
  const depts = useQuery({ queryKey: ["dept-salary"], queryFn: reportsApi.departmentSalary });

  // ✅ FIX: Handle loading and error states before accessing data
  if (kpi.isLoading || depts.isLoading) return <Spinner />;
  
  if (kpi.isError || !kpi.data) {
    return (
      <div className="p-6 text-center text-red-600">
        <h2 className="text-lg font-semibold">Failed to load dashboard</h2>
        <p>Please check your connection or permissions.</p>
      </div>
    );
  }

  const d = kpi.data;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-ink-900">Dashboard</h1>
        <p className="text-sm text-ink-500">Organisation-wide overview.</p>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Stat label="Employees" value={d.total_employees} icon={Users} />
        <Stat label="Departments" value={d.total_departments} icon={Building2} />
        <Stat label="Pending leave" value={d.pending_leave} icon={ClipboardList} />
        <Stat label="Payroll this month" value={`₹${d.payroll_total_this_month.toLocaleString()}`} icon={Wallet} />
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
        <div className="card p-5">
          <div className="flex items-center justify-between">
            <p className="text-sm text-ink-500">Attendance today</p>
            <CalendarCheck size={16} className="text-ink-400" />
          </div>
          <div className="mt-3 flex gap-4">
            <div>
              <p className="text-xs text-ink-500">Present</p>
              <p className="text-lg font-semibold text-emerald-600">{d.attendance_present_today}</p>
            </div>
            <div>
              <p className="text-xs text-ink-500">Absent</p>
              <p className="text-lg font-semibold text-red-600">{d.attendance_absent_today}</p>
            </div>
          </div>
        </div>

        <div className="card p-5 lg:col-span-2">
          <div className="mb-3 flex items-center justify-between">
            <p className="text-sm font-semibold text-ink-900">Salary by department</p>
            <Badge tone="blue">{depts.data?.length ?? 0} depts</Badge>
          </div>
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
                {depts.data?.map((row) => (
                  <tr key={row.department_name} className="border-t border-ink-100">
                    <td className="py-2 text-ink-800">{row.department_name}</td>
                    <td className="py-2 text-ink-600">{row.employee_count}</td>
                    <td className="py-2 text-right text-ink-800">{row.total_salary.toLocaleString()}</td>
                    <td className="py-2 text-right text-ink-600">{row.average_salary.toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}