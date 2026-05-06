export interface User {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  role: "admin" | "host" | "guest";
  bio: string;
}

export interface ListingImage {
  id: number;
  url: string;
  caption: string;
  order: number;
}

export interface Amenity {
  id: number;
  name: string;
}

export interface Listing {
  id: number;
  host: number;
  host_name: string;
  title: string;
  description: string;
  property_type: string;
  address: string;
  city: string;
  country: string;
  bedrooms: number;
  bathrooms: number;
  max_guests: number;
  price_per_night: string;
  cleaning_fee: string;
  is_active: boolean;
  images: ListingImage[];
  amenities: Amenity[];
}

export interface Booking {
  id: number;
  listing: number;
  listing_title: string;
  listing_city: string;
  guest: number;
  guest_name: string;
  check_in: string;
  check_out: string;
  guest_count: number;
  nights: number;
  total_amount: string;
  status: "pending" | "confirmed" | "cancelled" | "completed";
  created_at: string;
}
