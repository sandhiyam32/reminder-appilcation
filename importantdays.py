from flask import Flask, render_template, request, redirect
from datetime import datetime
from plyer import notification
from apscheduler.schedulers.background import BackgroundScheduler
import mysql.connector

app = Flask(__name__)

# Database connection function
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="....",
        database="....."
    )

def create_table():
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255),
            date DATE,
            time TIME,
            notes TEXT,
            completed BOOLEAN DEFAULT FALSE,
            notified BOOLEAN DEFAULT FALSE
        )
    """)
    db.commit()
    cursor.close()
    db.close()

create_table()

def check_reminders():
    db = get_db_connection()
    cursor = db.cursor()
    
    current_date = datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.now().strftime("%H:%M")

    cursor.execute("SELECT id, name, notes FROM reminders WHERE date=%s AND time=%s AND notified=FALSE", 
                   (current_date, current_time))
    reminders = cursor.fetchall()

    for reminder in reminders:
        reminder_id, name, notes = reminder
        notification.notify(
            title=f"Important Reminder: {name}",
            message=f"Notes: {notes}" if notes else "No additional notes",
            timeout=10
        )
        cursor.execute("UPDATE reminders SET notified=TRUE WHERE id=%s", (reminder_id,))
        db.commit()
    
    cursor.close()
    db.close()

@app.route("/", methods=["GET", "POST"])
def index():
    db = get_db_connection()
    cursor = db.cursor()
    
    cursor.execute("SELECT id, name, date, time, notes, completed FROM reminders WHERE completed=FALSE")
    upcoming = cursor.fetchall()
    
    cursor.execute("SELECT id, name, date, time, notes, completed FROM reminders WHERE completed=TRUE")
    completed = cursor.fetchall()

    cursor.close()
    db.close()
    
    return render_template("importantdays.html", upcoming=upcoming, completed=completed)

@app.route("/add", methods=["POST"])
def add_reminder():
    name = request.form.get("name")
    date = request.form.get("date")
    time = request.form.get("time")
    notes = request.form.get("notes")

    if name and date and time:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("INSERT INTO reminders (name, date, time, notes) VALUES (%s, %s, %s, %s)", 
                       (name, date, time, notes))
        db.commit()
        cursor.close()
        db.close()
    
    return redirect("/")

@app.route("/delete/<int:reminder_id>")
def delete_reminder(reminder_id):
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("DELETE FROM reminders WHERE id=%s", (reminder_id,))
    db.commit()
    cursor.close()
    db.close()
    return redirect("/")

@app.route("/mark_done/<int:reminder_id>")
def mark_done(reminder_id):
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("UPDATE reminders SET completed=TRUE WHERE id=%s", (reminder_id,))
    db.commit()
    cursor.close()
    db.close()
    return redirect("/")

if __name__ == "__main__":
    scheduler = BackgroundScheduler()
    scheduler.add_job(check_reminders, "interval", seconds=35)
    scheduler.start()
    
    try:
        app.run(host="0.0.0.0", port=3031, debug=True)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()
