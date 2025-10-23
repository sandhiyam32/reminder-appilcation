from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_mysqldb import MySQL
from flask_bcrypt import Bcrypt

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Replace with a strong secret key

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = '...'  # Replace with your MySQL password
app.config['MYSQL_DB'] = '....'  # Your MySQL database name

mysql = MySQL(app)
bcrypt = Bcrypt(app)

# Home Route (Login Page)
@app.route('/')
def index():
    return render_template('login.html')

# Sign Up Route
@app.route('/signup', methods=['POST'])
def signup():
    username = request.form['username']
    email = request.form['email']
    password = bcrypt.generate_password_hash(request.form['password']).decode('utf-8')

    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)", (username, email, password))
    mysql.connection.commit()
    cur.close()

    flash('Registration successful! Please log in.', 'success')
    return redirect(url_for('index'))


# Help Page Route
@app.route('/help')
def help():
    return render_template('help.html')






# Sign In Route
@app.route('/signin', methods=['POST'])
def signin():
    email = request.form['email']
    password = request.form['password']

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE email = %s", (email,))
    user = cur.fetchone()
    cur.close()

    if user and bcrypt.check_password_hash(user[3], password):
        session['user_id'] = user[0]
        session['username'] = user[1]
        flash('Login successful!', 'success')
        return redirect(url_for('home'))  # Redirect to home page after login
    else:
        flash('Invalid email or password.', 'danger')
        return redirect(url_for('index'))

# Home Page Route (After Login)
@app.route('/home')
def home():
    if 'user_id' in session:
        return render_template('home.html', username=session['username'])
    else:
        flash('Please log in first.', 'warning')
        return redirect(url_for('index'))

# Logout Route
@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
