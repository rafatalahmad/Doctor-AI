from flask import Flask, request, render_template, redirect, make_response, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from jose import JWTError, jwt
import sqlite3



app = Flask(__name__)

# Secret key setup
app.secret_key = "your_secret_key"  # In production, use a secure secret key
ALGORITHM = "HS256"

# Database initialization
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            email TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# Initialize the database when the app starts
init_db()

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        print("POST request received")
        email = request.form.get('email')
        password = request.form.get('password')
        full_name = request.form.get('fullname')

        # Print form data for debugging
        print(f"Full Name: {full_name}")
        print(f"Email: {email}")
        print(f"Password: {password}")

        # Connect to database
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        # Check if user exists
        c.execute('SELECT * FROM users WHERE email = ?', (email,))
        if c.fetchone():
            conn.close()
            return render_template('signup.html', error="User already exists")
        
        # Insert new user
        hashed_password = generate_password_hash(password)
        c.execute('INSERT INTO users (email, password, full_name) VALUES (?, ?, ?)',
                 (email, hashed_password, full_name))
        conn.commit()
        conn.close()
         # تخزين المستخدم في الجلسة بعد إنشاء الحساب
        session["user"] = email
        # إعادة التوجيه إلى صفحة chatbot
        #return redirect(url_for("chatbot"))
        return redirect("http://localhost:8000")

        
        #return redirect('http://localhost:8000')
    
    return render_template('signup.html')

@app.route('/login', methods=['POST'])
def login():
    email = request.form.get('email')
    password = request.form.get('password')
    
    # Connect to database
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    
    # Get user data
    c.execute('SELECT * FROM users WHERE email = ?', (email,))
    user = c.fetchone()
    conn.close()
    
    if not user or not check_password_hash(user[1], password):
        return render_template('home.html', error="Invalid email or password")
    
    token = jwt.encode({"sub": email, "name": user[2]}, app.secret_key, algorithm=ALGORITHM)
    #return redirect(url_for("chatbot"))
    response = make_response(redirect("http://localhost:8000"))
    response.set_cookie('access_token', token)
    return response

@app.route('/verify-token')
def verify_token():
    token = request.cookies.get('access_token')
    if not token:
        return jsonify({"error": "Not authenticated"}), 401
    try:
        payload = jwt.decode(token, app.secret_key, algorithms=[ALGORITHM])
        return jsonify({"email": payload.get("sub")})
    except JWTError:
        return jsonify({"error": "Invalid token"}), 401


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)