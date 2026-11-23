from flask import Flask,render_template,redirect,session,url_for,request
import razorpay
from dotenv import load_dotenv
import os
from werkzeug.security import generate_password_hash,check_password_hash
from database_services import create_admin,register_user,verify_user

load_dotenv()

temp_data = []

app = Flask(__name__)

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')

@app.route('/')
def dashboard():

    if 'user_id' in session and session['role'] == 'admin':
        return render_template('dashboard.html', role=session['role'])
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == "POST":
        gmail = request.form.get("gmail")
        password = request.form.get("password")

        verify = verify_user(gmail,password)
        if verify[0]:
            session['user_id'] = gmail
            session['role'] = verify[1]

            return redirect(url_for('dashboard'))

        




    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == "POST":
        gmail = request.form.get("gmail")
        password = request.form.get("password")
        name = request.form.get("name")

        # Hash the password
        hashed_password = generate_password_hash(password)

        # Register the user
        res = register_user(gmail, hashed_password, name)

        if res[0]:
            return redirect(url_for('login'))
        else:
            return render_template('register.html', error=res[1])

    return render_template('register.html')



if __name__ == '__main__':
    app.run(debug=True)