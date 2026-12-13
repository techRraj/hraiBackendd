import { NavLink } from "react-router-dom";
import {
  LayoutDashboard, Users, Building2, CalendarCheck, ClipboardList,
  Wallet, Briefcase, UserSearch, User, CalendarDays, BadgeDollarSign,
  ShieldCheck, Settings, ScrollText, X, MessageSquare,
} from "lucide-react";
import { useAuth } from "../../store/auth";
import { canManagePeople, canApproveLeave, canScreenResumes, isAdmin } from "../../lib/roles";
import type { Role } from "../../types";

interface NavItem {
  to: string;
  label: string;
  icon: React.ElementType;
  end?: boolean;
  show?: (role: Role) => boolean;
}

const mainLinks: NavItem[] = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard, end: true },
    { to: "/assistant", label: "AI Assistant", icon: MessageSquare }, // <-- ADD THIS

  { to: "/employees", label: "Employees", icon: Users, show: canManagePeople },
  { to: "/departments", label: "Departments", icon: Building2, show: canManagePeople },
  { to: "/attendance", label: "Attendance", icon: CalendarCheck, show: canManagePeople },
  { to: "/leave", label: "Leave", icon: ClipboardList, show: canApproveLeave },
  { to: "/payroll", label: "Payroll", icon: Wallet, show: canManagePeople },
  { to: "/recruitment", label: "Recruitment", icon: Briefcase, show: canManagePeople },
  { to: "/screening", label: "Resume screening", icon: UserSearch, show: canScreenResumes },
];

const selfLinks: NavItem[] = [
  { to: "/me/profile", label: "My profile", icon: User },
  { to: "/me/attendance", label: "My attendance", icon: CalendarDays },
  { to: "/me/leave", label: "My leave", icon: ClipboardList },
  { to: "/me/payslips", label: "My payslips", icon: BadgeDollarSign },
];

const adminLinks: NavItem[] = [
  { to: "/users", label: "Users", icon: ShieldCheck, show: isAdmin },
  { to: "/audit", label: "Audit log", icon: ScrollText, show: isAdmin },
  { to: "/settings", label: "Settings", icon: Settings, show: canManagePeople },
];

function Section({ title, items, role, onClick }: { title: string; items: NavItem[]; role: Role; onClick: () => void }) {
  const visible = items.filter((i) => !i.show || i.show(role));
  if (visible.length === 0) return null;
  return (
    <div className="mt-4">
      <p className="px-3 pb-1 text-[11px] font-medium uppercase tracking-wider text-ink-400">
        {title}
      </p>
      <div className="space-y-0.5">
        {visible.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            onClick={onClick}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors ${
                isActive
                  ? "bg-brand-50 font-medium text-brand-700"
                  : "text-ink-600 hover:bg-ink-100"
              }`
            }
          >
            <Icon size={18} strokeWidth={1.8} />
            {label}
          </NavLink>
        ))}
      </div>
    </div>
  );
}

export function Sidebar({ open, onClose }: { open: boolean; onClose: () => void }) {
  const { user } = useAuth();
  const role: Role = user?.role ?? "employee";

  return (
    <>
      {open && (
        <div onClick={onClose} className="fixed inset-0 z-30 bg-ink-900/30 lg:hidden" aria-hidden />
      )}
      <aside
        className={`fixed inset-y-0 left-0 z-40 w-64 transform overflow-y-auto border-r border-ink-200
          bg-white transition-transform duration-200 lg:static lg:translate-x-0
          ${open ? "translate-x-0" : "-translate-x-full"}`}
      >
        <div className="flex h-16 items-center justify-between border-b border-ink-200 px-5">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-md bg-brand-600 text-sm font-bold text-white">
              HR
            </div>
            <span className="text-sm font-semibold text-ink-900">People Ops</span>
          </div>
          <button className="rounded p-1 text-ink-500 lg:hidden" onClick={onClose}>
            <X size={18} />
          </button>
        </div>

        <div className="px-3 pb-6">
          <Section title="Workspace" items={mainLinks} role={role} onClick={onClose} />
          <Section title="Self-service" items={selfLinks} role={role} onClick={onClose} />
          <Section title="Administration" items={adminLinks} role={role} onClick={onClose} />
        </div>
      </aside>
    </>
  );
}