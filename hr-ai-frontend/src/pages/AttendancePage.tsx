import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { CalendarCheck } from "lucide-react";
import { reportsApi } from "../api/reports";
import { Spinner } from "../components/ui/Spinner";
import { ExportButton } from "../components/ui/ExportButton";

const now = new Date();

export default function AttendancePage() {
  const [year, setYear] = useState(now.getFullYear());
  const [month, setMonth] = useState(now.getMonth() + 1);

  const summary = useQuery({
    queryKey: ["att-summary", year, month],
    queryFn: () => reportsApi.attendanceMonthly(year, month),
  });

  return (
    <div className="space-y-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-xl font-semibold text-ink-900">Attendance</h1>
          <p className="text-sm text-ink-500">Monthly attendance summary by employee.</p>
        </div>
        <div className="flex gap-2">
          <select className="input max-w-[110px]" value={month} onChange={(e) => setMonth(Number(e.target.value))}>
            {Array.from({ length: 12 }, (_, i) => i + 1).map((m) => (
              <option key={m} value={m}>{new Date(2000, m - 1).toLocaleString("en", { month: "short" })}</option>
            ))}
          </select>
          <select className="input max-w-[100px]" value={year} onChange={(e) => setYear(Number(e.target.value))}>
            {[year - 1, year, year + 1].map((y) => <option key={y} value={y}>{y}</option>)}
          </select>
          <ExportButton path="/attendance/export/excel" filename="attendance.xlsx" />
        </div>
      </div>

      <div className="card">
        {summary.isLoading ? (
          <Spinner />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-ink-50 text-left text-xs uppercase text-ink-500">
                <tr>
                  <th className="px-4 py-3">Employee</th>
                  <th className="px-4 py-3">Code</th>
                  <th className="px-4 py-3 text-center">Present</th>
                  <th className="px-4 py-3 text-center">Absent</th>
                  <th className="px-4 py-3 text-center">Late</th>
                  <th className="px-4 py-3 text-center">Leave</th>
                  <th className="px-4 py-3 text-center">Total</th>
                </tr>
              </thead>
              <tbody>
                {summary.data?.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="px-4 py-12 text-center text-ink-500">
                      <CalendarCheck className="mx-auto mb-2 text-ink-300" size={22} />
                      No attendance records for this month.
                    </td>
                  </tr>
                ) : summary.data?.map((r) => (
                  <tr key={r.employee_id} className="border-t border-ink-100">
                    <td className="px-4 py-3 font-medium text-ink-900">{r.employee_name}</td>
                    <td className="px-4 py-3 font-mono text-xs text-ink-600">{r.employee_code}</td>
                    <td className="px-4 py-3 text-center text-emerald-700">{r.present}</td>
                    <td className="px-4 py-3 text-center text-red-700">{r.absent}</td>
                    <td className="px-4 py-3 text-center text-amber-700">{r.late}</td>
                    <td className="px-4 py-3 text-center text-blue-700">{r.leave}</td>
                    <td className="px-4 py-3 text-center font-medium">{r.total_days}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}