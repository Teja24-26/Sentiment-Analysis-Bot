from flask import Flask, render_template, request, redirect, session
from transformers import pipeline
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# Load model
sentiment_pipeline = pipeline(
    "sentiment-analysis",
    model="cardiffnlp/twitter-roberta-base-sentiment"
)

# ---------------- DATABASE ---------------- #

def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password TEXT
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        review TEXT,
        sentiment TEXT
    )''')

    conn.commit()
    conn.close()

init_db()

# ---------------- AUTH ---------------- #

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session['user'] = username
            return redirect('/home')
        else:
            return render_template('login.html', error="Invalid credentials")

    return render_template('login.html')


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        try:
            c.execute("INSERT INTO users VALUES (?, ?)", (username, password))
            conn.commit()
        except:
            return render_template('signup.html', error="User already exists")

        conn.close()
        return redirect('/')

    return render_template('signup.html')


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')


# ---------------- HOME ---------------- #

@app.route('/home')
def home():
    if 'user' not in session:
        return redirect('/')

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT review, sentiment FROM history WHERE username=? ORDER BY id DESC", (session['user'],))
    history = c.fetchall()

    conn.close()

    return render_template('index.html', history=history, user=session['user'])

@app.route('/delete_history')
def delete_history():
    if 'user' not in session:
        return redirect('/')

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    # 🗑 Delete user's chat
    c.execute("DELETE FROM history WHERE username=?", (session['user'],))
    conn.commit()
    conn.close()

    # 🔥 Return same page with EMPTY history
    return render_template('index.html', history=[], user=session['user'])

# ---------------- SENTIMENT ---------------- #

@app.route('/predict', methods=['POST'])
def predict():
    review = request.form['review']

    result = sentiment_pipeline(review)[0]
    label = result['label']

    if label == "LABEL_2":
        sentiment = "😊 Positive"
    elif label == "LABEL_0":
        sentiment = "😡 Negative"
    else:
        sentiment = "😐 Neutral"

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("INSERT INTO history (username, review, sentiment) VALUES (?, ?, ?)",
            (session['user'], review, sentiment))
    conn.commit()

    c.execute("SELECT review, sentiment FROM history WHERE username=? ORDER BY id DESC", (session['user'],))
    history = c.fetchall()

    conn.close()

    return render_template('index.html', history=history, user=session['user'])


if __name__ == "__main__":
    app.run(debug=True)