import random

from django.core.management.base import BaseCommand

from catalog.models import Category, Product

CATEGORIES = ["Keyboards", "Mice", "Monitors", "Headsets", "Webcams", "Desks"]

ADJECTIVES = ["Pro", "Ultra", "Mini", "Max", "Lite", "Studio", "Elite", "Nano"]
NOUNS = {
    "Keyboards": ["Mechanical Keyboard", "Split Keyboard", "60% Keyboard"],
    "Mice": ["Wireless Mouse", "Gaming Mouse", "Trackball"],
    "Monitors": ['27" Monitor', "Ultrawide Monitor", "4K Monitor"],
    "Headsets": ["Wireless Headset", "Studio Headphones", "Earbuds"],
    "Webcams": ["1080p Webcam", "4K Webcam", "Streaming Cam"],
    "Desks": ["Standing Desk", "Corner Desk", "Compact Desk"],
}


class Command(BaseCommand):
    help = "Wipe and reseed the catalog with demo products."

    def handle(self, *args, **options):
        Product.objects.all().delete()
        Category.objects.all().delete()

        # Deterministic so the demo looks the same every time you reseed.
        rng = random.Random(42)

        categories = {
            name: Category.objects.create(name=name, slug=name.lower())
            for name in CATEGORIES
        }

        created = 0
        for cat_name, category in categories.items():
            for noun in NOUNS[cat_name]:
                for adj in rng.sample(ADJECTIVES, 3):
                    Product.objects.create(
                        name=f"{adj} {noun}",
                        description=f"A great {noun.lower()} for your desk.",
                        price=rng.choice([19, 29, 49, 79, 99, 149, 199, 299, 399]),
                        category=category,
                        rating=round(rng.uniform(3.0, 5.0), 1),
                        in_stock=rng.random() > 0.25,
                    )
                    created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {created} products across {len(categories)} categories."
            )
        )
