import { Menu, LogOut } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../../store/auth";
import { Button } from "../ui/Button";

export function Topbar({ onMenu }: { onMenu: () => void }) {
  const { user, logout } = useAuth();
  const nav = useNavigate();

  const initials = user?.full_name
    ?.split(" ")
    .map((n) => n[0])
    .slice(0, 2)
    .join("")
    .toUpperCase();

  return (
    <header className="sticky top-0 z-20 flex h-16 items-center justify-between gap-3
                       border-b border-ink-200 bg-white/90 px-4 backdrop-blur lg:px-8">
      <div className="flex items-center gap-3">
        <button className="rounded p-2 text-ink-600 hover:bg-ink-100 lg:hidden" onClick={onMenu}>
          <Menu size={20} />
        </button>
        <div>
          <p className="text-sm font-semibold text-ink-900">
            {user ? `Welcome back, ${user.full_name.split(" ")[0]}` : "HR Dashboard"}
          </p>
          <p className="hidden text-xs text-ink-500 sm:block">
            Manage your people and processes
          </p>
        </div>
      </div>

      <div className="flex items-center gap-3">
        <div className="hidden items-center gap-2 sm:flex">
          <div className="flex h-8 w-8 items-center justify-center rounded-full bg-brand-100 text-xs font-semibold text-brand-700">
            {initials || "U"}
          </div>
          <div className="leading-tight">
            <p className="text-xs font-medium text-ink-900">{user?.full_name}</p>
            <p className="text-[11px] capitalize text-ink-500">{user?.role}</p>
          </div>
        </div>
        <Button variant="ghost" onClick={() => { logout(); nav("/login"); }}>
          <LogOut size={16} /> <span className="hidden sm:inline">Sign out</span>
        </Button>
      </div>
    </header>
  );
}