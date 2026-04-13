import qrcode
import io
import base64
import uuid
from datetime import datetime

class PaymentSystem:
    """
    Simulates a UPI-based Digital Payment System.
    """

    def __init__(self):
        pass

    def get_balance(self, upi_id):
        # This will be handled by DB now
        return 0.0


    def generate_payment_qr(self, recipient_upi, amount):
        # Create a mock UPI intent string
        upi_payload = f"upi://pay?pa={recipient_upi}&am={amount}&cu=INR"
        
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(upi_payload)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert image to base64 for web display
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        qr_base64 = base64.b64encode(buffered.getvalue()).decode()
        
        return {
            "qr_payload": upi_payload,
            "qr_image": f"data:image/png;base64,{qr_base64}"
        }

    def process_transaction(self, sender, recipient, amount):
        # Balance check is moved to main.py to use persistent SQLite data
        transaction_id = str(uuid.uuid4())

        timestamp = datetime.now().isoformat()
        
        return True, {
            "transaction_id": transaction_id,
            "sender": sender,
            "recipient": recipient,
            "amount": amount,
            "timestamp": timestamp,
            "status": "APPROVED"
        }
