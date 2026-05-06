import { useMutation, useQuery } from "@tanstack/react-query";
import { Star, Users, Bed, Bath } from "lucide-react";
import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { bookings, listings } from "@/api/endpoints";
import { useAuth } from "@/hooks/useAuth";

export function ListingDetailPage() {
  const { id } = useParams();
  const { accessToken } = useAuth();
  const navigate = useNavigate();

  const [checkIn, setCheckIn] = useState("");
  const [checkOut, setCheckOut] = useState("");
  const [guests, setGuests] = useState(1);

  const { data: listing, isLoading } = useQuery({
    queryKey: ["listing", id],
    queryFn: async () => (await listings.get(Number(id))).data,
    enabled: !!id,
  });

  const book = useMutation({
    mutationFn: () => bookings.create({
      listing_id: Number(id),
      check_in: checkIn,
      check_out: checkOut,
      guest_count: guests,
    }),
    onSuccess: () => navigate("/trips"),
  });

  if (isLoading || !listing) return <p>Loading…</p>;

  const cover = listing.images[0]?.url ?? "https://picsum.photos/800";
  const nightly = parseFloat(listing.price_per_night);
  const cleaning = parseFloat(listing.cleaning_fee);
  const nights = checkIn && checkOut
    ? Math.max(0, Math.round((+new Date(checkOut) - +new Date(checkIn)) / 86_400_000))
    : 0;
  const total = nights * nightly + (nights > 0 ? cleaning : 0);

  return (
    <div className="grid lg:grid-cols-3 gap-8">
      <div className="lg:col-span-2 space-y-4">
        <h1 className="text-3xl font-bold">{listing.title}</h1>
        <div className="flex items-center gap-3 text-sm text-slate-500">
          <span className="flex items-center gap-1"><Star size={14} className="fill-current" /> 4.9 · Hosted by {listing.host_name}</span>
        </div>
        <img src={cover} alt={listing.title} className="w-full rounded-2xl aspect-[16/10] object-cover" />
        <div className="flex gap-6 text-slate-700">
          <span className="flex items-center gap-1"><Users size={16} /> {listing.max_guests} guests</span>
          <span className="flex items-center gap-1"><Bed size={16} /> {listing.bedrooms} BR</span>
          <span className="flex items-center gap-1"><Bath size={16} /> {listing.bathrooms} bath</span>
        </div>
        <p className="text-slate-700 whitespace-pre-line">{listing.description}</p>
        <div>
          <h3 className="font-semibold mb-2">Amenities</h3>
          <div className="flex flex-wrap gap-2">
            {listing.amenities.map((a) => (
              <span key={a.id} className="px-3 py-1 bg-slate-100 rounded-full text-sm">{a.name}</span>
            ))}
          </div>
        </div>
      </div>

      <aside className="border border-slate-200 rounded-2xl p-6 h-fit sticky top-24">
        <p className="mb-4">
          <span className="text-2xl font-semibold">${listing.price_per_night}</span>
          <span className="text-slate-500"> / night</span>
        </p>
        <label className="block text-sm font-medium mb-1">Check-in</label>
        <input type="date" value={checkIn} onChange={(e) => setCheckIn(e.target.value)}
          className="w-full px-3 py-2 border rounded mb-3" />
        <label className="block text-sm font-medium mb-1">Check-out</label>
        <input type="date" value={checkOut} onChange={(e) => setCheckOut(e.target.value)}
          className="w-full px-3 py-2 border rounded mb-3" />
        <label className="block text-sm font-medium mb-1">Guests</label>
        <input type="number" min={1} max={listing.max_guests} value={guests}
          onChange={(e) => setGuests(Number(e.target.value))}
          className="w-full px-3 py-2 border rounded mb-4" />

        {nights > 0 && (
          <div className="text-sm text-slate-700 space-y-1 mb-4 pb-4 border-b">
            <div className="flex justify-between"><span>${listing.price_per_night} × {nights} nights</span><span>${(nightly * nights).toFixed(2)}</span></div>
            <div className="flex justify-between"><span>Cleaning fee</span><span>${cleaning.toFixed(2)}</span></div>
            <div className="flex justify-between font-semibold pt-2"><span>Total</span><span>${total.toFixed(2)}</span></div>
          </div>
        )}

        <button
          disabled={!accessToken || nights === 0 || book.isPending}
          onClick={() => book.mutate()}
          className="w-full bg-brand-500 hover:bg-brand-600 disabled:opacity-50 disabled:cursor-not-allowed text-white py-3 rounded-lg font-medium"
        >
          {!accessToken ? "Sign in to book" : book.isPending ? "Booking…" : "Reserve"}
        </button>

        {book.isError && (
          <p className="text-sm text-red-600 mt-3">
            {(book.error as { response?: { data?: { detail?: string } } }).response?.data?.detail ?? "Booking failed"}
          </p>
        )}
      </aside>
    </div>
  );
}
