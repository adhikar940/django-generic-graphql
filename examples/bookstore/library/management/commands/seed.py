"""Management command to populate sample bookstore data."""

from datetime import date
from django.core.management.base import BaseCommand

from library.models import Author, Book, Category


class Command(BaseCommand):
    help = "Seeds the example database with sample categories, authors, and books."

    def handle(self, *args, **options):
        dystopian, _ = Category.objects.get_or_create(
            name="Dystopian",
            defaults={"description": "Dystopian and speculative fiction"},
        )
        scifi, _ = Category.objects.get_or_create(
            name="Science Fiction",
            defaults={"description": "Classic and modern science fiction"},
        )

        orwell, _ = Author.objects.get_or_create(
            email="george@example.com",
            defaults={"name": "George Orwell", "bio": "English novelist and essayist"},
        )
        huxley, _ = Author.objects.get_or_create(
            email="aldous@example.com",
            defaults={"name": "Aldous Huxley", "bio": "English writer and philosopher"},
        )
        bradbury, _ = Author.objects.get_or_create(
            email="ray@example.com",
            defaults={"name": "Ray Bradbury", "bio": "American author and screenwriter"},
        )

        sample_books = [
            {
                "title": "1984",
                "author": orwell,
                "category": dystopian,
                "published_date": date(1949, 6, 8),
                "pages": 328,
                "rating": 4.9,
            },
            {
                "title": "Brave New World",
                "author": huxley,
                "category": dystopian,
                "published_date": date(1932, 1, 1),
                "pages": 311,
                "rating": 4.8,
            },
            {
                "title": "Fahrenheit 451",
                "author": bradbury,
                "category": scifi,
                "published_date": date(1953, 10, 19),
                "pages": 256,
                "rating": 4.7,
            },
        ]

        created_count = 0
        for item in sample_books:
            _, created = Book.objects.get_or_create(
                title=item["title"],
                author=item["author"],
                defaults={
                    "category": item["category"],
                    "published_date": item["published_date"],
                    "pages": item["pages"],
                    "rating": item["rating"],
                },
            )
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed complete ({created_count} new book(s) added; "
                f"{Book.objects.count()} total books)."
            )
        )
