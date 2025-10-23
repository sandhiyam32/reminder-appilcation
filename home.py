from flask import Flask, render_template, request, redirect, session, url_for
import mysql.connector

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Needed for session management

# Database connection
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database=""
    )

@app.route('/home')
def home():
    if 'user' not in session:
        return redirect(url_for('login'))  # Redirect to login if not logged in
    return render_template('home.html')

@app.route("/home")
def go_home():
    return redirect(url_for("daily"))  # Redirects correctly to daily page


@app.route("/")
def home():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("home.html")

@app.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect("/login")



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=True)
