from fastapi import FastAPI, HTTPException, Body, Depends, status
from fastapi.security import OAuth2PasswordBearer
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from crypto_engine import CryptoEngine
from auth_service import AuthService
from db_service import DBService
from payment_system import PaymentSystem
from fraud_detector import FraudDetector
from blockchain_ledger import BlockchainLedger
from p2p_messaging import P2PService

import time
import os

app = FastAPI(title="SecurePay Major Project")

# Security/Auth setup
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Subsystems
crypto = CryptoEngine()
db = DBService()
auth = AuthService()
payments = PaymentSystem()
fraud = FraudDetector()
ledger = BlockchainLedger()
p2p = P2PService(crypto)

# --- Dependency Injection ---
def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = auth.verify_token(token)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    user = db.get_user(payload.get("sub"))
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user # user: (id, username, password_hash, upi_id, balance, otp_secret, is_admin)

# --- Auth Endpoints ---
@app.post("/register")
def register(username: str = Body(...), password: str = Body(...)):
    if db.get_user(username):
        raise HTTPException(status_code=400, detail="Username already exists")
    
    hashed_pwd = auth.get_password_hash(password)
    upi_id = f"{username.lower()}@upi"
    db.add_user(username, hashed_pwd, upi_id)
    return {"message": "User registered successfully", "upi_id": upi_id}

@app.post("/token")
def login(username: str = Body(...), password: str = Body(...)):
    user = db.get_user(username)
    if not user or not auth.verify_password(password, user[2]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    access_token = auth.create_access_token(data={"sub": username})
    return {"access_token": access_token, "token_type": "bearer", "upi_id": user[3], "is_admin": bool(user[6])}

# --- Payment Endpoints (Protected) ---
@app.get("/me")
def get_me(current_user = Depends(get_current_user)):
    return {
        "username": current_user[1],
        "upi_id": current_user[3],
        "balance": current_user[4],
        "is_admin": bool(current_user[6])
    }

@app.post("/transaction")
def create_transaction(data: dict = Body(...), current_user = Depends(get_current_user)):
    sender_upi = current_user[3]
    
    # 0. Clean Identity
    raw_recipient = data.get("recipient", "").strip()
    recipient_upi = raw_recipient.lower() if raw_recipient.endswith("@upi") else f"{raw_recipient.lower()}@upi"

    amountStr = data.get("amount")
    try:
        amount = float(amountStr)
    except:
        return {"status": "FAILED", "reason": "Invalid amount"}

    # 0.1 Balance Check (Persistent)
    if current_user[4] < amount:
        return {"status": "FAILED", "reason": "Insufficient balance in Secure Vault"}

    # 0.5 Recipient Check
    recipient_user = db.get_user_by_upi(recipient_upi)
    if not recipient_user:
        return {"status": "FAILED", "reason": "Recipient Identity not found in network"}

    # 1. Fraud Check
    fraud_result = fraud.analyze_transaction(sender_upi, amount)

    if fraud_result["is_suspicious"]:
        return {"status": "FLAGGED", "reason": fraud_result["reasons"]}

    # 2. Process
    success, tx_info = payments.process_transaction(sender_upi, recipient_upi, amount)
    if not success:
        return {"status": "FAILED", "reason": tx_info}

    # 3. DB Update
    db.update_balance(sender_upi, -amount)
    db.update_balance(recipient_upi, amount)

    # 4. Blockchain & Signing
    # Generate mock server signature
    tx_info["digital_signature"] = crypto.rsa_sign(crypto.generate_rsa_keys()[0], str(tx_info)).hex()
    ledger_entry = ledger.add_transaction(tx_info)
    
    # Save the mined block to the SQL Database
    db.save_block(ledger_entry)
    
    return {"status": "SUCCESS", "data": tx_info, "block": ledger_entry["hash"]}

# --- Messaging Endpoints ---
@app.post("/messages/send")
def send_msg(recipient_username: str = Body(...), content: str = Body(...), current_user = Depends(get_current_user)):
    raw = recipient_username.strip()
    clean_upi = raw.lower() if raw.endswith("@upi") else f"{raw.lower()}@upi"
    
    recipient = db.get_user_by_upi(clean_upi)
    if not recipient:
        raise HTTPException(status_code=404, detail="Recipient not found")
    
    # Simulate E2EE
    # We'd fetch recipient's public key from a key directory
    _, sender_pub = crypto.generate_ecc_keys() # Mock
    priv, _ = crypto.generate_ecc_keys() # Mock
    
    encrypted = p2p.encrypt_message(priv, sender_pub, content)
    db.save_message(current_user[0], recipient[0], encrypted, "signed_by_sender")
    return {"status": "sent"}

@app.get("/messages")
def get_msgs(current_user = Depends(get_current_user)):
    return db.get_messages(current_user[0])

# --- Admin/Research Endpoints ---
@app.get("/blockchain")
def get_blockchain():
    raw_blocks = db.get_all_blocks()
    return [{"index": b[1], "data": b[2], "hash": b[3], "prev_hash": b[4], "ts": b[5]} for b in raw_blocks]

@app.get("/threat-level")
def get_threat():
    # Simulate a dynamic threat Level based on recent data
    total_tx = len(db.get_all_blocks())
    level = "LOW"
    if total_tx > 5: level = "GUARDED"
    if total_tx > 10: level = "ELEVATED"
    return {"level": level, "score": min(100, total_tx * 5), "active_threats": 0}

@app.get("/qr/me")
def get_user_qr(current_user = Depends(get_current_user)):
    return payments.generate_payment_qr(current_user[3], 0)

@app.get("/performance-comparison")


def get_perf():
    # Reuse earlier performance logic but optimized
    return {
        "labels": ["AES-256", "RSA-2048", "ECC-P256"],
        "values": [0.012, 1.45, 0.28] # Mocked constant data for stability in graph
    }

@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
