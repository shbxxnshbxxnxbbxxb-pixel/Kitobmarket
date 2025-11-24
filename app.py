from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from functools import wraps
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-in-production'

# Database yaratish
def init_db():
    conn = sqlite3.connect('bookstore.db')
    c = conn.cursor()
    
    # Foydalanuvchilar jadvali
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL,
                  email TEXT UNIQUE NOT NULL)''')
    
    # Kitoblar jadvali
    c.execute('''CREATE TABLE IF NOT EXISTS books
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  title TEXT NOT NULL,
                  author TEXT NOT NULL,
                  price REAL NOT NULL,
                  description TEXT,
                  image_url TEXT)''')
    
    # Namunali kitoblar qo'shish
    books = [
        ("O'tkan kunlar", "Abdulla Qodiriy", 25000, "O'zbek adabiyotining eng yaxshi asarlaridan biri", "https://images.unsplash.com/photo-1543002588-bfa74002ed7e?w=300"),
        ("Mehrobdan chayon", "Abdulla Qodiriy", 22000, "Tarixiy roman", "https://images.unsplash.com/photo-1532012197267-da84d127e765?w=300"),
        ("Kecha va kunduz", "Cho'lpon", 18000, "Klassik adabiyot", "https://images.unsplash.com/photo-1512820790803-83ca734da794?w=300"),
        ("Sarob", "Abdulla Qahhor", 15000, "Qissalar to'plami", "https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=300"),
        ("Sinchalak", "Abdulla Qahhor", 12000, "Bolalar adabiyoti", "https://images.unsplash.com/photo-1491841573634-28140fc7ced7?w=300"),
        ("Dunyoning ishlari", "O'tkir Hoshimov", 28000, "Zamonaviy adabiyot", "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=300")
    ]
    
    c.execute("SELECT COUNT(*) FROM books")
    if c.fetchone()[0] == 0:
        c.executemany("INSERT INTO books (title, author, price, description, image_url) VALUES (?, ?, ?, ?, ?)", books)
    
    conn.commit()
    conn.close()

# Login talab qiladigan decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Iltimos, avval tizimga kiring!', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Bosh sahifa
@app.route('/')
def index():
    conn = sqlite3.connect('bookstore.db')
    c = conn.cursor()
    c.execute("SELECT * FROM books")
    books = c.fetchall()
    conn.close()
    return render_template('index.html', books=books)

# Registratsiya
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        if password != confirm_password:
            flash('Parollar mos kelmadi!', 'danger')
            return redirect(url_for('register'))
        
        hashed_password = generate_password_hash(password)
        
        try:
            conn = sqlite3.connect('bookstore.db')
            c = conn.cursor()
            c.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                     (username, email, hashed_password))
            conn.commit()
            conn.close()
            flash('Muvaffaqiyatli ro\'yxatdan o\'tdingiz!', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Bu foydalanuvchi nomi yoki email allaqachon mavjud!', 'danger')
            return redirect(url_for('register'))
    
    return render_template('register.html')

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = sqlite3.connect('bookstore.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = c.fetchone()
        conn.close()
        
        if user and check_password_hash(user[2], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            flash('Xush kelibsiz!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Noto\'g\'ri foydalanuvchi nomi yoki parol!', 'danger')
    
    return render_template('login.html')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    flash('Tizimdan chiqdingiz!', 'info')
    return redirect(url_for('index'))

# Kitob tafsilotlari
@app.route('/book/<int:book_id>')
def book_detail(book_id):
    conn = sqlite3.connect('bookstore.db')
    c = conn.cursor()
    c.execute("SELECT * FROM books WHERE id = ?", (book_id,))
    book = c.fetchone()
    conn.close()
    
    if book:
        return render_template('book_detail.html', book=book)
    else:
        flash('Kitob topilmadi!', 'danger')
        return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)