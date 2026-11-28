from flask import Flask,render_template,redirect,session,url_for,request
import razorpay
from dotenv import load_dotenv
import os
from werkzeug.security import generate_password_hash,check_password_hash
from database import everything
from payment_database import save_order,save_payment,get_game_id_by_order,game_email
from database_services import create_admin,register_user,verify_user,add_game_listing,get_all_game_listings,get_user_info,edit_game_listing,get_game_listing_by_id,delete_game_listing,add_game_account,get_game_accounts,delete_game_account,check_available_acc,give_available_acc_id,game_acc_sold,get_detail_by_acc_id
from datetime import datetime, timedelta, timezone
from otp import otp,verify_otp,save_otp,remove_expired_otps


load_dotenv()

temp_data = []

app = Flask(__name__)

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')

rzp_id = os.getenv('RAZORPAY_KEY_ID')
rzp_secret = os.getenv('RAZORPAY_KEY_SECRET')
client = razorpay.Client(auth=(rzp_id, rzp_secret))

print("Razorpay Key ID:", repr(rzp_id))
print("Razorpay Key Secret:", repr(rzp_secret))

@app.route('/')             #dashboard (check for auth and authorization update listing and gateway to the admin panel)
def dashboard():

    if 'user_id' in session and session['role'] == 'admin':
        return render_template('dashboard.html', role=session['role'])

    if 'user_id' in session and session['role'] == 'user':
        check_available_acc()
        games = get_all_game_listings()
    

        return render_template('dashboard.html', role=session['role'], games=games)
    return redirect(url_for('login'))


                              

