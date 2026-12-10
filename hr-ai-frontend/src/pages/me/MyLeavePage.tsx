import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { meApi } from "../../api/me";
import { Spinner } from "../../components/ui/Spinner";
import { Badge } from "../../components/ui/Badge";
import { Button } from "../../components/ui/Button";

const tone = (s: string) =>
  s === "approved"
    ? "green"
    : s === "rejected"
    ? "red"
    : s === "pending"
    ? "yellow"
    : "gray";

export default function MyLeavePage() {
  const qc = useQueryClient();

  const q = useQuery({
    queryKey: ["me-leave"],
    queryFn: meApi.leave,
  });

  const bal = useQuery({
    queryKey: ["me-leave-balance"],
    queryFn: () => meApi.leaveBalance(),
  });

  const cancelMut = useMutation({
    mutationFn: meApi.cancelLeave,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["me-leave"] });
      qc.invalidateQueries({ queryKey: ["me-leave-balance"] });
    },
  });

  if (q.isLoading || bal.isLoading) {
    return <Spinner />;
  }

  return (
    <div className="space-y-5">
      <h1 className="text-xl font-semibold text-ink-900">
        My Leave Requests
      </h1>

      {/* Leave Balance */}
      {bal.data && bal.data.length > 0 && (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {bal.data.map((b) => (
            <div key={b.leave_type} className="card p-4">
              <p className="text-xs uppercase tracking-wide text-ink-500">
                {b.leave_type} Leave
              </p>

              <p className="mt-1 text-2xl font-semibold text-ink-900">
                {b.remaining}
                <span className="text-sm font-normal text-ink-500">
                  {" "}
                  / {b.entitled} days left
                </span>
              </p>

              <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-ink-100">
                <div
                  className="h-full rounded-full bg-brand-500"
                  style={{
                    width: `${Math.min(
                      (b.used / b.entitled) * 100,
                      100
                    )}%`,
                  }}
                />
              </div>

              <p className="mt-1 text-xs text-ink-500">
                {b.used} used
              </p>
            </div>
          ))}
        </div>
      )}

      {/* Leave Requests */}
      <div className="card overflow-x-auto">
        {q.data?.length === 0 ? (
          <p className="px-4 py-12 text-center text-sm text-ink-500">
            No leave requests yet.
          </p>
        ) : (
          <table className="w-full text-sm">
            <thead className="bg-ink-50 text-left text-xs uppercase text-ink-500">
              <tr>
                <th className="px-4 py-3">Type</th>
                <th className="px-4 py-3">From</th>
                <th className="px-4 py-3">To</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Decision Note</th>
                <th className="px-4 py-3">Action</th>
              </tr>
            </thead>

            <tbody>
              {q.data?.map((r) => (
                <tr
                  key={r.id}
                  className="border-t border-ink-100"
                >
                  <td className="px-4 py-3 capitalize">
                    {r.leave_type}
                  </td>

                  <td className="px-4 py-3">
                    {r.start_date}
                  </td>

                  <td className="px-4 py-3">
                    {r.end_date}
                  </td>

                  <td className="px-4 py-3">
                    <Badge tone={tone(r.status) as any}>
                      {r.status}
                    </Badge>
                  </td>

                  <td className="px-4 py-3 text-ink-600">
                    {r.decision_note || "—"}
                  </td>

                  <td className="px-4 py-3">
                    {r.status === "pending" && (
                      <Button
                        variant="secondary"
                        onClick={() => cancelMut.mutate(r.id)}
                        disabled={cancelMut.isPending}
                      >
                        {cancelMut.isPending
                          ? "Cancelling..."
                          : "Cancel"}
                      </Button>
                    )}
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