# GrowthOS — Personal Discipline System

A full-stack Flask app with PostgreSQL to track your social growth, gym progress, book reading, and daily discipline score.

---

## Features

- **Dashboard** — Daily missions, score, streak, weekly chart
- **Social Tracker** — Log interactions with confidence rating, outcome, notes
- **Gym Tracker** — Log exercises with sets/reps/weight, progression suggestions, history charts
- **Book Library** — Track books, reading progress (page by page), notes & insights per book
- **Score & Habits** — 30-day score chart, weekly averages, completion rates
- **Admin Panel** — Approve/reject users, leaderboard, platform stats, user management

---

## Setup

### 1. Clone & install dependencies

```bash
cd growthOS
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Create PostgreSQL database

```sql
CREATE DATABASE growthos;
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env with your database credentials and a strong SECRET_KEY
```

`.env` example:
```
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=change-this-to-something-random-and-long
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/growthos
```

### 4. Run database migrations

```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### 5. Run the app

```bash
flask run
```

Visit: http://localhost:5000

---

## First User = Admin

The **first account you register** is automatically:
- Approved (no approval needed)
- Given admin access

All subsequent users require admin approval before they can log in.

---

## Scoring System

| Action              | Points  |
|---------------------|---------|
| Complete a mission  | +5–+20  |
| Log social interaction | +15  |
| Log gym session     | +10     |

Scores are tracked per day and feed into streak calculation.

---

## Project Structure

```
growthOS/
├── run.py                  # Entry point
├── .env                    # Environment config (not committed)
├── requirements.txt
└── app/
    ├── __init__.py         # App factory
    ├── models.py           # All database models
    ├── routes/
    │   ├── auth.py         # Login, register, logout
    │   ├── dashboard.py    # Dashboard + missions
    │   ├── social.py       # Social tracker
    │   ├── gym.py          # Gym tracker
    │   ├── habits.py       # Score & habits
    │   ├── books.py        # Book library
    │   └── admin.py        # Admin panel
    ├── templates/
    │   ├── base.html       # Main layout (sidebar + topbar)
    │   ├── auth_base.html  # Auth-only layout
    │   ├── auth/
    │   ├── dashboard/
    │   ├── social/
    │   ├── gym/
    │   ├── books/
    │   ├── habits/
    │   └── admin/
    └── static/
        ├── css/main.css
        └── js/main.js
```

---

## Tech Stack

- **Backend**: Flask, SQLAlchemy, Flask-Login, Flask-Migrate
- **Database**: PostgreSQL
- **Frontend**: Vanilla HTML/CSS/JS + Chart.js
- **Fonts**: Bebas Neue, DM Sans, JetBrains Mono
