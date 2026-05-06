import { create } from "zustand";

import { auth, users } from "@/api/endpoints";
import type { User } from "@/types";

interface AuthState {
  accessToken: string | null;
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  bootstrap: () => Promise<void>;
}

const KEY = "airbnb-auth";

function load(): { accessToken: string } | null {
  try {
    const raw = sessionStorage.getItem(KEY);
    return raw ? JSON.parse(raw) : null;
  } catch { return null; }
}

const stored = load();

export const useAuth = create<AuthState>((set, get) => ({
  accessToken: stored?.accessToken ?? null,
  user: null,
  loading: false,

  login: async (email, password) => {
    set({ loading: true });
    try {
      const { data } = await auth.login(email, password);
      sessionStorage.setItem(KEY, JSON.stringify({ accessToken: data.access }));
      set({ accessToken: data.access });
      const me = await users.me();
      set({ user: me.data });
    } finally {
      set({ loading: false });
    }
  },

  logout: () => {
    sessionStorage.removeItem(KEY);
    set({ accessToken: null, user: null });
  },

  bootstrap: async () => {
    if (!get().accessToken || get().user) return;
    try {
      const me = await users.me();
      set({ user: me.data });
    } catch {
      get().logout();
    }
  },
}));
