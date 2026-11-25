from database import everything, connect_database, cursor, execute_cursor, close_cursor, close_connection


def save_order(gmail,game_id,amount,razorpay_order_id):
    query = "INSERT INTO orders (gmail, game_id, amount, razorpay_order_id) VALUES (%s, %s, %s, %s)"
    values = (gmail, game_id, amount, razorpay_order_id)
    everything(query, values)

def save_payment(razorpay_order_id, razorpay_payment_id, razorpay_signature):
    query = "INSERT INTO payments (razorpay_payment_id, razorpay_signature, razorpay_order_id, status) VALUES (%s, %s, %s, %s)"
    values = (razorpay_payment_id, razorpay_signature, razorpay_order_id, 'success')
    everything(query, values)
