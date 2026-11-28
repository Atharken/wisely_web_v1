from database import everything, connect_database, cursor, everything2, execute_cursor, close_cursor, close_connection
import smtplib
import secrets
from datetime import datetime, timedelta, timezone
from werkzeug.security import generate_password_hash,check_password_hash
from dotenv import load_dotenv
import os


load_dotenv()




def otp(gmail,purpose):
    email = os.getenv('email')
    app_password = os.getenv('app_password')
    receiver_email = gmail

    otp = str(secrets.randbelow(900000) + 100000)

  
    save_otp(gmail, otp, purpose)
    
    
    subject = "wisely_shop"
    message = f"otp from wisely_shop {purpose}: {otp}"
    text = f"subjet : {subject}\n\n{message}"
    server = smtplib.SMTP("smtp.gmail.com",587)
    server.starttls()
    server.login(email,app_password)
    server.sendmail(email, receiver_email,text)

    print("email has been sent")   


    

def save_otp(email, otp, purpose):

    # Remove any previous OTP for this email and purpose
    query = """
        DELETE FROM email_verifications
        WHERE email = %s AND purpose = %s
    """
    values = (email,purpose)
    everything(query, values)

    # Hash the OTP
    otp_hash = generate_password_hash(otp)

    # Set OTP expiry to 2 minutes

    expiry = datetime.now() + timedelta(minutes=2)

    # Save the new OTP
    query = """
        INSERT INTO email_verifications
        (email, otp_hash, purpose, expires_at)
        VALUES (%s, %s, %s, %s)
    """
    values = (email,otp_hash, purpose,expiry)

    everything(query,values)
    return expiry


def verify_otp(email, entered_otp, purpose):
    query = """
        SELECT otp_hash, expires_at
        FROM email_verifications
        WHERE email = %s AND purpose = %s
    """
    values = (email, purpose)
    connection = connect_database()
    cur = cursor(connection)
    execute_cursor(cur, query, values)
    result = cur.fetchone()
    close_cursor(cur)
    close_connection(connection)

    if not result:
        return False, "No OTP found for this email and purpose."

    # Check if the OTP has expired
    if datetime.now() > result[1]:
        return False, "OTP has expired."

    # Verify the entered OTP against the hashed OTP
    if check_password_hash(result[0], entered_otp):
        return True, "OTP verified successfully."
    else:
        return False, "Invalid OTP."


gmail = "athar0462@gmail.com"
otp(gmail, purpose="register")


def remove_expired_otps():
    query = """
        DELETE FROM email_verifications
        WHERE expires_at < NOW()
    """
    everything2(query)