import { useQuery } from "@tanstack/react-query";
import { meApi } from "../../api/me";
import { Spinner } from "../../components/ui/Spinner";
import { Link } from "react-router-dom";
import { Button } from "../../components/ui/Button";
import { Badge } from "../../components/ui/Badge";

interface PayslipRecord {
  id: number;
  year: number;
  month: number;
  base_salary: number;
  bonus: number;
  deductions: number;
  net_salary: number;
  status: "paid" | "pending";
}

const formatCurrency = (amount: number) =>
  new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" }).format(amount);

export default function MyPayslipsPage() {
  const q = useQuery<PayslipRecord[]>({ queryKey: ["me-payslips"], queryFn: meApi.payslips });

  if (q.isLoading) return <Spinner />;

  if (q.isError || !q.data) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <h2 className="text-lg font-semibold text-ink-900">No Payslip Records Found</h2>
        <p className="mt-2 text-sm text-ink-500 max-w-md">
          Your login account is not linked to an Employee record. This is normal for the super-admin system account.
        </p>
        <Link to="/" className="mt-4"><Button variant="secondary">Back to Dashboard</Button></Link>
      </div>
    );
  }

  const payslips = q.data;

  return (
    <div className="space-y-5">
      <h1 className="text-xl font-semibold text-ink-900">My payslips</h1>
      <div className="card overflow-hidden">
        {payslips.length === 0 ? (
          <div className="px-4 py-16 text-center">
            <p className="text-sm font-medium text-ink-700">No payslips generated yet</p>
            <p className="mt-1 text-xs text-ink-500">Payslips will appear here once payroll is processed.</p>
          </div>
        ) : (
          <table className="w-full text-sm">
            <thead className="bg-ink-50 text-left text-xs uppercase text-ink-500">
              <tr>
                <th className="px-4 py-3">Period</th>
                <th className="px-4 py-3 text-right">Base</th>
                <th className="px-4 py-3 text-right">Bonus</th>
                <th className="px-4 py-3 text-right">Deductions</th>
                <th className="px-4 py-3 text-right">Net Pay</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody>
              {payslips.map((p) => (
                <tr key={p.id} className="border-t border-ink-100 hover:bg-ink-50/50 transition-colors">
                  <td className="px-4 py-3 font-medium text-ink-900">
                    {p.year}-{String(p.month).padStart(2, "0")}
                  </td>
                  <td className="px-4 py-3 text-right text-ink-600">{formatCurrency(p.base_salary)}</td>
                  <td className="px-4 py-3 text-right text-ink-600">{formatCurrency(p.bonus)}</td>
                  <td className="px-4 py-3 text-right text-red-600">-{formatCurrency(p.deductions)}</td>
                  <td className="px-4 py-3 text-right font-bold text-ink-900">{formatCurrency(p.net_salary)}</td>
                  <td className="px-4 py-3">
                    <Badge tone={p.status === "paid" ? "green" : "yellow"}>
                      {p.status === "paid" ? "Paid" : "Pending"}
                    </Badge>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}