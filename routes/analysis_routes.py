import sqlite3
from flask import Blueprint, render_template, session, redirect
from datetime import date, timedelta

analysis_bp = Blueprint("analysis", __name__)

@analysis_bp.route("/analysis")
def analysis():
    student_id = session.get("student_id")
    if not student_id:
        return redirect("/add-marks")

    conn = sqlite3.connect("database/database.db")
    cur = conn.cursor()

    today = date.today()
    last_7 = (today - timedelta(days=6)).isoformat()

    # Today total
    cur.execute("""
        SELECT SUM(study_time) FROM study_logs
        WHERE student_id=? AND date=?
    """, (student_id, today.isoformat()))
    today_time = cur.fetchone()[0] or 0

    # Last 7 days total
    cur.execute("""
        SELECT SUM(study_time) FROM study_logs
        WHERE student_id=? AND date>=?
    """, (student_id, last_7))
    week_time = cur.fetchone()[0] or 0

    # Subject-wise
    cur.execute("""
        SELECT subject, SUM(study_time)
        FROM study_logs
        WHERE student_id=?
        GROUP BY subject
    """, (student_id,))
    subject_times = cur.fetchall()

    # Dates studied (for streak)
    cur.execute("""
        SELECT DISTINCT date FROM study_logs
        WHERE student_id=?
        ORDER BY date DESC
    """, (student_id,))
    dates = [d[0] for d in cur.fetchall()]

    # 🔥 Streak calculation
    streak = 0
    check_day = today
    for d in dates:
        if d == check_day.isoformat():
            streak += 1
            check_day -= timedelta(days=1)
        else:
            break

    missed_warning = "Good consistency 👍"
    if streak == 0:
        missed_warning = "No study today ⚠️"
    elif streak < 3:
        missed_warning = "Consistency low – try daily study ⚠️"

    # Difficulty insight
    cur.execute("""
        SELECT subject, COUNT(*) FROM study_logs
        WHERE student_id=? AND difficulty='Hard'
        GROUP BY subject
    """, (student_id,))
    hard_topics = cur.fetchall()

    conn.close()

    return render_template(
        "analysis.html",
        today_time=today_time,
        week_time=week_time,
        subject_times=subject_times,
        streak=streak,
        warning=missed_warning,
        hard_topics=hard_topics
    )
