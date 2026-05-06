import { useQuery } from "@tanstack/react-query";
import { useState } from "react";

import { ListingCard } from "@/components/ListingCard";
import { listings } from "@/api/endpoints";

export function SearchPage() {
  const [city, setCity] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["listings", city],
    queryFn: async () => (await listings.search(city ? { city } : {})).data,
  });

  const list = data?.results ?? [];

  return (
    <div>
      <header className="mb-6">
        <h1 className="text-3xl font-bold mb-2">Find your stay</h1>
        <input
          value={city}
          onChange={(e) => setCity(e.target.value)}
          placeholder="Search by city (try San Francisco, Seattle, Hyderabad…)"
          className="w-full max-w-md px-4 py-2 border border-slate-300 rounded-full focus:outline-none focus:ring-2 focus:ring-brand-500"
        />
      </header>

      {isLoading && <p className="text-slate-500">Loading…</p>}

      {!isLoading && list.length === 0 && (
        <p className="text-slate-500">No listings match.</p>
      )}

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {list.map((l) => <ListingCard key={l.id} listing={l} />)}
      </div>
    </div>
  );
}
