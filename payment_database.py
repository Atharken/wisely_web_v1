from database import everything, connect_database, cursor, execute_cursor, close_cursor, close_connection


def save_order(gmail,game_id,amount,razorpay_order_id):
    query = "INSERT INTO orders (gmail, game_id, amount, razorpay_order_id) VALUES (%s, %s, %s, %s)"
    values = (gmail, game_id, amount, razorpay_order_id)
    everything(query, values)


def save_payment(razorpay_order_id, razorpay_payment_id, razorpay_signature):

    query = """
        UPDATE orders
        SET razorpay_payment_id = %s,
            razorpay_signature = %s,
            status = %s
        WHERE razorpay_order_id = %s
    """

    values = (
        razorpay_payment_id,
        razorpay_signature,
        'paid',
        razorpay_order_id
    )

    everything(query, values)

    print(f"Payment details saved for order ID: {razorpay_order_id}, payment ID: {razorpay_payment_id}, signature: {razorpay_signature}")
