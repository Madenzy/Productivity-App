from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import SocialLog, HabitScore
from datetime import date, timedelta
from sqlalchemy import func

social_bp = Blueprint('social', __name__)


@social_bp.route('/social')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    logs = SocialLog.query.filter_by(user_id=current_user.id)\
        .order_by(SocialLog.date.desc())\
        .paginate(page=page, per_page=10)

    # Stats
    total = SocialLog.query.filter_by(user_id=current_user.id).count()
    avg_confidence = db.session.query(func.avg(SocialLog.confidence))\
        .filter_by(user_id=current_user.id).scalar() or 0

    # This week
    week_ago = date.today() - timedelta(days=7)
    this_week = SocialLog.query.filter_by(user_id=current_user.id)\
        .filter(SocialLog.date >= week_ago).count()

    # Confidence trend (last 10 entries)
    recent = SocialLog.query.filter_by(user_id=current_user.id)\
        .order_by(SocialLog.date.desc()).limit(10).all()
    confidence_trend = [{'date': l.date.strftime('%b %d'), 'confidence': l.confidence} for l in reversed(recent)]

    locations = db.session.query(SocialLog.location, func.count(SocialLog.id))\
        .filter_by(user_id=current_user.id)\
        .group_by(SocialLog.location).all()

    return render_template('social/index.html',
        logs=logs,
        total=total,
        avg_confidence=round(avg_confidence, 1),
        this_week=this_week,
        confidence_trend=confidence_trend,
        locations=locations
    )


@social_bp.route('/social/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        person_name = request.form.get('person_name', '').strip()
        location = request.form.get('location', '').strip()
        confidence = int(request.form.get('confidence', 5))
        outcome = request.form.get('outcome', 'neutral')
        notes = request.form.get('notes', '').strip()
        log_date = request.form.get('date', str(date.today()))

        if person_name and location:
            log = SocialLog(
                user_id=current_user.id,
                person_name=person_name,
                location=location,
                confidence=confidence,
                outcome=outcome,
                notes=notes,
                date=log_date
            )
            db.session.add(log)
            db.session.commit()
            HabitScore.add_points(current_user.id, 15)
            flash('+15 points! Social interaction logged.', 'success')
            return redirect(url_for('social.index'))

    return render_template('social/add.html')


@social_bp.route('/social/delete/<int:id>')
@login_required
def delete(id):
    log = SocialLog.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(log)
    db.session.commit()
    flash('Log deleted.', 'success')
    return redirect(url_for('social.index'))
