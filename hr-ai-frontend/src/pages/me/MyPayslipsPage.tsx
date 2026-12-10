import { useQuery } from "@tanstack/react-query";
import { meApi } from "../../api/me";
import { Spinner } from "../../components/ui/Spinner";
import { Badge } from "../../components/ui/Badge";

export default function MyPayslipsPage() {
  const q = useQuery({ queryKey: ["me-payslips"], queryFn: meApi.payslips });
  if (q.isLoading) return <Spinner />;
  return (
    <div className="space-y-5">
      <h1 className="text-xl font-semibold text-ink-900">My payslips</h1>
      <div className="card">
        {q.data?.length === 0 ? (
          <p className="px-4 py-12 text-center text-sm text-ink-500">No payslips yet.</p>
        ) : (
          <table className="w-full text-sm">
            <thead className="bg-ink-50 text-left text-xs uppercase text-ink-500">
              <tr>
                <th className="px-4 py-3">Period</th>
                <th className="px-4 py-3 text-right">Base</th>
                <th className="px-4 py-3 text-right">Bonus</th>
                <th className="px-4 py-3 text-right">Deductions</th>
                <th className="px-4 py-3 text-right">Net</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody>
              {q.data?.map((p) => (
                <tr key={p.id} className="border-t border-ink-100">
                  <td className="px-4 py-3">{p.year}-{String(p.month).padStart(2, "0")}</td>
                  <td className="px-4 py-3 text-right">{Number(p.base_salary).toLocaleString()}</td>
                  <td className="px-4 py-3 text-right">{Number(p.bonus).toLocaleString()}</td>
                  <td className="px-4 py-3 text-right">{Number(p.deductions).toLocaleString()}</td>
                  <td className="px-4 py-3 text-right font-medium">{Number(p.net_salary).toLocaleString()}</td>
                  <td className="px-4 py-3"><Badge tone={p.status === "paid" ? "green" : "yellow"}>{p.status}</Badge></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}