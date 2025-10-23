from flask import Flask, render_template, request, redirect, url_for
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

# ✅ MySQL Database Connection
try:
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='....',
        database='....'
    )
    if conn.is_connected():
        print("✅ Connected to MySQL database 'premi'")
    cursor = conn.cursor()
except Error as e:
    print(f"❌ Error connecting to MySQL: {e}")

@app.route('/')
def index():
    cursor.execute("SELECT id, name, is_completed FROM tasks WHERE status = 'today'")
    today_tasks = cursor.fetchall()

    cursor.execute("SELECT id, name, is_completed FROM tasks WHERE status = 'tomorrow'")
    tomorrow_tasks = cursor.fetchall()

    return render_template('shopping.html', today_tasks=today_tasks, tomorrow_tasks=tomorrow_tasks)

@app.route('/add_task', methods=['POST'])
def add_task():
    task = request.form.get('task')
    if task:
        try:
            cursor.execute("INSERT INTO tasks (name, status, is_completed) VALUES (%s, 'today', 0)", (task,))
            conn.commit()
            print(f"✅ Task '{task}' added successfully!")
        except Error as e:
            print(f"❌ SQL Error: {e}")
    return redirect(url_for('index'))

@app.route('/move_to_tomorrow', methods=['POST'])
def move_to_tomorrow():
    task_id = request.form.get('task_id')
    if task_id:
        try:
            cursor.execute("UPDATE tasks SET status = 'tomorrow' WHERE id = %s", (task_id,))
            conn.commit()
            print(f"✅ Task ID {task_id} moved to tomorrow!")
        except Error as e:
            print(f"❌ Failed to move task: {e}")
    return redirect(url_for('index'))

@app.route('/mark_completed', methods=['POST'])
def mark_completed():
    task_id = request.form.get('task_id')
    if task_id:
        try:
            cursor.execute("UPDATE tasks SET is_completed = 1 WHERE id = %s", (task_id,))
            conn.commit()
            print(f"✅ Task ID {task_id} marked as completed!")
        except Error as e:
            print(f"❌ Failed to mark task as completed: {e}")
    return redirect(url_for('index'))

@app.route('/delete_task', methods=['POST'])
def delete_task():
    task_id = request.form.get('task_id')
    if task_id:
        try:
            cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
            conn.commit()
            print(f"✅ Task ID {task_id} deleted successfully!")
        except Error as e:
            print(f"❌ Failed to delete task: {e}")
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=8080)
