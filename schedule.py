from flask import Flask, render_template, request, redirect, url_for
import mysql.connector

app = Flask(__name__)

# Database connection function
def get_db_connection():
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="....",
        database="....",
        
    )
    return db

# Create table if not exists
db = get_db_connection()
cursor = db.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS class_schedule (
        id INT AUTO_INCREMENT PRIMARY KEY,
        day VARCHAR(20) NOT NULL,
        time_slot VARCHAR(50) NOT NULL,
        subject VARCHAR(255) NOT NULL,
        location VARCHAR(255) NOT NULL,
        is_done TINYINT(1) DEFAULT 0
    )
""")
db.commit()
cursor.close()
db.close()

@app.route('/')
def index():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)  # Use dictionary=True for better JSON output
    cursor.execute("SELECT * FROM class_schedule")
    classes = cursor.fetchall()
    cursor.close()
    db.close()
    return render_template('schedule.html', classes=classes)

@app.route('/add', methods=['POST'])
def add_class():
    day = request.form.get('day')
    time_slot = request.form.get('time_slot')
    subject = request.form.get('subject')
    location = request.form.get('location')

    print(f"📥 Received Data: {day}, {time_slot}, {subject}, {location}")  # Debugging output

    # Validate if all fields are filled
    if not all([day, time_slot, subject, location]):
        print("❌ Missing form data!")  # Debugging output
        return "Missing form data", 400

    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("INSERT INTO class_schedule (day, time_slot, subject, location) VALUES (%s, %s, %s, %s)",
                   (day, time_slot, subject, location))
    db.commit()
    cursor.close()
    db.close()

    print("✅ Data inserted successfully!")  # Debugging output
    return redirect(url_for('index'))

@app.route('/done/<int:class_id>')
def mark_done(class_id):
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("UPDATE class_schedule SET is_done = 1 WHERE id = %s", (class_id,))
    db.commit()
    cursor.close()
    db.close()
    print(f"✅ Marked class {class_id} as done!")  # Debugging output
    return redirect(url_for('index'))

@app.route('/delete/<int:class_id>')
def delete_class(class_id):
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("DELETE FROM class_schedule WHERE id = %s", (class_id,))
    db.commit()
    cursor.close()
    db.close()
    print(f"🗑️ Deleted class {class_id}")  # Debugging output
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5011)
