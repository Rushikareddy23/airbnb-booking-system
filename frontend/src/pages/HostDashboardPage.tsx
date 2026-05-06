import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { bookings } from "@/api/endpoints";

export function HostDashboardPage() {
  const qc = useQueryClient();
  const { data } = useQuery({
    queryKey: ["host-bookings"],
    queryFn: async () => (await bookings.list()).data,
  });

  const confirm = useMutation({
    mutationFn: (id: number) => bookings.confirm(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["host-bookings"] }),
  });

  const list = data?.results ?? [];

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Host Dashboard</h1>
      <ul className="bg-white border rounded-2xl divide-y">
        {list.map((b) => (
          <li key={b.id} className="p-5 flex justify-between items-center">
            <div>
              <h3 className="font-semibold">{b.listing_title}</h3>
              <p className="text-sm text-slate-700">
                Guest: {b.guest_name} · {b.check_in} → {b.check_out} · ${b.total_amount}
              </p>
            </div>
            <div>
              <span className="text-xs px-2 py-1 bg-slate-100 rounded mr-2">{b.status}</span>
              {b.status === "pending" && (
                <button
                  onClick={() => confirm.mutate(b.id)}
                  className="text-sm bg-brand-500 text-white px-3 py-1 rounded hover:bg-brand-600"
                >
                  Approve
                </button>
              )}
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
