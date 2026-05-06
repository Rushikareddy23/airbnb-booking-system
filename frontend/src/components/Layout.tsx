import { Heart, LogIn, LogOut } from "lucide-react";
import { Link, NavLink, Outlet } from "react-router-dom";

import { useAuth } from "@/hooks/useAuth";

export function Layout() {
  const { user, logout, accessToken } = useAuth();
  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b border-slate-200 bg-white sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
          <Link to="/" className="text-2xl font-bold text-brand-500 flex items-center gap-1">
            <Heart className="fill-current" /> StayFinder
          </Link>
          <nav className="flex items-center gap-3 text-sm">
            <NavLink to="/" end className={({ isActive }) =>
              `px-3 py-1.5 rounded-full ${isActive ? "bg-slate-100 font-medium" : "hover:bg-slate-100"}`}>
              Explore
            </NavLink>
            {accessToken && (
              <NavLink to="/trips" className={({ isActive }) =>
                `px-3 py-1.5 rounded-full ${isActive ? "bg-slate-100 font-medium" : "hover:bg-slate-100"}`}>
                My Trips
              </NavLink>
            )}
            {user?.role === "host" && (
              <NavLink to="/host" className={({ isActive }) =>
                `px-3 py-1.5 rounded-full ${isActive ? "bg-slate-100 font-medium" : "hover:bg-slate-100"}`}>
                Host Dashboard
              </NavLink>
            )}
            {accessToken ? (
              <button onClick={logout}
                className="flex items-center gap-1 px-3 py-1.5 rounded-full hover:bg-slate-100 text-slate-600">
                <LogOut size={14} /> Sign out
              </button>
            ) : (
              <Link to="/login"
                className="flex items-center gap-1 px-3 py-1.5 rounded-full hover:bg-slate-100">
                <LogIn size={14} /> Sign in
              </Link>
            )}
          </nav>
        </div>
      </header>
      <main className="flex-1 max-w-6xl mx-auto px-4 py-8 w-full">
        <Outlet />
      </main>
    </div>
  );
}
