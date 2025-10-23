from flask import Flask, render_template, request, redirect, session, url_for
from datetime import datetime
from plyer import notification
from apscheduler.schedulers.background import BackgroundScheduler
import mysql.connector

app = Flask(__name__)
app.secret_key = "your_secret_key"  # Needed for session management

# Connect to MySQL Database
db = mysql.connector.connect(
    host="localhost",
    user="root",   # Change if needed
    password="......",   # Change if needed
    database="....."
)
cursor = db.cursor()
@app.route("/home")
def go_home():
    return redirect(url_for("home"))

# Function to check tasks and send notifications
def check_tasks():
    current_time = datetime.now().strftime("%H:%M")
    cursor.execute("SELECT name, notes FROM daily_tasks WHERE time = %s AND completed = FALSE", (current_time,))
    tasks = cursor.fetchall()
    for task in tasks:
        notification.notify(
            title=f"Reminder: {task[0]}",
            message=f"Notes: {task[1]}" if task[1] else "No additional notes",
            timeout=10
        )

@app.route("/", methods=["GET"])
def daily():
    if "user_id" not in session:
        return redirect("/login")  # Ensure user is logged in
    
    user_id = session["user_id"]
    cursor.execute("SELECT id, name, time, notes, completed FROM daily_tasks WHERE user_id = %s", (user_id,))
    tasks = cursor.fetchall()

    return render_template("daily.html", tasks=tasks)

@app.route("/add", methods=["POST"])
def add_task():
    if "user_id" not in session:
        return redirect("/login")

    name = request.form.get("name")
    time = request.form.get("time")
    notes = request.form.get("notes")
    user_id = session["user_id"]

    if name and time:
        cursor.execute("INSERT INTO daily_tasks (user_id, name, time, notes) VALUES (%s, %s, %s, %s)",
                       (user_id, name, time, notes))
        db.commit()
    
    return redirect("/")

@app.route("/delete/<int:task_id>")
def delete_task(task_id):
    if "user_id" not in session:
        return redirect("/login")

    user_id = session["user_id"]
    cursor.execute("DELETE FROM daily_tasks WHERE id = %s AND user_id = %s", (task_id, user_id))
    db.commit()

    return redirect("/")

@app.route("/mark_done/<int:task_id>")
def mark_done(task_id):
    if "user_id" not in session:
        return redirect("/login")

    user_id = session["user_id"]
    cursor.execute("UPDATE daily_tasks SET completed = TRUE WHERE id = %s AND user_id = %s", (task_id, user_id))
    db.commit()

    return redirect("/")

if __name__ == "__main__":
    scheduler = BackgroundScheduler()
    scheduler.add_job(check_tasks, "interval", seconds=35)
    scheduler.start()

    try:
        app.run(host="0.0.0.0", port=3033, debug=True)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()
