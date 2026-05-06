import { api } from "./client";
import type { Booking, Listing, User } from "@/types";

interface Paginated<T> { count: number; results: T[]; }

export const auth = {
  login: (email: string, password: string) =>
    api.post<{ access: string; refresh: string }>("/auth/login/", { email, password }),
};

export const users = {
  me: () => api.get<User>("/users/me/"),
  signup: (data: { username: string; email: string; password: string; first_name: string; last_name: string; role: "host" | "guest" }) =>
    api.post<User>("/users/", data),
};

export const listings = {
  search: (params: Record<string, string | number>) =>
    api.get<Paginated<Listing>>("/listings/", { params }),
  get: (id: number) => api.get<Listing>(`/listings/${id}/`),
  create: (data: Partial<Listing>) => api.post<Listing>("/listings/", data),
};

export const bookings = {
  list: () => api.get<Paginated<Booking>>("/bookings/"),
  create: (data: { listing_id: number; check_in: string; check_out: string; guest_count: number }) =>
    api.post<Booking>("/bookings/", data),
  cancel: (id: number) => api.post<Booking>(`/bookings/${id}/cancel/`),
  confirm: (id: number) => api.post<Booking>(`/bookings/${id}/confirm/`),
};
