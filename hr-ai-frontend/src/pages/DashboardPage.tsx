import { useQuery } from "@tanstack/react-query";
import { Users, Building2, ClipboardList, Wallet } from "lucide-react";
import { employeesApi } from "../api/employees";
import { leaveApi } from "../api/leave";
import { departmentsApi } from "../api/departments";
import { Spinner } from "../components/ui/Spinner";
import { Badge } from "../components/ui/Badge";

function Stat({
  label,
  value,
  icon: Icon,
}: {
  label: string;
  value: string | number;
  icon: React.ElementType;
}) {
  return (
    <div className="card p-5">
      <div className="flex items-center justify-between">
        <p className="text-sm text-ink-500">{label}</p>
        <span className="rounded-md bg-ink-100 p-2 text-ink-600">
          <Icon size={16} strokeWidth={1.8} />
        </span>
      </div>
      <p className="mt-2 text-2xl font-semibold text-ink-900">{value}</p>
    </div>
  );
}

export default function DashboardPage() {
  const employees = useQuery({ queryKey: ["employees", 1], queryFn: () => employeesApi.list({ size: 1 }) });
  const leave = useQuery({ queryKey: ["leave", "pending"], queryFn: () => leaveApi.list({ size: 1, status: "pending" }) });
  const departments = useQuery({ queryKey: ["departments"], queryFn: departmentsApi.list });

  const loading = employees.isLoading || leave.isLoading || departments.isLoading;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-ink-900">Dashboard</h1>
        <p className="text-sm text-ink-500">A quick snapshot of your organisation.</p>
      </div>

      {loading ? (
        <Spinner />
      ) : (
        <>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Stat label="Employees" value={employees.data?.total ?? 0} icon={Users} />
            <Stat label="Departments" value={departments.data?.length ?? 0} icon={Building2} />
            <Stat label="Pending leave" value={leave.data?.total ?? 0} icon={ClipboardList} />
            <Stat label="Payroll runs (this month)" value={0} icon={Wallet} />
          </div>

          <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
            <div className="card p-5">
              <div className="mb-3 flex items-center justify-between">
                <h2 className="text-sm font-semibold text-ink-900">Recent employees</h2>
                <Badge tone="blue">Latest</Badge>
              </div>
              <p className="text-sm text-ink-500">
                Head over to the Employees page to see the full directory.
              </p>
            </div>
            <div className="card p-5">
              <div className="mb-3 flex items-center justify-between">
                <h2 className="text-sm font-semibold text-ink-900">Leave awaiting approval</h2>
                <Badge tone="yellow">Pending</Badge>
              </div>
              <p className="text-sm text-ink-500">
                Review pending requests on the Leave page.
              </p>
            </div>
          </div>
        </>
      )}
    </div>
  );
}