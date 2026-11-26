from database import everything, connect_database, cursor, execute_cursor, close_cursor, close_connection
import smtplib


def save_order(gmail,game_id,amount,razorpay_order_id):
    query = "INSERT INTO orders (gmail, game_id, amount, razorpay_order_id) VALUES (%s, %s, %s, %s)"
    values = (gmail, game_id, amount, razorpay_order_id)
    everything(query, values)


def save_payment(acc_id,razorpay_order_id, razorpay_payment_id, razorpay_signature):

    query = """
        UPDATE orders
        SET acc_id = %s,
            razorpay_payment_id = %s,
            razorpay_signature = %s,
            status = %s
        WHERE razorpay_order_id = %s
    """

    values = (
        acc_id,
        razorpay_payment_id,
        razorpay_signature,
        'paid',
        razorpay_order_id
    )

    everything(query, values)

    print(f"Payment details saved for order ID: {razorpay_order_id}, payment ID: {razorpay_payment_id}, signature: {razorpay_signature}")


def game_email(gmail,acc,password):
    email = "sflagfix@gmail.com"
    receiver_email = gmail

    subject = "wisely_shop"
    message = f"account : {acc} , password : {password}"
    text = f"subjet : {subject}\n\n{message}"

    server = smtplib.SMTP("smtp.gmail.com",587)

    server.starttls()

    server.login(email,"cmvv zqsa qxfa fmxm")


    server.sendmail(email, receiver_email,text)

    print("email has been sent")    


    

def get_game_id_by_order(order_id):

    query = "SELECT game_id FROM orders WHERE razorpay_order_id = %s"
    values = (order_id,)

    connection = connect_database()
    cur = cursor(connection)

    execute_cursor(cur, query, values)

    result = cur.fetchone()

    close_cursor(cur)
    close_connection(connection)

    return result[0] if result else None
