# SecurePay: Next-Gen Hybrid Encryption Framework (Major Project)

**SecurePay** is a comprehensive, production-grade security framework for digital payments. Transformed into a "Major Project," it now features full-stack authentication, end-to-end encrypted messaging, and a premium research dashboard.

## 🔐 Security & Core Features

- **Multi-Layer Hybrid Encryption**:
  - **AES-256 (GCM)** for transaction privacy.
  - **RSA-2048 (PSS)** for digital signatures.
  - **ECC (SECP256R1)** for lightweight signing and **ECDH** key exchange.
- **Advanced Auth System**: JWT-based stateless authentication with PBKDF2 password hashing.
- **E2EE Messaging**: End-to-end encrypted peer-to-peer communication simulator.
- **Blockchain Ledger**: A persistent, tamper-proof audit trail for all transactions.
- **Fraud Intelligence**: Real-time anomaly detection with risk scoring and suspicious activity blocking.

## 💳 Fintech Modules

- **Wallet System**: Multi-user balance management and UPI simulation.
- **Digital Signatures**: RSA-signed transaction blocks to ensure non-repudiation.
- **Security Analytics**: Real-time cryptographic performance benchmarking.

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Dependencies: `fastapi`, `uvicorn`, `cryptography`, `pyotp`, `python-jose`, `passlib`

### Installation
```bash
pip install fastapi uvicorn cryptography pyotp python-jose[cryptography] passlib[bcrypt]
```

### Running the Project
1. Start the SecurePay Backend:
   ```bash
   python backend/main.py
   ```
2. Open the Dashboard:
   Navigate to `http://localhost:8000` to create your digital identity and start transacting.

---
*Developed as a Major Project for advanced security research in digital payments.*

