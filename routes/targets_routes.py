import sqlite3
from flask import Blueprint, render_template, request, session, redirect

targets_bp = Blueprint("targets", __name__)

# ==========================
# VIEW TARGETS
# ==========================
@targets_bp.route("/targets")
def targets():
    student_id = session.get("student_id")
    if not student_id:
        return redirect("/add-marks")

    conn = sqlite3.connect("database/database.db")
    conn.row_factory = sqlite3.Row   # ⭐ IMPORTANT
    cur = conn.cursor()

    cur.execute("""
        SELECT id, goal_name, target_date, status, progress, effort_needed
        FROM goals
        WHERE student_id = ?
        ORDER BY target_date
    """, (student_id,))

    goals = cur.fetchall()
    conn.close()

    return render_template("targets.html", goals=goals)


# ==========================
# ADD GOAL
# ==========================
@targets_bp.route("/add-goal", methods=["GET", "POST"])
def add_goal():
    student_id = session.get("student_id")
    if not student_id:
        return redirect("/add-marks")

    if request.method == "POST":
        goal_name = request.form["goal_name"]
        target_date = request.form["target_date"]
        progress = int(request.form["progress"])
        effort_needed = request.form["effort_needed"]

        status = "Achieved" if progress >= 100 else "Pending"

        conn = sqlite3.connect("database/database.db")
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO goals
            (student_id, goal_name, target_date, status, progress, effort_needed)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            student_id,
            goal_name,
            target_date,
            status,
            progress,
            effort_needed
        ))

        conn.commit()
        conn.close()

        return redirect("/targets")

    return render_template("add_goal.html")


# ==========================
# DELETE GOAL
# ==========================
@targets_bp.route("/delete-goal/<int:goal_id>")
def delete_goal(goal_id):
    student_id = session.get("student_id")
    if not student_id:
        return redirect("/add-marks")

    conn = sqlite3.connect("database/database.db")
    cur = conn.cursor()

    cur.execute("""
        DELETE FROM goals
        WHERE id = ? AND student_id = ?
    """, (goal_id, student_id))

    conn.commit()
    conn.close()

    return redirect("/targets")
