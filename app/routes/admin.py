from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models import User, DailyMission, SocialLog, GymSession, HabitScore, Book
from datetime import date, timedelta
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Admin access required.', 'error')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/admin')
@login_required
@admin_required
def index():
    # Stats
    total_users = User.query.count()
    pending_users = User.query.filter_by(is_approved=False, is_admin=False).count()
    active_today = db.session.query(func.count(func.distinct(HabitScore.user_id)))\
        .filter(HabitScore.date == date.today()).scalar() or 0

    total_missions = DailyMission.query.count()
    total_social = SocialLog.query.count()
    total_gym = GymSession.query.count()
    total_books = Book.query.count()

    # Recent users
    recent_users = User.query.order_by(User.created_at.desc()).limit(10).all()

    # Top users by score
    top_users = db.session.query(
        User, func.sum(HabitScore.score).label('total_score')
    ).join(HabitScore).group_by(User.id)\
     .order_by(func.sum(HabitScore.score).desc()).limit(5).all()

    # Activity last 7 days
    activity = []
    for i in range(6, -1, -1):
        d = date.today() - timedelta(days=i)
        count = HabitScore.query.filter(HabitScore.date == d).count()
        activity.append({'day': d.strftime('%a'), 'count': count})

    return render_template('admin/index.html',
        total_users=total_users,
        pending_users=pending_users,
        active_today=active_today,
        total_missions=total_missions,
        total_social=total_social,
        total_gym=total_gym,
        total_books=total_books,
        recent_users=recent_users,
        top_users=top_users,
        activity=activity
    )


@admin_bp.route('/admin/users')
@login_required
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=all_users)


@admin_bp.route('/admin/approve/<int:user_id>')
@login_required
@admin_required
def approve_user(user_id):
    user = User.query.get_or_404(user_id)
    user.is_approved = True
    db.session.commit()
    flash(f'{user.username} approved!', 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/admin/reject/<int:user_id>')
@login_required
@admin_required
def reject_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.is_admin:
        flash('Cannot remove admin.', 'error')
        return redirect(url_for('admin.users'))
    db.session.delete(user)
    db.session.commit()
    flash(f'User rejected and removed.', 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/admin/toggle-admin/<int:user_id>')
@login_required
@admin_required
def toggle_admin(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("Can't change your own admin status.", 'error')
        return redirect(url_for('admin.users'))
    user.is_admin = not user.is_admin
    db.session.commit()
    status = 'granted admin' if user.is_admin else 'removed admin from'
    flash(f'Successfully {status} {user.username}.', 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/admin/delete-user/<int:user_id>')
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("Can't delete yourself.", 'error')
        return redirect(url_for('admin.users'))
    db.session.delete(user)
    db.session.commit()
    flash(f'User {user.username} deleted.', 'success')
    return redirect(url_for('admin.users'))
