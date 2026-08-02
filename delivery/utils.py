from twilio.rest import Client
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

def send_whatsapp_message(to_number, body):
    if not to_number:
        return None

    to_number = str(to_number).strip()
    if not to_number.startswith('+'):
        to_number = '+' + to_number

    try:
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        message = client.messages.create(
            body=body,
            from_=settings.TWILIO_WHATSAPP_NUMBER,
            to=f'whatsapp:{to_number}'
        )
        print("WhatsApp sent successfully!")
        return message.sid
    except Exception as e:
        print("Error sending WhatsApp:", e)
        return None