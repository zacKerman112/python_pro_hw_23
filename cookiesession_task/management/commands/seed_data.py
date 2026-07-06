from typing import Any

from django.core.management.base import BaseCommand

from cookiesession_task.models import Author, Book, Review


class Command(BaseCommand):
    help = 'Fill the database with test authors, books, and reviews.'

    def handle(self, *args: Any, **options: Any) -> None:
        authors = []

        for index in range(1, 11):
            author, _ = Author.objects.get_or_create(name=f'Test Author {index}')
            authors.append(author)

        for index in range(1, 51):
            author = authors[(index - 1) % len(authors)]
            book, _ = Book.objects.update_or_create(
                title=f'Test Book {index}',
                defaults={'author': author},
            )

            Review.objects.update_or_create(
                book=book,
                defaults={
                    'rating': (index % 5) + 1,
                    'comment': f'Test review for {book.title}.',
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'Database seeded: {Author.objects.count()} authors, '
                f'{Book.objects.count()} books, {Review.objects.count()} reviews.'
            )
        )
