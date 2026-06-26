from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
import random

app = Flask(__name__)
app.secret_key = "secret123"

# DATABASE
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data.db'
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

# ------------------ USER TABLE ------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))

# ------------------ HISTORY TABLE ------------------
class History(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    symptom = db.Column(db.String(100))
    result = db.Column(db.String(100))

# ------------------ HOME ------------------
@app.route('/')
def home():
    return render_template("index.html")

# ------------------ SIGNUP ------------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')

        new_user = User(username=username, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()

        return redirect('/login')

    return render_template("signup.html")

# ------------------ LOGIN ------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        if user and bcrypt.check_password_hash(user.password, password):
            session['user'] = username
            return redirect('/')

    return render_template("login.html")

# ------------------ PREDICT + SAVE HISTORY ------------------
@app.route('/predict', methods=['POST'])
def predict():

    symptom = request.form['symptom']

    if symptom == "Fever":
        result = "Flu"
        probability = random.randint(80, 95)
        severity = "Medium"

    elif symptom == "Cough":
        result = "Cold"
        probability = random.randint(70, 90)
        severity = "Low"

    else:
        result = "Unknown"
        probability = 50
        severity = "Unknown"

    # SAVE HISTORY
    new_history = History(symptom=symptom, result=result)
    db.session.add(new_history)
    db.session.commit()

    return render_template(
    "index.html",
    prediction=result,
    probability=probability,
    severity=severity,
)

# ------------------ HISTORY PAGE ------------------
@app.route('/history')
def history():
    data = History.query.all()
    return render_template("history.html", data=data)

# ------------------ RUN ------------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
     
    import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)