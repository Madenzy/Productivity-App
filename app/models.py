from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_approved = db.Column(db.Boolean, default=False)
    avatar_color = db.Column(db.String(7), default='#e8ff47')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    missions = db.relationship('DailyMission', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    social_logs = db.relationship('SocialLog', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    gym_sessions = db.relationship('GymSession', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    habit_scores = db.relationship('HabitScore', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    books = db.relationship('Book', backref='user', lazy='dynamic', cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_today_score(self):
        today = date.today()
        score = HabitScore.query.filter_by(user_id=self.id, date=today).first()
        return score.score if score else 0

    def get_streak(self):
        scores = HabitScore.query.filter_by(user_id=self.id)\
            .order_by(HabitScore.date.desc()).all()
        streak = 0
        prev = date.today()
        for s in scores:
            diff = (prev - s.date).days
            if diff <= 1 and s.score > 0:
                streak += 1
                prev = s.date
            else:
                break
        return streak

    def __repr__(self):
        return f'<User {self.username}>'


class DailyMission(db.Model):
    __tablename__ = 'daily_missions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), default='general')  # social, gym, health, general
    completed = db.Column(db.Boolean, default=False)
    points = db.Column(db.Integer, default=5)
    date = db.Column(db.Date, default=date.today)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Mission {self.title}>'


class SocialLog(db.Model):
    __tablename__ = 'social_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    person_name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    confidence = db.Column(db.Integer, nullable=False)  # 1-10
    outcome = db.Column(db.String(50), default='neutral')  # positive, neutral, negative
    notes = db.Column(db.Text)
    date = db.Column(db.Date, default=date.today)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<SocialLog {self.person_name}>'


class GymSession(db.Model):
    __tablename__ = 'gym_sessions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    exercise = db.Column(db.String(100), nullable=False)
    sets = db.Column(db.Integer, nullable=False)
    reps = db.Column(db.Integer, nullable=False)
    weight = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(5), default='kg')
    notes = db.Column(db.Text)
    date = db.Column(db.Date, default=date.today)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def get_previous(self):
        return GymSession.query.filter_by(
            user_id=self.user_id,
            exercise=self.exercise
        ).filter(GymSession.date < self.date)\
         .order_by(GymSession.date.desc()).first()

    def __repr__(self):
        return f'<GymSession {self.exercise}>'


class HabitScore(db.Model):
    __tablename__ = 'habit_scores'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    score = db.Column(db.Integer, default=0)
    date = db.Column(db.Date, default=date.today)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint('user_id', 'date', name='unique_user_date_score'),)

    @staticmethod
    def add_points(user_id, points):
        today = date.today()
        score = HabitScore.query.filter_by(user_id=user_id, date=today).first()
        if score:
            score.score += points
        else:
            score = HabitScore(user_id=user_id, score=points, date=today)
            db.session.add(score)
        db.session.commit()

    def __repr__(self):
        return f'<HabitScore {self.score} on {self.date}>'


class Book(db.Model):
    __tablename__ = 'books'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    total_pages = db.Column(db.Integer, nullable=False)
    current_page = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='reading')  # reading, completed, paused, want_to_read
    cover_color = db.Column(db.String(7), default='#e8ff47')
    started_at = db.Column(db.Date)
    finished_at = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    notes = db.relationship('BookNote', backref='book', lazy='dynamic', cascade='all, delete-orphan')

    def progress_percent(self):
        if self.total_pages == 0:
            return 0
        return round((self.current_page / self.total_pages) * 100)

    def __repr__(self):
        return f'<Book {self.title}>'


class BookNote(db.Model):
    __tablename__ = 'book_notes'

    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    page_number = db.Column(db.Integer)
    note_type = db.Column(db.String(20), default='insight')  # insight, quote, question, summary
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<BookNote p.{self.page_number}>'
