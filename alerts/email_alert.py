import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()

SENDER_EMAIL = os.environ["ALERT_SENDER_EMAIL"]
RECEIVER_EMAIL = os.environ["ALERT_RECEIVER_EMAIL"]
APP_PASSWORD = os.environ["ALERT_SENDER_APP_PASSWORD"]


def send_intrusion_alert():
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    subject = "Wild animal Alert: Intrusion Detected"
    body = f"""
Dear Official,

An animal intrusion has been detected near the forest boundary.
Please take immediate action.

Time: {current_time}

Regards,
Wildlife Detection System
"""

    message = MIMEMultipart()
    message["From"] = SENDER_EMAIL
    message["To"] = RECEIVER_EMAIL
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain"))

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, message.as_string())
        server.quit()
        print("Email alert sent successfully!")
    except Exception as e:
        print(f"Failed to send email: {e}")


if __name__ == "__main__":
    send_intrusion_alert()
