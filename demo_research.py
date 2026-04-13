import time
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
from crypto_engine import CryptoEngine

def bench_aes():
    key = os.urandom(32)
    start = time.time()
    for _ in range(100):
        cipher = CryptoEngine.aes_encrypt(key, "Test Banking Message for AES")
        CryptoEngine.aes_decrypt(key, cipher)
    return (time.time() - start) * 1000 / 100

def bench_rsa():
    priv, pub = CryptoEngine.generate_rsa_keys()
    start = time.time()
    for _ in range(100):
        sig = CryptoEngine.rsa_sign(priv, "Test Banking Message for RSA")
        CryptoEngine.rsa_verify(pub, sig, "Test Banking Message for RSA")
    return (time.time() - start) * 1000 / 100

def bench_ecc():
    priv, pub = CryptoEngine.generate_ecc_keys()
    start = time.time()
    for _ in range(100):
        sig = CryptoEngine.ecc_sign(priv, "Test Banking Message for ECC")
        CryptoEngine.ecc_verify(pub, sig, "Test Banking Message for ECC")
    return (time.time() - start) * 1000 / 100

print("-" * 50)
print("SECUREPAY RESEARCH TIMING BENCHMARK (ms per operation)")
print("-" * 50)
print(f"AES-256 (GCM Symmetric) : {bench_aes():.4f} ms")
print(f"ECC-P256 (Asymmetric)   : {bench_ecc():.4f} ms")
print(f"RSA-2048 (Asymmetric)   : {bench_rsa():.4f} ms")
print("-" * 50)
print("\n[CONCLUSION]")
print("AES is ultra-fast and ideal for encrypting large transaction payloads.")
print("ECC is highly efficient for mobile devices, offering faster operations than RSA.")
print("RSA is computationally heavy and should be restricted to wrapping symmetrical keys and blockchain block digital signatures.")
