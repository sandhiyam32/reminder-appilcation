from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime
from plyer import notification
from apscheduler.schedulers.background import BackgroundScheduler
import mysql.connector

app = Flask(__name__)

# ✅ MySQL Database Connection
conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='....',
    database='....'
)
cursor = conn.cursor()

# 🔔 Function to check for upcoming payments
def check_payments():
    global conn, cursor  # Use the global database connection

    today = datetime.now().date()
    current_time = datetime.now().strftime('%H:%M:%S')  
    weekday = datetime.now().strftime('%A')  

    print(f"Checking payments at {current_time} on {today} ({weekday})")  

    # One-time payments (notified = 0 ensures they aren't duplicated)
    cursor.execute(
        "SELECT id, title, amount FROM payments2 WHERE due_date = %s AND reminder_time BETWEEN SUBTIME(%s, '00:01:00') AND ADDTIME(%s, '00:01:00') AND notified = 0 AND frequency = 'one-time'",
        (today, current_time, current_time)
    )
    payments = cursor.fetchall()

    # Weekly payments
    cursor.execute(
        "SELECT id, title, amount FROM payments2 WHERE day_of_week = %s AND reminder_time BETWEEN SUBTIME(%s, '00:01:00') AND ADDTIME(%s, '00:01:00') AND frequency = 'weekly'",
        (weekday, current_time, current_time)
    )
    payments += cursor.fetchall()

    # Monthly payments
    cursor.execute(
        "SELECT id, title, amount FROM payments2 WHERE DAY(due_date) = %s AND reminder_time BETWEEN SUBTIME(%s, '00:01:00') AND ADDTIME(%s, '00:01:00') AND frequency = 'monthly'",
        (today.day, current_time, current_time)
    )
    payments += cursor.fetchall()

    # 🔔 Send Notifications
    for payment in payments:
        print(f"Notifying: {payment[1]} - ₹{payment[2]}")  

        notification.notify(
            title=f"Payment Reminder: {payment[1]}",
            message=f"Amount: ₹{payment[2]}",
            timeout=10
        )

        # Mark one-time payments as notified
        cursor.execute("UPDATE payments2 SET notified = 1 WHERE id = %s AND frequency = 'one-time'", (payment[0],))

    conn.commit()  

@app.route('/')
def index():
    cursor.execute("SELECT * FROM payments2 ORDER BY due_date ASC")
    payments = cursor.fetchall()
    return render_template('payment.html', payments=payments)

@app.route('/add_payment', methods=['POST'])
def add_payment():
    title = request.form['title']
    due_date = request.form.get('due_date') or None
    amount = request.form['amount']
    frequency = request.form['frequency']
    day_of_week = request.form.get('day_of_week') or None
    reminder_time = request.form['reminder_time']  

    if title and amount and reminder_time:
        cursor.execute(
            "INSERT INTO payments2 (title, due_date, amount, frequency, day_of_week, reminder_time) VALUES (%s, %s, %s, %s, %s, %s)",
            (title, due_date, amount, frequency, day_of_week, reminder_time)
        )
        conn.commit()

    return redirect(url_for('index'))

@app.route('/delete_payment/<int:payment_id>')
def delete_payment(payment_id):
    cursor.execute("DELETE FROM payments2 WHERE id = %s", (payment_id,))
    conn.commit()
    return redirect(url_for('index'))

if __name__ == '__main__':
    scheduler = BackgroundScheduler()
    scheduler.add_job(check_payments, 'interval', seconds=35)  
    scheduler.start()

    print("Scheduler started...")  

    try:
        app.run(debug=True, port=8088, use_reloader=False)  
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()
