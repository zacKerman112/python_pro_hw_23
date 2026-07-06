from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('books/', views.book_list_view, name='book_list'),
    path('books/import/', views.start_book_import_view, name='book_import'),
    path('tasks/<str:task_id>/', views.task_status_view, name='task_status'),
    path('analytics/', views.analytics_view, name='analytics'),
    path('raw-sql/', views.raw_sql_view, name='raw_sql'),
    path('mongo-books/', views.mongo_books_view, name='mongo_books'),
]