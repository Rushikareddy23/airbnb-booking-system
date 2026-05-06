import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { bookings } from "@/api/endpoints";

const statusColor: Record<string, string> = {
  pending: "bg-amber-100 text-amber-800",
  confirmed: "bg-green-100 text-green-700",
  cancelled: "bg-slate-100 text-slate-500 line-through",
  completed: "bg-blue-100 text-blue-700",
};

export function TripsPage() {
  const qc = useQueryClient();
  const { data, isLoading } = useQuery({
    queryKey: ["my-bookings"],
    queryFn: async () => (await bookings.list()).data,
  });

  const cancel = useMutation({
    mutationFn: (id: number) => bookings.cancel(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["my-bookings"] }),
  });

  const list = data?.results ?? [];

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">My Trips</h1>
      {isLoading && <p>Loading…</p>}
      {!isLoading && list.length === 0 && (
        <p className="text-slate-500">No bookings yet — head back to <a href="/" className="underline">Explore</a>.</p>
      )}
      <ul className="bg-white border rounded-2xl divide-y">
        {list.map((b) => (
          <li key={b.id} className="p-5 flex justify-between items-center">
            <div>
              <div className="flex items-center gap-2">
                <h3 className="font-semibold">{b.listing_title}</h3>
                <span className={`text-xs px-2 py-0.5 rounded-full ${statusColor[b.status]}`}>{b.status}</span>
              </div>
              <p className="text-sm text-slate-500">{b.listing_city}</p>
              <p className="text-sm text-slate-700 mt-1">
                {b.check_in} → {b.check_out} · {b.nights} nights · {b.guest_count} guest(s) · ${b.total_amount}
              </p>
            </div>
            {(b.status === "pending" || b.status === "confirmed") && (
              <button
                onClick={() => cancel.mutate(b.id)}
                disabled={cancel.isPending}
                className="text-sm text-red-600 hover:underline"
              >
                Cancel
              </button>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