@app.route('/login', methods=['GET', 'POST'])       #login(check for user existed stops brute force attack verify auth and authorization)
def login():

    if 'attempt' not in session:
        session['attempt'] = 0

    if 'locked_until' not in session:
        session['locked_until'] = None

    if request.method == "POST":
        gmail = request.form.get("gmail")
        password = request.form.get("password")

        # Check lockout
        if session['locked_until'] is not None:

            locked_until = datetime.fromisoformat(session['locked_until'])

            if datetime.now(timezone.utc) < locked_until:
                # Still locked
                return render_template(
                    'login.html',
                    error="Too many attempts. you have been locked for few minutes please try again later"
                )

            else:
                session['attempt'] = 0
                session['locked_until'] = None

        verify = verify_user(gmail, password)

        if verify[0]:
            session['user_id'] = gmail
            session['role'] = verify[1]
            session['attempt'] = 0
            session['locked_until'] = None

            return redirect(url_for('dashboard'))

        else:
            session['attempt'] += 1

            if session['attempt'] >= 5:
                session['locked_until'] = (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()

                return render_template(
                    'login.html',
                    error="Too many attempts. Try again later."
                )

            return render_template(
                'login.html',
                error="Incorrect Gmail or password",
                attempts=session['attempt']
            )

    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == "POST":
        remove_expired_otps()
        stage = request.form.get("stage")

        # Stage 1: Register details and send OTP
        if stage == "register":
            gmail = request.form.get("gmail")
            name = request.form.get("name")

            x = get_user_info(gmail)
            if x:
                return render_template(
                    "register.html",
                    stage="register",
                    error="User already exists"
                )

            session['name'] = name
            session['pending_email'] = gmail

            otp(gmail, purpose="register")

            return render_template(
                "register.html",
                stage="verify"
            )

        # Stage 2: Verify OTP
        elif stage == "verify":
            pending_email = session.get('pending_email')

            if not pending_email:
                return render_template(
                    "register.html",
                    stage="register",
                    error="Session expired. Please register again."
                )

            entered_otp = request.form.get("otp")

            verified, message = verify_otp(
                pending_email,
                entered_otp,
                purpose="register"
            )

            if not verified:
                return render_template(
                    "register.html",
                    stage="verify",
                    error=message
                )

            session['registration_verified'] = True

            return render_template(
                "register.html",
                stage="set_password"
            )

        # Stage 3: Set password and create account
        elif stage == "set_password":

            if not session.get('registration_verified'):
                return redirect(url_for('register'))

            pending_email = session.get('pending_email')
            name = session.get('name')

            if not pending_email or not name:
                return redirect(url_for('register'))

            password = request.form.get("password")

            if not password or len(password) < 6 or len(password) > 20:
                return render_template(
                    "register.html",
                    stage="set_password",
                    error="Password must be 6-20 characters"
                )

            hashed_password = generate_password_hash(password)

            res = register_user(
                pending_email,
                hashed_password,
                name
            )

            if res[0]:
                session.pop('pending_email', None)
                session.pop('name', None)
                session.pop('registration_verified', None)

                return redirect(url_for('login'))

            return render_template(
                "register.html",
                stage="set_password",
                error=res[1]
            )
        else:
            return render_template(
                "register.html",
                stage="register",
                error="Invalid registration step. Please try again."
            )

    return render_template(
        'register.html',
        stage="register"
    )








@app.route('/logout')           #logoout
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/admin', methods=['GET'])
def admin():
    if 'user_id' in session and session['role'] == 'admin':

        game_listings = get_all_game_listings()
        return render_template('admin.html', game_listings=game_listings)
    return redirect(url_for('login'))

@app.route('/forgot_password', methods=["GET", "POST"])
def forget_password():


    if request.method == "POST":
        stage = request.form.get("stage")

        # Stage 1: Send OTP
        if stage == "forgot_password":
            gmail = request.form.get("gmail")

            x = get_user_info(gmail)
            if not x:
                return render_template(
                    "forgot_password.html",
                    stage="forgot_password",
                    error="User does not exist"
                )

            session['pending_email'] = gmail
            otp(gmail, purpose="reset_password")

            return render_template(
                "forgot_password.html",
                stage="verify"
            )

        # Stage 2: Verify OTP
        elif stage == "verify":
            pending_email = session.get('pending_email')

            if not pending_email:
                return redirect(url_for('forget_password'))

            entered_otp = request.form.get("otp")

            verified, message = verify_otp(
                pending_email,
                entered_otp,
                purpose="reset_password"
            )

            if not verified:
                return render_template(
                    "forgot_password.html",
                    stage="verify",
                    error=message
                )

            session['password_reset_verified'] = True

            return render_template(
                "forgot_password.html",
                stage="set_password"
            )

        # Stage 3: Set new password
        elif stage == "set_password":

            if not session.get('password_reset_verified'):
                return redirect(url_for('forget_password'))

            pending_email = session.get('pending_email')

            if not pending_email:
                return redirect(url_for('forget_password'))

            password = request.form.get("password")

            if not password or len(password) < 6 or len(password) > 20:
                return render_template(
                    "forgot_password.html",
                    stage="set_password",
                    error="Password must be 6-20 characters"
                )

            hashed_password = generate_password_hash(password)

            query = "UPDATE users SET pass = %s WHERE gmail = %s"
            values = (hashed_password, pending_email)

            everything(query, values)

            session.pop('pending_email', None)
            session.pop('password_reset_verified', None)

            return redirect(url_for('login'))

    return render_template(
        "forgot_password.html",
        stage="forgot_password"
    )


@app.route('/admin/listing', methods=['GET', 'POST'])           #list games(only admin can list game)
def admin_listing():

    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))

    if request.method == 'POST':
        game_name = request.form.get('game_name')
        category = request.form.get('category')
        description = request.form.get('description')
        price = request.form.get('price')
        image_url = request.form.get('image_url')

        add_game_listing(game_name, category, price, description, image_url)

        return redirect(url_for('admin'))

    return render_template('game_listing.html')

