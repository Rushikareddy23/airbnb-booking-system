import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "@/hooks/useAuth";

export function LoginPage() {
  const { login, loading } = useAuth();
  const nav = useNavigate();
  const [email, setEmail] = useState("guest@example.com");
  const [password, setPassword] = useState("guest1234");
  const [error, setError] = useState<string | null>(null);

  return (
    <div className="max-w-sm mx-auto bg-white border rounded-2xl p-8 mt-10">
      <h1 className="text-2xl font-bold mb-1">Sign in</h1>
      <p className="text-sm text-slate-500 mb-6">Welcome back to StayFinder</p>
      <form
        onSubmit={async (e) => {
          e.preventDefault();
          setError(null);
          try { await login(email, password); nav("/"); } catch { setError("Invalid credentials"); }
        }}
      >
        <label className="block text-sm font-medium mb-1">Email</label>
        <input value={email} onChange={(e) => setEmail(e.target.value)}
          className="w-full px-3 py-2 border rounded mb-3" type="email" />
        <label className="block text-sm font-medium mb-1">Password</label>
        <input value={password} onChange={(e) => setPassword(e.target.value)}
          className="w-full px-3 py-2 border rounded mb-4" type="password" />
        {error && <p className="text-sm text-red-600 mb-3">{error}</p>}
        <button disabled={loading}
          className="w-full bg-brand-500 hover:bg-brand-600 text-white py-2 rounded-lg disabled:opacity-50">
          {loading ? "Signing in…" : "Sign in"}
        </button>
      </form>
      <p className="text-xs text-slate-500 mt-4 text-center">
        Demo: guest@example.com / guest1234<br />
        host@example.com / host1234<br />
        admin@example.com / admin1234
      </p>
    </div>
  );
}
