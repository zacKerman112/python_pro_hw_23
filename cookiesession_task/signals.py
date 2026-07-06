from typing import Any

from django.db.models.signals import post_save, post_delete
from django.core.cache import cache
from django.dispatch import receiver

from .models import Book


@receiver(post_save, sender=Book)
@receiver(post_delete, sender=Book)
def clear_books_list_cache(sender: type[Book], instance: Book, **kwargs: Any) -> None:
    cache.delete('books_list')