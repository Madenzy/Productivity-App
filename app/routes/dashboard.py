from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import DailyMission, HabitScore, SocialLog, GymSession, Book
from datetime import date, timedelta
from sqlalchemy import func

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/dashboard')
@login_required
def index():
    today = date.today()

    # Today's missions
    missions = DailyMission.query.filter_by(
        user_id=current_user.id, date=today
    ).order_by(DailyMission.completed).all()

    missions_done = sum(1 for m in missions if m.completed)
    missions_total = len(missions)

    # Streak
    streak = current_user.get_streak()

    # Today's score
    today_score = current_user.get_today_score()

    # Weekly scores (last 7 days)
    weekly_scores = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        s = HabitScore.query.filter_by(user_id=current_user.id, date=d).first()
        weekly_scores.append({
            'day': d.strftime('%a'),
            'score': s.score if s else 0
        })

    # Recent social logs
    recent_social = SocialLog.query.filter_by(user_id=current_user.id)\
        .order_by(SocialLog.date.desc()).limit(3).all()

    # Recent gym sessions
    recent_gym = GymSession.query.filter_by(user_id=current_user.id)\
        .order_by(GymSession.date.desc()).limit(3).all()

    # Active books
    active_books = Book.query.filter_by(
        user_id=current_user.id, status='reading'
    ).limit(3).all()

    # Total stats
    total_social = SocialLog.query.filter_by(user_id=current_user.id).count()
    total_gym = GymSession.query.filter_by(user_id=current_user.id).count()
    total_books_done = Book.query.filter_by(user_id=current_user.id, status='completed').count()

    return render_template('dashboard/index.html',
        missions=missions,
        missions_done=missions_done,
        missions_total=missions_total,
        streak=streak,
        today_score=today_score,
        weekly_scores=weekly_scores,
        recent_social=recent_social,
        recent_gym=recent_gym,
        active_books=active_books,
        total_social=total_social,
        total_gym=total_gym,
        total_books_done=total_books_done
    )


@dashboard_bp.route('/missions/add', methods=['POST'])
@login_required
def add_mission():
    title = request.form.get('title', '').strip()
    category = request.form.get('category', 'general')
    points = int(request.form.get('points', 5))

    if title:
        mission = DailyMission(
            user_id=current_user.id,
            title=title,
            category=category,
            points=points,
            date=date.today()
        )
        db.session.add(mission)
        db.session.commit()
        flash('Mission added!', 'success')

    return redirect(url_for('dashboard.index'))


@dashboard_bp.route('/missions/complete/<int:id>')
@login_required
def complete_mission(id):
    mission = DailyMission.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    if not mission.completed:
        mission.completed = True
        db.session.commit()
        HabitScore.add_points(current_user.id, mission.points)
        flash(f'+{mission.points} points! Mission complete.', 'success')
    return redirect(url_for('dashboard.index'))


@dashboard_bp.route('/missions/delete/<int:id>')
@login_required
def delete_mission(id):
    mission = DailyMission.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    if mission.completed:
        HabitScore.add_points(current_user.id, -mission.points)
    db.session.delete(mission)
    db.session.commit()
    flash('Mission removed.', 'success')
    return redirect(url_for('dashboard.index'))
