import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../store/auth";
import { Button } from "../components/ui/Button";
import { Input } from "../components/ui/Input";
import { apiErrorMessage } from "../api/client";
import { ShieldCheck } from "lucide-react";

export default function LoginPage() {
  const { login } = useAuth();
  const nav = useNavigate();
  const [email, setEmail] = useState("admin@hr.local");
  const [password, setPassword] = useState("Admin@12345");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    setBusy(true);
    try {
      await login(email, password);
      nav("/");
    } catch (e) {
      setErr(apiErrorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="grid min-h-screen grid-cols-1 lg:grid-cols-2">
      <div className="flex items-center justify-center px-6 py-12">
        <div className="w-full max-w-sm">
          <div className="mb-8 flex items-center gap-2">
            <div className="flex h-9 w-9 items-center justify-center rounded-md bg-brand-600 font-bold text-white">
              HR
            </div>
            <span className="text-base font-semibold text-ink-900">People Ops</span>
          </div>

          <h1 className="text-2xl font-semibold text-ink-900">Sign in</h1>
          <p className="mt-1 text-sm text-ink-500">
            Enter your credentials to access the dashboard.
          </p>

          <form className="mt-6 space-y-4" onSubmit={submit}>
            <Input
              id="email"
              label="Email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              autoComplete="email"
              required
            />
            <Input
              id="password"
              label="Password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
              required
            />
            {err && (
              <p className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
                {err}
              </p>
            )}
            <Button type="submit" loading={busy} className="w-full">
              Sign in
            </Button>
          </form>

          <p className="mt-6 flex items-center gap-2 text-xs text-ink-500">
            <ShieldCheck size={14} /> Default admin: admin@example.com / Admin@12345
          </p>
        </div>
      </div>

      <div className="hidden bg-ink-900 lg:flex lg:flex-col lg:justify-center lg:px-16">
        <p className="text-3xl font-semibold leading-tight text-white">
          Run HR the way modern teams do.
        </p>
        <p className="mt-4 max-w-md text-sm text-ink-300">
          One place for people, attendance, leave, payroll and hiring — with the numbers that matter up front.
        </p>
        <ul className="mt-8 space-y-3 text-sm text-ink-300">
          {[
            "Employee directory with role-based access",
            "Attendance tracking and monthly summaries",
            "Leave workflow with manager approval",
            "Payroll runs with clear net pay",
          ].map((t) => (
            <li key={t} className="flex items-center gap-2">
              <span className="h-1.5 w-1.5 rounded-full bg-brand-400" />
              {t}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}