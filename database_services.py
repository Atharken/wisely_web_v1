import os
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from dotenv import load_dotenv
from werkzeug.security import check_password_hash, generate_password_hash

from database import (
    close_connection,
    close_cursor,
    connect_database,
    cursor,
    everything,
    execute_cursor,
)



load_dotenv()

def get_user_info(gmail):
    query = "SELECT role, name FROM users WHERE gmail = %s"
    values = (gmail,)
    connection = connect_database()
    cur = cursor(connection)
    execute_cursor(cur, query, values)
    result = cur.fetchone()
    close_cursor(cur)
    close_connection(connection)

    if not result:
        return None
    return result[0]

def create_admin(gmail: str, raw_password: str, name: str = "Admin"):
    """Inserts an admin row with a hashed password."""
    clean_gmail = (gmail or "").strip().lower()
    hashed_pw = generate_password_hash(raw_password)
    query = "INSERT INTO users (gmail, pass, role, name) VALUES (%s, %s, %s, %s)"
    values = (clean_gmail, hashed_pw, "admin", name)
    everything(query, values)

def register_user(gmail, hashed_pass, name):
    info = get_user_info(gmail)
    if info:
        return False, "User already exists"

    query = "INSERT INTO users (gmail, pass, role, name) VALUES (%s, %s, %s, %s)"
    values = (gmail, hashed_pass, "user", name.strip())
    everything(query, values)
    return True, "User registered successfully"

def verify_user(gmail, password):
    query = "SELECT pass, role, name FROM users WHERE gmail = %s"
    values = (gmail,)
    connection = connect_database()
    cur = cursor(connection)
    execute_cursor(cur, query, values)
    result = cur.fetchone()
    close_cursor(cur)
    close_connection(connection)

    if not result:
        return False, "user not found"
    if check_password_hash(result[0], password):
      return True,result[1]

    return False, "wrong password"

def add_game_listing(game_name, category, price, description, image_url):
    query = "INSERT INTO gamelisting (game_name, category, price, description, image) VALUES (%s, %s, %s, %s, %s)"
    values = (game_name, category, price, description, image_url)
    everything(query, values)


def get_all_game_listings():
    query = "SELECT * FROM gamelisting"
    connection = connect_database()
    cur = cursor(connection)
    execute_cursor(cur, query)
    results = cur.fetchall()
    close_cursor(cur)
    close_connection(connection)
    return results

def get_game_listing_by_id(game_id):
    query = "SELECT * FROM gamelisting WHERE game_id = %s"
    values = (game_id,)
    connection = connect_database()
    cur = cursor(connection)
    execute_cursor(cur, query, values)
    result = cur.fetchone()
    close_cursor(cur)
    close_connection(connection)
    return result

def edit_game_listing(game_id, game_name, category, price, description, image):
    query = "UPDATE gamelisting SET game_name = %s, category = %s, price = %s, description = %s, image = %s WHERE game_id = %s"
    values = (game_name, category, price, description, image, game_id)
    everything(query, values)

def delete_game_listing(game_id):
    query = "DELETE FROM gamelisting WHERE game_id = %s"
    values = (game_id,)
    everything(query, values)

def add_game_account(game_id, account, password):
    query = "INSERT INTO game_accounts (game_id, account, pass) VALUES (%s, %s, %s)"
    values = (game_id, account, password)
    everything(query, values)

def get_game_accounts(game_id):
    query = "SELECT * FROM game_accounts WHERE game_id = %s"
    values = (game_id,)
    connection = connect_database()
    cur = cursor(connection)
    execute_cursor(cur, query, values)
    results = cur.fetchall()
    close_cursor(cur)
    close_connection(connection)
    return results

def delete_game_account(acc_id):
    query = "DELETE FROM game_accounts WHERE acc_id = %s"
    values = (acc_id,)
    everything(query, values)


def check_available_acc():
    acc = get_all_game_listings()
    
    

    for i in acc:
        x = False 
        for j in get_game_accounts(i[0]):
            if j[4] == "available":
                x = True
                break
        if not x:        
            game_listing_availibility(i[0])

        if x == True and i[5] == "unavailable":
            game_listing_availibility_true(i[0])
                
            

            

def game_listing_availibility(game_id):

    query = "UPDATE gamelisting SET status = %s WHERE game_id = %s"

    values = ("unavailable",game_id)

    everything(query,values)


def game_listing_availibility_true(game_id):

    query = "UPDATE gamelisting SET status = %s  WHERE game_id = %s"

    values = ("available",game_id)

    everything(query,values)


def give_available_acc_id(game_id):

    #gives available 1 game acc_id

    result = get_game_accounts(game_id)

    for i in result:
        if i[4] == "available":
            return i[0]



def game_acc_sold(acc_id):

    query = "UPDATE game_accounts SET status = %s WHERE acc_id = %s"

    values = ("sold",acc_id)

    everything(query,values)
    print("acc sold")


def get_detail_by_acc_id(acc_id):
    query = "SELECT * FROM game_accounts WHERE acc_id = %s"
    values = (acc_id,)
    connection = connect_database()
    cur = cursor(connection)
    execute_cursor(cur, query, values)
    result = cur.fetchone()
    close_cursor(cur)
    close_connection(connection)
    return result