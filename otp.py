from database import everything, connect_database, cursor, execute_cursor, close_cursor, close_connection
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

    expiry = save_otp(gmail, otp, purpose)
    
    
    subject = "wisely_shop"
    message = f"otp from wisely_shop {purpose}: {otp}"
    text = f"subjet : {subject}\n\n{message}"
    server = smtplib.SMTP("smtp.gmail.com",587)
    server.starttls()
    server.login(email,app_password)
    server.sendmail(email, receiver_email,text)

    print("email has been sent")   

    return otp,expiry #hashed otp 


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