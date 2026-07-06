import csv
from typing import Any

from celery import shared_task
from django.core.mail import send_mail

from .models import Author, Book, Review


@shared_task(bind=True)
def import_books_from_csv(self: Any, file_path: str, user_email: str) -> dict[str, int]:
    created_books = 0
    created_reviews = 0

    with open(file_path, newline='', encoding='utf-8') as csv_file:
        rows = list(csv.DictReader(csv_file))
        total_rows = len(rows)

        for index, row in enumerate(rows, start=1):
            self.update_state(
                state='PROGRESS',
                meta={
                    'current': index,
                    'total': total_rows,
                },
            )
            author, _ = Author.objects.get_or_create(
                name=row['author']
            )

            book, created = Book.objects.update_or_create(
                title=row['title'],
                defaults={
                    'author': author,
                }
            )

            Review.objects.create(
                book=book,
                rating=int(row['rating']),
                comment=row['comment'],
            )

            if created:
                created_books += 1

            created_reviews += 1

    send_mail(
        subject='CSV import completed',
        message=(
            f'Import completed successfully. '
            f'Created books: {created_books}. '
            f'Created reviews: {created_reviews}.'
        ),
        from_email=None,
        recipient_list=[user_email],
        fail_silently=False,
    )

    return {
        'created_books': created_books,
        'created_reviews': created_reviews,
        'total_rows': total_rows,
    }