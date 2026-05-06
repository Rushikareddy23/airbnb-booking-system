import { Star, Users } from "lucide-react";
import { Link } from "react-router-dom";

import type { Listing } from "@/types";

export function ListingCard({ listing }: { listing: Listing }) {
  const cover = listing.images[0]?.url ?? "https://picsum.photos/seed/placeholder/800/600";
  return (
    <Link to={`/listings/${listing.id}`} className="block group">
      <div className="aspect-[4/3] rounded-xl overflow-hidden bg-slate-100 mb-3">
        <img
          src={cover}
          alt={listing.title}
          className="w-full h-full object-cover group-hover:scale-105 transition-transform"
        />
      </div>
      <div className="flex items-start justify-between">
        <div>
          <h3 className="font-semibold text-slate-900">{listing.title}</h3>
          <p className="text-sm text-slate-500">{listing.city}, {listing.country}</p>
        </div>
        <div className="flex items-center gap-1 text-sm">
          <Star size={14} className="fill-current" />
          4.9
        </div>
      </div>
      <div className="flex items-center gap-2 text-sm text-slate-500 mt-1">
        <Users size={14} /> {listing.max_guests} guests · {listing.bedrooms} BR
      </div>
      <p className="mt-2">
        <span className="font-semibold">${listing.price_per_night}</span>
        <span className="text-slate-500 text-sm"> / night</span>
      </p>
    </Link>
  );
}