@app.route('/admin/edit/<int:game_id>', methods=['GET', 'POST'])           #edit listed games
def edit_listing(game_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))

    if request.method == 'POST':
        game_name = request.form.get('game_name')
        category = request.form.get('category')
        description = request.form.get('description')
        price = request.form.get('price')
        image = request.form.get('image_url')

        edit_game_listing(game_id, game_name, category, price, description, image)

        return redirect(url_for('admin'))

    game_listing = get_game_listing_by_id(game_id)
    return render_template('edit_listing.html', game_listing=game_listing)


@app.route('/delete_listing/<int:game_id>', methods=['POST'])       #delete listed games
def delete_listing(game_id):
    delete_game_listing(game_id)
    return redirect(url_for('admin'))

@app.route('/game_account/<int:game_id>', methods=['GET', 'POST'])      #add game account the listed game
def game_account(game_id):
    if 'user_id' not in session or session.get('role') == 'user':
        return redirect(url_for('login'))
    if request.method == 'POST':
        account = request.form.get('acc')
        password = request.form.get('password')
        add_game_account(game_id, account, password)
        return redirect(url_for('admin'))
    return render_template('add_game_acc.html', game_id=game_id)


@app.route('/game_accounts/<int:game_id>', methods=['GET'])     #shows all the game accounts for the listed game
def game_accounts(game_id):
    if 'user_id' not in session or session.get('role') == 'user':
        return redirect(url_for('login'))
    accounts = get_game_accounts(game_id)
    return render_template('game_accounts.html', accounts=accounts, game_id=game_id)


@app.route('/delete_game_account/<int:acc_id>', methods=['POST'])       #delete game account for a perticular listiing 
def delete_game_account_route(acc_id):
    if 'user_id' not in session or session.get('role') == 'user':
        return redirect(url_for('/login'))
    delete_game_account(acc_id)
    return redirect(url_for('admin'))

@app.route('/purchase/<int:game_id>', methods=['GET', 'POST'])      #render purchase page create order id 
def purchase(game_id):
    if 'user_id' not in session or session.get('role') != 'user':
        return redirect(url_for('login'))

    game_listing = get_game_listing_by_id(game_id)
    if not game_listing:
        return "Game listing not found", 404

    if request.method == 'POST':
        # Create a Razorpay order
        amount = int(game_listing[4]) * 100  # Convert to paise
        order_currency = 'INR'
        order_receipt = f'order_rcptid_{game_id}'
        notes = {'game_name': game_listing[1]}  # Optional notes

        razorpay_order = client.order.create(dict(amount=amount, currency=order_currency, receipt=order_receipt, notes=notes))
        session['razorpay_order_id'] = razorpay_order['id']
        print("Razorpay Order ID:", session['razorpay_order_id'])

        # Save the order to the database
        save_order(session.get('user_id'), game_id, amount, session['razorpay_order_id'])

        return render_template('purchase.html', game_listing=game_listing, razorpay_order_id=session['razorpay_order_id'], rzp_id=rzp_id,user_info = session['user_id'])

    return render_template('purchase.html', game_listing=game_listing)

@app.route('/payment_success', methods=['POST'])        #payment verify (weather payment is succeded or not)
def payment_success():
    data = request.get_json()
    pipe = data.get('razorpay_payment_id')
    order_id = data.get('razorpay_order_id')
    signature = data.get('razorpay_signature')

    print("Received payment data:", data)

    try:
        payment_verification = client.utility.verify_payment_signature({
        'razorpay_order_id': order_id,
        'razorpay_payment_id': pipe,
        'razorpay_signature': signature
    })
        game_id = get_game_id_by_order(order_id)
        acc_id = give_available_acc_id(game_id)
        save_payment( acc_id,order_id,pipe,signature)
        game_acc_sold(acc_id)
        detail = get_detail_by_acc_id(acc_id)
        game_email(session['user_id'],detail[2],detail[3])
        print("Payment verified successfully")
        return redirect(url_for('dashboard'))
    except razorpay.errors.SignatureVerificationError:
        print("Payment verification failed")
        return "Payment verification failed", 400



if __name__ == '__main__':
    app.run(debug=True)







#what to do next add otp which should be hashed and saved in the database 