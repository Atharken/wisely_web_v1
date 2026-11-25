from flask import Flask,render_template,redirect,session,url_for,request
import razorpay
from dotenv import load_dotenv
import os
from werkzeug.security import generate_password_hash,check_password_hash
from database_services import create_admin,register_user,verify_user,add_game_listing,get_all_game_listings,get_user_info,edit_game_listing,get_game_listing_by_id,delete_game_listing,add_game_account,get_game_accounts,delete_game_account

load_dotenv()

temp_data = []

app = Flask(__name__)

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')

@app.route('/')
def dashboard():

    if 'user_id' in session and session['role'] == 'admin':
        return render_template('dashboard.html', role=session['role'])

    if 'user_id' in session and session['role'] == 'user':
        games = get_all_game_listings()
        return render_template('dashboard.html', role=session['role'], games=games)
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

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/admin', methods=['GET'])
def admin():
    if 'user_id' in session and session['role'] == 'admin':

        game_listings = get_all_game_listings()
        return render_template('admin.html', game_listings=game_listings)
    return redirect(url_for('login'))


@app.route('/admin/listing', methods=['GET', 'POST'])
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

@app.route('/admin/edit/<int:game_id>', methods=['GET', 'POST'])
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


@app.route('/delete_listing/<int:game_id>', methods=['POST'])
def delete_listing(game_id):
    delete_game_listing(game_id)
    return redirect(url_for('admin'))

@app.route('/game_account/<int:game_id>', methods=['GET', 'POST'])
def game_account(game_id):
    if 'user_id' not in session or session.get('role') == 'user':
        return redirect(url_for('login'))
    if request.method == 'POST':
        account = request.form.get('acc')
        password = request.form.get('password')
        add_game_account(game_id, account, password)
        return redirect(url_for('admin'))
    return render_template('add_game_acc.html', game_id=game_id)

@app.route('/game_accounts/<int:game_id>', methods=['GET']) #to get game account saved in database
def game_accounts(game_id):
    if 'user_id' not in session or session.get('role') == 'user':
        return redirect(url_for('login'))
    accounts = get_game_accounts(game_id)
    return render_template('game_accounts.html', accounts=accounts, game_id=game_id)

@app.route('/delete_game_account/<int:acc_id>', methods=['POST'])
def delete_game_account_route(acc_id):
    if 'user_id' not in session or session.get('role') == 'user':
        return redirect(url_for('/login'))
    delete_game_account(acc_id)
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True)