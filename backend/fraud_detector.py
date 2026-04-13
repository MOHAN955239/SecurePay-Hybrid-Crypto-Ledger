import pandas as pd
from datetime import datetime

class FraudDetector:
    """
    Advanced Fraud Detection Simulation using a rule-based engine and mock ML.
    """

    def __init__(self):
        # Historical average for demo purposes
        self.historical_average = 1500.0
        self.transaction_history = []

    def analyze_transaction(self, upi_id, amount):
        """
        Flags suspicious transactions based on amount anomalies and frequency.
        """
        reasons = []
        is_suspicious = False

        # 1. Amount Anomaly Detection
        if amount > (self.historical_average * 10):
            is_suspicious = True
            reasons.append(f"Transaction amount ({amount}) is significantly higher than usual.")

        # 2. Velocity Check (Mocked frequency check)
        # In a real system, we'd check the DB for recent transactions
        recent_tx_count = sum(1 for tx in self.transaction_history if tx['upi_id'] == upi_id)
        if recent_tx_count > 5:
            is_suspicious = True
            reasons.append("High frequency of transactions detected (Potential account takeover).")

        # 3. Time-based Anomaly
        current_hour = datetime.now().hour
        if current_hour < 4: # Suspect late night transactions
            is_suspicious = True
            reasons.append("Unusual transaction time (Late night activity).")

        return {
            "is_suspicious": is_suspicious,
            "risk_score": 0.85 if is_suspicious else 0.05,
            "reasons": reasons,
            "action": "FLAGGED_FOR_REVIEW" if is_suspicious else "CLEARED"
        }

    def log_transaction_for_ml(self, upi_id, amount):
        self.transaction_history.append({
            "upi_id": upi_id,
            "amount": amount,
            "timestamp": datetime.now()
        })
