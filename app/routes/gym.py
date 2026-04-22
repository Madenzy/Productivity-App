from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import GymSession, HabitScore
from datetime import date, timedelta, datetime
from sqlalchemy import func


gym_bp = Blueprint('gym', __name__)


@gym_bp.route('/gym')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    sessions = GymSession.query.filter_by(user_id=current_user.id)\
        .order_by(GymSession.date.desc())\
        .paginate(page=page, per_page=15)

    # Stats
    total_sessions = GymSession.query.filter_by(user_id=current_user.id).count()
    week_ago = date.today() - timedelta(days=7)
    this_week = GymSession.query.filter_by(user_id=current_user.id)\
        .filter(GymSession.date >= week_ago).count()

    # Exercises done (distinct)
    exercises = db.session.query(GymSession.exercise, func.count(GymSession.id).label('count'),
                                  func.max(GymSession.weight).label('max_weight'))\
        .filter_by(user_id=current_user.id)\
        .group_by(GymSession.exercise)\
        .order_by(func.count(GymSession.id).desc()).all()

    return render_template('gym/index.html',
        sessions=sessions,
        total_sessions=total_sessions,
        this_week=this_week,
        exercises=exercises
    )


@gym_bp.route('/gym/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        exercise = request.form.get('exercise', '').strip()
        sets = int(request.form.get('sets', 3))
        reps = int(request.form.get('reps', 8))
        weight = float(request.form.get('weight', 0))
        unit = request.form.get('unit', 'kg')
        notes = request.form.get('notes', '').strip()
        

        date_str = request.form.get('date')

        if date_str:
            session_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        else:
            session_date = date.today()

        if exercise:
            session = GymSession(
                user_id=current_user.id,
                exercise=exercise,
                sets=sets,
                reps=reps,
                weight=weight,
                unit=unit,
                notes=notes,
                date=session_date
            )
            db.session.add(session)
            db.session.commit()
            HabitScore.add_points(current_user.id, 10)
            flash('+10 points! Gym session logged.', 'success')
            return redirect(url_for('gym.index'))

    # Get last session suggestion per exercise
    raw_sessions = db.session.query(
    GymSession.exercise,
    func.max(GymSession.weight).label('last_weight')
    ).filter_by(user_id=current_user.id).group_by(GymSession.exercise).all()

    last_sessions = [
        {
            "exercise": row.exercise,
            "last_weight": float(row.last_weight) if row.last_weight else 0
        }
        for row in raw_sessions
    ]

    return render_template('gym/add.html', last_sessions=last_sessions)


@gym_bp.route('/gym/exercise/<exercise>')
@login_required
def exercise_history(exercise):
    history = GymSession.query.filter_by(
        user_id=current_user.id, exercise=exercise
    ).order_by(GymSession.date.asc()).all()

    chart_data = [{'date': s.date.strftime('%b %d'), 'weight': s.weight} for s in history]

    return render_template('gym/exercise_history.html',
        exercise=exercise,
        history=history,
        chart_data=chart_data
    )


@gym_bp.route('/gym/delete/<int:id>')
@login_required
def delete(id):
    session = GymSession.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(session)
    db.session.commit()
    flash('Session deleted.', 'success')
    return redirect(url_for('gym.index'))
