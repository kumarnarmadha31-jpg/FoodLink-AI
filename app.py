
from flask import Flask, render_template, request, redirect, url_for, session
from database import db, User
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.config['SECRET_KEY'] = 'foodlink_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///foodbridge.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()


# HOME PAGE
@app.route('/')
def home():
    return render_template('index.html')


# REGISTER PAGE
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']

        if role not in ['Donor', 'NGO']:
            return "Invalid role", 400

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            return "Email already registered!"

        new_user = User(
            name=name,
            email=email,
            password=generate_password_hash(password),
            role=role
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for('login'))

    return render_template('register.html')


# LOGIN PAGE
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):

            session['user_id'] = user.id
            session['name'] = user.name
            session['role'] = user.role

            return redirect(url_for('dashboard'))

        return "Invalid email or password!"

    return render_template('login.html')


# DASHBOARD
@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    return render_template(
        'dashboard.html',
        name=session['name'],
        role=session['role']
    )


# AI CHATBOT PAGE
@app.route('/chatbot')
def chatbot():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    return render_template('chatbot.html')


# CHATBOT RESPONSE
@app.route('/chat', methods=['POST'])
def chat():

    if 'user_id' not in session:
        return {'reply': 'Please login first.'}, 401

    message = request.json.get('message', '').lower().strip()

    if not message:
        return {'reply': 'Please enter your question.'}

    if 'donate' in message:
        reply = "Great! You can donate extra food through FoodLink AI. Please share the food name, quantity and location."

    elif 'ngo' in message:
        reply = "NGOs can register on FoodLink AI to connect with food donors."

    elif 'food safety' in message or 'safe food' in message:
        reply = "Donate only food that is safe to eat, properly stored and handled hygienically."

    elif 'volunteer' in message:
        reply = "Volunteers can help NGOs coordinate food collection and delivery."

    elif 'hello' in message or 'hi' in message:
        reply = "Hello! Welcome to FoodLink AI. How can I help you?"

    else:
        reply = "I can help with food donation, NGOs, volunteers and food safety. Please ask me about these topics."

    return {'reply': reply}


# LOGOUT
@app.route('/logout')
def logout():

    session.clear()

    return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(debug=True)
