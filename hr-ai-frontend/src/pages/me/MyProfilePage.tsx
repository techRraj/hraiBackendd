import { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { meApi } from "../../api/me";
import { Spinner } from "../../components/ui/Spinner";
import { Input } from "../../components/ui/Input";
import { Button } from "../../components/ui/Button";
import { apiErrorMessage } from "../../api/client";

export default function MyProfilePage() {
  const q = useQuery({
    queryKey: ["me-profile"],
    queryFn: meApi.profile,
  });

  const [cur, setCur] = useState("");
  const [next, setNext] = useState("");

  const [msg, setMsg] = useState<{
    ok: boolean;
    text: string;
  } | null>(null);

  const change = useMutation({
    mutationFn: () => meApi.changePassword(cur, next),

    onSuccess: () => {
      setMsg({
        ok: true,
        text: "Password updated successfully.",
      });

      setCur("");
      setNext("");
    },

    onError: (e) =>
      setMsg({
        ok: false,
        text: apiErrorMessage(e),
      }),
  });

  if (q.isLoading) return <Spinner />;

  const { employee, user } = q.data!;

  const fields = [
    ["Employee Code", employee.code],
    ["Job Title", employee.job_title],
    ["Hire Date", employee.hire_date],
    ["Salary", Number(employee.salary).toLocaleString()],
    ["Phone", employee.phone || "—"],
    ["Email", user.email],
    ["Role", user.role],
  ];

  return (
    <div className="space-y-5">
      <h1 className="text-xl font-semibold text-ink-900">
        My Profile
      </h1>

      {/* Profile Card */}
      <div className="card p-5">
        <div className="mb-4 flex items-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-full bg-brand-100 text-base font-semibold text-brand-700">
            {employee.first_name?.[0]}
            {employee.last_name?.[0]}
          </div>

          <div>
            <p className="text-base font-semibold text-ink-900">
              {employee.first_name} {employee.last_name}
            </p>

            <p className="text-xs text-ink-500">
              {employee.job_title}
            </p>
          </div>
        </div>

        <dl className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          {fields.map(([k, v]) => (
            <div
              key={k}
              className="rounded-md bg-ink-50 px-3 py-2"
            >
              <dt className="text-[11px] uppercase tracking-wide text-ink-500">
                {k}
              </dt>

              <dd className="text-sm text-ink-900 capitalize">
                {v}
              </dd>
            </div>
          ))}
        </dl>
      </div>

      {/* Change Password Card */}
      <div className="card p-5">
        <h2 className="mb-3 text-sm font-semibold text-ink-900">
          Change Password
        </h2>

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <Input
            label="Current Password"
            type="password"
            value={cur}
            onChange={(e) => setCur(e.target.value)}
          />

          <Input
            label="New Password"
            type="password"
            value={next}
            onChange={(e) => setNext(e.target.value)}
          />
        </div>

        {msg && (
          <p
            className={`mt-3 rounded-md px-3 py-2 text-sm ${
              msg.ok
                ? "bg-emerald-50 text-emerald-700"
                : "bg-red-50 text-red-700"
            }`}
          >
            {msg.text}
          </p>
        )}

        <Button
          className="mt-3"
          loading={change.isPending}
          disabled={!cur || !next}
          onClick={() => change.mutate()}
        >
          Update Password
        </Button>
      </div>
    </div>
  );
}