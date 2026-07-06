import time
from typing import Any, TypedDict

from celery.result import AsyncResult
from django.conf import settings
from django.core.cache import cache
from django.core.files.storage import default_storage
from django.db import connection
from django.db.models import Avg, Count
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from pymongo.errors import ServerSelectionTimeoutError

from .forms import CSVImportForm, LoginForm
from .mongo import get_books_collection
from .models import Author, Book
from .tasks import import_books_from_csv


class ReviewDocument(TypedDict):
    rating: int
    comment: str


class BookDocument(TypedDict):
    title: str
    author: str
    reviews: list[ReviewDocument]


class PerformanceData(TypedDict):
    relational_time: float
    mongo_time: float
    relational_count: int
    mongo_count: int


class RawSQLAuthor(TypedDict):
    id: int
    name: str


def login_view(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            age = form.cleaned_data['age']

            request.session['age'] = age

            response = render(request, 'welcome.html', {
                'username': username,
                'age': age,
            })
            response.set_cookie(
                'username',
                username,
                max_age=settings.USERNAME_COOKIE_AGE,
            )
            return response
    else:
        form = LoginForm()

    return render(request, 'login.html', {'form': form})


def logout_view(request: HttpRequest) -> HttpResponse:
    response = redirect('login')
    response.delete_cookie('username')
    request.session.flush()
    return response


def book_list_view(request: HttpRequest) -> HttpResponse:
    books = cache.get('books_list')

    if books is None:

        books = list(Book.objects
            .select_related('author')
            .prefetch_related('reviews')
            .order_by('title')
            .all()
        )

        cache.set('books_list', books, 60 * 5)

    return render(request, 'book_list.html', {'books': books})  


def start_book_import_view(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        form = CSVImportForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = form.cleaned_data['csv_file']
            email = form.cleaned_data['email']
            saved_path = default_storage.save(f'imports/{csv_file.name}', csv_file)
            full_path = default_storage.path(saved_path)
            task = import_books_from_csv.delay(full_path, email)

            return redirect('task_status', task_id=task.id)
    else:
        form = CSVImportForm()

    return render(request, 'import_books.html', {'form': form})


def task_status_view(request: HttpRequest, task_id: str) -> HttpResponse:
    task = AsyncResult(task_id)
    context = {
        'task_id': task_id,
        'status': task.status,
        'result': task.result if task.ready() else None,
        'progress': task.info if task.status == 'PROGRESS' else None,
    }

    return render(request, 'task_status.html', context)


def analytics_view(request: HttpRequest) -> HttpResponse:
    authors = Author.objects.annotate(
        average_book_rating=Avg('books__reviews__rating'),
    ).order_by('name')

    books = Book.objects.select_related('author').annotate(
        review_count=Count('reviews'),
        average_rating=Avg('reviews__rating'),
    ).order_by('-review_count', '-average_rating', 'title')

    return render(request, 'analytics.html', {
        'authors': authors,
        'books': books,
    })


def raw_sql_view(request: HttpRequest) -> HttpResponse:
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT DISTINCT a.id, a.name
            FROM cookiesession_task_author a
            JOIN cookiesession_task_book b ON b.author_id = a.id
            JOIN cookiesession_task_review r ON r.book_id = b.id
            GROUP BY a.id, a.name, b.id
            HAVING COUNT(r.id) > 10
        """)
        authors: list[RawSQLAuthor] = [
            {'id': row[0], 'name': row[1]}
            for row in cursor.fetchall()
        ]

        cursor.execute("""
            SELECT COUNT(*)
            FROM cookiesession_task_book
        """)
        total_books = cursor.fetchone()[0]

    return render(request, 'raw_sql.html', {
        'authors': authors,
        'total_books': total_books,
    })


def build_book_documents() -> list[BookDocument]:
    books = Book.objects.select_related('author').prefetch_related('reviews').order_by('title')

    return [
        {
            'title': book.title,
            'author': book.author.name,
            'reviews': [
                {
                    'rating': review.rating,
                    'comment': review.comment,
                }
                for review in book.reviews.all()
            ],
        }
        for book in books
    ]


def mongo_books_view(request: HttpRequest) -> HttpResponse:
    mongo_books: list[dict[str, Any]] = []
    sync_message: str | None = None
    mongo_error: str | None = None
    performance: PerformanceData | None = None

    try:
        collection = get_books_collection()

        if request.method == 'POST':
            documents = build_book_documents()
            collection.delete_many({})

            if documents:
                collection.insert_many(documents)

            sync_message = f'Saved {len(documents)} books to MongoDB.'

        relational_start = time.perf_counter()
        relational_books = build_book_documents()
        relational_time = time.perf_counter() - relational_start

        mongo_start = time.perf_counter()
        mongo_books = list(collection.find({}, {'_id': 0}).sort('title', 1))
        mongo_time = time.perf_counter() - mongo_start

        performance = {
            'relational_time': relational_time,
            'mongo_time': mongo_time,
            'relational_count': len(relational_books),
            'mongo_count': len(mongo_books),
        }
    except ServerSelectionTimeoutError:
        mongo_error = (
            'Could not connect to MongoDB. Make sure MongoDB is running on '
            'mongodb://127.0.0.1:27017/.'
        )

    return render(request, 'mongo_books.html', {
        'mongo_books': mongo_books,
        'sync_message': sync_message,
        'mongo_error': mongo_error,
        'performance': performance,
    })