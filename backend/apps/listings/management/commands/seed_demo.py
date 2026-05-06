"""Seed demo users + listings for the Airbnb-style booking platform."""
from decimal import Decimal

from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.listings.models import Amenity, Listing, ListingImage, PropertyType
from apps.users.models import Role, User


SAMPLE_LISTINGS = [
    {
        "title": "Sunny SoMa Loft",
        "city": "San Francisco", "country": "USA",
        "lat": "37.7749", "lng": "-122.4194",
        "type": PropertyType.LOFT, "br": 2, "ba": Decimal("1.5"), "g": 4,
        "price": Decimal("180"), "fee": Decimal("60"),
        "description": "Bright, modern loft in the heart of SoMa. Walk to MOMA, the Embarcadero, and Caltrain.",
        "amenities": ["Wifi", "Kitchen", "Washer", "AC", "Workspace"],
    },
    {
        "title": "Cozy Capitol Hill Apartment",
        "city": "Seattle", "country": "USA",
        "lat": "47.6232", "lng": "-122.3206",
        "type": PropertyType.APARTMENT, "br": 1, "ba": Decimal("1"), "g": 2,
        "price": Decimal("110"), "fee": Decimal("40"),
        "description": "Charming 1BR with city views. Coffee shops + parks nearby.",
        "amenities": ["Wifi", "Kitchen", "Heating", "Pets allowed"],
    },
    {
        "title": "Hyderabad Tech Hub Condo",
        "city": "Hyderabad", "country": "India",
        "lat": "17.4435", "lng": "-78.3772",
        "type": PropertyType.CONDO, "br": 3, "ba": Decimal("2"), "g": 6,
        "price": Decimal("70"), "fee": Decimal("20"),
        "description": "Spacious 3BR near HITEC City. Great for engineering teams or families.",
        "amenities": ["Wifi", "AC", "Kitchen", "Parking", "Gym"],
    },
    {
        "title": "Lake Tahoe Cabin Getaway",
        "city": "South Lake Tahoe", "country": "USA",
        "lat": "38.9399", "lng": "-119.9772",
        "type": PropertyType.CABIN, "br": 4, "ba": Decimal("3"), "g": 10,
        "price": Decimal("420"), "fee": Decimal("150"),
        "description": "Lakefront cabin with a hot tub. Perfect for ski trips or summer getaways.",
        "amenities": ["Wifi", "Hot tub", "Fireplace", "Kitchen", "Parking", "Lake view"],
    },
    {
        "title": "NYC East Village Studio",
        "city": "New York", "country": "USA",
        "lat": "40.7282", "lng": "-73.9842",
        "type": PropertyType.APARTMENT, "br": 1, "ba": Decimal("1"), "g": 2,
        "price": Decimal("220"), "fee": Decimal("75"),
        "description": "Trendy East Village studio. Steps to Tompkins Square Park.",
        "amenities": ["Wifi", "AC", "Kitchen", "Doorman"],
    },
    {
        "title": "Austin South Congress Bungalow",
        "city": "Austin", "country": "USA",
        "lat": "30.2500", "lng": "-97.7500",
        "type": PropertyType.HOUSE, "br": 2, "ba": Decimal("2"), "g": 4,
        "price": Decimal("190"), "fee": Decimal("60"),
        "description": "Quintessential Austin bungalow on SoCo. Walk to food trucks + live music.",
        "amenities": ["Wifi", "Kitchen", "Backyard", "Parking", "Pets allowed"],
    },
]


class Command(BaseCommand):
    help = "Seed demo users + listings for local development."

    @transaction.atomic
    def handle(self, *args, **options):
        admin, _ = User.objects.get_or_create(
            username="admin",
            defaults={
                "email": "admin@example.com", "first_name": "Hema", "last_name": "Admin",
                "role": Role.ADMIN, "password": make_password("admin1234"),
                "is_staff": True, "is_superuser": True,
            },
        )

        host, _ = User.objects.get_or_create(
            username="host",
            defaults={
                "email": "host@example.com", "first_name": "Hari", "last_name": "Host",
                "role": Role.HOST, "password": make_password("host1234"),
            },
        )

        guest, _ = User.objects.get_or_create(
            username="guest",
            defaults={
                "email": "guest@example.com", "first_name": "Gita", "last_name": "Guest",
                "role": Role.GUEST, "password": make_password("guest1234"),
            },
        )

        for data in SAMPLE_LISTINGS:
            listing, created = Listing.objects.get_or_create(
                host=host, title=data["title"],
                defaults={
                    "description": data["description"],
                    "property_type": data["type"],
                    "address": f"{data['title']}, {data['city']}",
                    "city": data["city"], "country": data["country"],
                    "latitude": data["lat"], "longitude": data["lng"],
                    "bedrooms": data["br"], "bathrooms": data["ba"],
                    "max_guests": data["g"],
                    "price_per_night": data["price"], "cleaning_fee": data["fee"],
                },
            )
            if created:
                ListingImage.objects.create(
                    listing=listing,
                    url=f"https://picsum.photos/seed/{listing.id}/800/600",
                    caption="Cover photo", order=0,
                )
                ListingImage.objects.create(
                    listing=listing,
                    url=f"https://picsum.photos/seed/{listing.id}b/800/600",
                    caption="Living area", order=1,
                )
                for name in data["amenities"]:
                    Amenity.objects.create(listing=listing, name=name)

        n = Listing.objects.count()
        self.stdout.write(self.style.SUCCESS(f"Seeded {n} listings."))
        self.stdout.write("")
        self.stdout.write("Demo logins:")
        self.stdout.write("  admin@example.com / admin1234   (admin)")
        self.stdout.write("  host@example.com  / host1234    (host — can create listings)")
        self.stdout.write("  guest@example.com / guest1234   (guest — can book)")
