from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Book, BookNote
from datetime import date

books_bp = Blueprint('books', __name__)

COVER_COLORS = ['#e8ff47', '#ff4757', '#47c4ff', '#b47fff', '#ff9f43', '#26de81', '#fd79a8', '#a29bfe']


@books_bp.route('/books')
@login_required
def index():
    status_filter = request.args.get('status', 'all')

    query = Book.query.filter_by(user_id=current_user.id)
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)

    books = query.order_by(Book.created_at.desc()).all()

    # Stats
    reading = Book.query.filter_by(user_id=current_user.id, status='reading').count()
    completed = Book.query.filter_by(user_id=current_user.id, status='completed').count()
    total = Book.query.filter_by(user_id=current_user.id).count()
    total_notes = BookNote.query.filter_by(user_id=current_user.id).count()

    return render_template('books/index.html',
        books=books,
        status_filter=status_filter,
        reading=reading,
        completed=completed,
        total=total,
        total_notes=total_notes,
        colors=COVER_COLORS
    )


@books_bp.route('/books/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        author = request.form.get('author', '').strip()
        total_pages = int(request.form.get('total_pages', 0))
        status = request.form.get('status', 'want_to_read')
        cover_color = request.form.get('cover_color', '#e8ff47')

        if title and author and total_pages > 0:
            book = Book(
                user_id=current_user.id,
                title=title,
                author=author,
                total_pages=total_pages,
                status=status,
                cover_color=cover_color,
                started_at=date.today() if status == 'reading' else None
            )
            db.session.add(book)
            db.session.commit()
            flash(f'"{title}" added to your library!', 'success')
            return redirect(url_for('books.detail', id=book.id))

    return render_template('books/add.html', colors=COVER_COLORS)


@books_bp.route('/books/<int:id>')
@login_required
def detail(id):
    book = Book.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    notes = BookNote.query.filter_by(book_id=id)\
        .order_by(BookNote.created_at.desc()).all()
    return render_template('books/detail.html', book=book, notes=notes)


@books_bp.route('/books/<int:id>/update-progress', methods=['POST'])
@login_required
def update_progress(id):
    book = Book.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    current_page = int(request.form.get('current_page', book.current_page))
    status = request.form.get('status', book.status)

    book.current_page = min(current_page, book.total_pages)
    book.status = status

    if status == 'completed' and not book.finished_at:
        book.finished_at = date.today()
        book.current_page = book.total_pages
        flash('📚 Book completed! Great work.', 'success')
    elif status == 'reading' and not book.started_at:
        book.started_at = date.today()

    db.session.commit()
    flash('Progress updated!', 'success')
    return redirect(url_for('books.detail', id=id))


@books_bp.route('/books/<int:id>/add-note', methods=['POST'])
@login_required
def add_note(id):
    book = Book.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    content = request.form.get('content', '').strip()
    page_number = request.form.get('page_number', type=int)
    note_type = request.form.get('note_type', 'insight')

    if content:
        note = BookNote(
            book_id=id,
            user_id=current_user.id,
            content=content,
            page_number=page_number,
            note_type=note_type
        )
        db.session.add(note)
        db.session.commit()
        flash('Note saved!', 'success')

    return redirect(url_for('books.detail', id=id))


@books_bp.route('/books/note/delete/<int:note_id>')
@login_required
def delete_note(note_id):
    note = BookNote.query.filter_by(id=note_id, user_id=current_user.id).first_or_404()
    book_id = note.book_id
    db.session.delete(note)
    db.session.commit()
    flash('Note deleted.', 'success')
    return redirect(url_for('books.detail', id=book_id))


@books_bp.route('/books/delete/<int:id>')
@login_required
def delete(id):
    book = Book.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(book)
    db.session.commit()
    flash('Book removed from library.', 'success')
    return redirect(url_for('books.index'))
