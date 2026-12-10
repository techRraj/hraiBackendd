import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Search, Users, LayoutDashboard, Wallet, ClipboardList } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { employeesApi } from "../api/employees";

const pages = [
  { label: "Dashboard", to: "/", icon: LayoutDashboard },
  { label: "Employees", to: "/employees", icon: Users },
  { label: "Leave", to: "/leave", icon: ClipboardList },
  { label: "Payroll", to: "/payroll", icon: Wallet },
];

export function GlobalSearch() {
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState("");
  const nav = useNavigate();

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setOpen((v) => !v);
      }
      if (e.key === "Escape") setOpen(false);
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, []);

  const results = useQuery({
    queryKey: ["global-search", q],
    queryFn: () => employeesApi.list({ q, size: 5 }),
    enabled: q.length >= 2,
  });

  if (!open) return null;

  const go = (to: string) => { nav(to); setOpen(false); setQ(""); };

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center bg-ink-900/40 p-4 pt-24 backdrop-blur-sm" onClick={() => setOpen(false)}>
      <div className="w-full max-w-lg rounded-lg bg-white shadow-xl" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-center gap-2 border-b border-ink-200 px-4 py-3">
          <Search size={16} className="text-ink-400" />
          <input
            autoFocus
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Search pages or employees…"
            className="w-full bg-transparent text-sm outline-none"
          />
        </div>
        <div className="max-h-80 overflow-y-auto py-2">
          <p className="px-4 pb-1 text-[11px] uppercase tracking-wider text-ink-400">Pages</p>
          {pages.filter((p) => p.label.toLowerCase().includes(q.toLowerCase())).map((p) => (
            <button key={p.to} onClick={() => go(p.to)} className="flex w-full items-center gap-2 px-4 py-2 text-left text-sm hover:bg-ink-50">
              <p.icon size={15} className="text-ink-400" /> {p.label}
            </button>
          ))}
          {q.length >= 2 && results.data && results.data.items.length > 0 && (
            <>
              <p className="px-4 pb-1 pt-3 text-[11px] uppercase tracking-wider text-ink-400">Employees</p>
              {results.data.items.map((e) => (
                <button key={e.id} onClick={() => go(`/employees/${e.id}`)} className="flex w-full items-center justify-between px-4 py-2 text-left text-sm hover:bg-ink-50">
                  <span>{e.first_name} {e.last_name}</span>
                  <span className="font-mono text-xs text-ink-400">{e.employee_code}</span>
                </button>
              ))}
            </>
          )}
        </div>
      </div>
    </div>
  );
}