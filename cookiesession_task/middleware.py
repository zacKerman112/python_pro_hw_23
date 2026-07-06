from collections.abc import Callable

from django.conf import settings
from django.http import HttpRequest, HttpResponseBase
from django.shortcuts import redirect
from django.core.cache import cache

class UsernameCookieMiddleware:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponseBase]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponseBase:
        username = request.COOKIES.get('username')
        is_books_page = request.path == '/books/'
        is_anonymous = not username

        if is_books_page and is_anonymous:
            cached_response = cache.get('anonymous_books_page')
            if cached_response:
                return cached_response

        allowed_paths = [
            '/login/',
            '/logout/',
            '/admin/',
            '/books/',
            '/tasks/',
            '/analytics/',
            '/raw-sql/',
            '/mongo-books/',
        ]

        is_allowed_path = any(request.path.startswith(path) for path in allowed_paths)
        if not is_allowed_path and not username:
            return redirect('login')

        response = self.get_response(request)

        if is_books_page and is_anonymous and response.status_code == 200:
            cache.set('anonymous_books_page', response, 60 * 5)

        if username and not request.path.startswith('/logout/'):
            response.set_cookie(
                'username',
                username,
                max_age=settings.USERNAME_COOKIE_AGE,
            )

        return response