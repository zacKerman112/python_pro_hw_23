# Homework 23 Report

## 1. Sessions and Cookies

### Goal
The goal was to create a form where the user enters a username and age. The username is stored in cookies, while the age is stored in the session.

### Implementation
I created `login_view()` in `cookiesession_task/views.py`.  
When the form is submitted with valid data, the age is saved in `request.session`, and the username is saved as a cookie using `response.set_cookie()`.

I also created a welcome page that displays the username and age, and a logout view that removes the cookie and clears the session.

### Files
- `cookiesession_task/views.py`
- `templates/login.html`
- `templates/welcome.html`

## 2. Custom Middleware

### Goal
The middleware checks whether the user has a username cookie and controls access to pages.

### Implementation
I created `UsernameCookieMiddleware` in `cookiesession_task/middleware.py`.  
It checks the `username` cookie, redirects anonymous users to the login page when needed, and refreshes the cookie expiration time for active users.

It also caches the anonymous books page response for better performance.

### Files
- `cookiesession_task/middleware.py`

## 3. Books, Authors, and Reviews

### Goal
The project includes models for authors, books, and reviews.

### Implementation
I created three models:
- `Author`
- `Book`
- `Review`

Books are connected to authors, and reviews are connected to books.

### Files
- `cookiesession_task/models.py`

## 4. Caching

### Goal
The books list page should use caching to avoid unnecessary database queries.

### Implementation
In `book_list_view()`, I first check if the books list exists in cache. If it does not exist, the data is loaded from the database and saved in cache for 5 minutes.

### Files
- `cookiesession_task/views.py`
- `templates/book_list.html`

## 5. CSV Import with Celery

### Goal
The user can upload a CSV file with books and reviews. The import runs as a background task.

### Implementation
I created a Celery task called `import_books_from_csv()`.  
It reads the CSV file, creates or updates books and authors, creates reviews, tracks progress, and sends an email when the import is completed.

### Files
- `cookiesession_task/tasks.py`
- `cookiesession_task/views.py`
- `templates/import_books.html`
- `templates/task_status.html`

## 6. Analytics

### Goal
The analytics page shows aggregated information about authors, books, and reviews.

### Implementation
I used Django ORM annotations with `Avg` and `Count` to calculate average ratings and review counts.

### Files
- `cookiesession_task/views.py`
- `templates/analytics.html`

## 7. Raw SQL

### Goal
The project includes examples of raw SQL queries.

### Implementation
I used `connection.cursor()` to execute SQL queries directly and render the results on the raw SQL page.

### Files
- `cookiesession_task/views.py`
- `templates/raw_sql.html`

## 8. MongoDB

### Goal
The project demonstrates saving book data into MongoDB and comparing relational database access with MongoDB access.

### Implementation
I created a MongoDB connection helper and a view that syncs book data from the relational database into MongoDB. The page also displays basic performance timing for both approaches.

### Files
- `cookiesession_task/mongo.py`
- `cookiesession_task/views.py`
- `templates/mongo_books.html`

## Conclusion

In this homework, I practiced working with Django sessions, cookies, middleware, caching, Celery background tasks, raw SQL, ORM aggregation, and MongoDB integration.