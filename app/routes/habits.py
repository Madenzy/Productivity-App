from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app import db
from app.models import HabitScore, DailyMission, SocialLog, GymSession
from datetime import date, timedelta

habits_bp = Blueprint('habits', __name__)


@habits_bp.route('/habits')
@login_required
def index():
    today = date.today()

    # Last 30 days of scores
    scores_30 = []
    for i in range(29, -1, -1):
        d = today - timedelta(days=i)
        s = HabitScore.query.filter_by(user_id=current_user.id, date=d).first()
        scores_30.append({
            'date': d.strftime('%b %d'),
            'score': s.score if s else 0
        })

    # Weekly averages (last 4 weeks)
    weekly_avgs = []
    for week in range(3, -1, -1):
        start = today - timedelta(days=(week + 1) * 7)
        end = today - timedelta(days=week * 7)
        scores = db.session.query(db.func.sum(HabitScore.score))\
            .filter(HabitScore.user_id == current_user.id)\
            .filter(HabitScore.date >= start)\
            .filter(HabitScore.date < end).scalar() or 0
        weekly_avgs.append({
            'week': f'Week -{week}' if week > 0 else 'This Week',
            'avg': scores
        })

    # Completion rates
    total_missions = DailyMission.query.filter_by(user_id=current_user.id).count()
    completed_missions = DailyMission.query.filter_by(user_id=current_user.id, completed=True).count()
    completion_rate = round((completed_missions / total_missions * 100) if total_missions else 0)

    # All-time stats
    all_time_score = db.session.query(db.func.sum(HabitScore.score))\
        .filter_by(user_id=current_user.id).scalar() or 0
    streak = current_user.get_streak()
    best_day = db.session.query(HabitScore)\
        .filter_by(user_id=current_user.id)\
        .order_by(HabitScore.score.desc()).first()

    return render_template('habits/index.html',
        scores_30=scores_30,
        weekly_avgs=weekly_avgs,
        completion_rate=completion_rate,
        all_time_score=all_time_score,
        streak=streak,
        best_day=best_day
    )
