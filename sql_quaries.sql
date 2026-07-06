def raw_sql_quaries(request):
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT DISTINCT a.id, a.name
            FROM cookiesession_task_author a
            JOIN cookiesession_task_book b ON b.author_id = a.id
            JOIN cookiesession_task_review r ON r.book_id = b.id
            GROUP BY a.id, a.name, b.id
            HAVING COUNT(r.id) > 10
        """)
        authors = [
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