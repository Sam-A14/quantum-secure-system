import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import socket
import json
import base64
from src.core.encryption_pipeline import run_encrypt

def encode_packet(packet):
    return json.dumps({
        "ciphertext":    base64.b64encode(packet["ciphertext"]).decode(),
        "iv":            base64.b64encode(packet["iv"]).decode(),
        "kem_ciphertext":base64.b64encode(packet["kem_ciphertext"]).decode(),
        "secret_key":    base64.b64encode(packet["secret_key"]).decode(),
        "signature":     base64.b64encode(packet["signature"]).decode(),
        "sig_public_key":base64.b64encode(packet["sig_public_key"]).decode(),
        "sig_secret_key":base64.b64encode(packet["sig_secret_key"]).decode(),
        "kem_algorithm": packet["kem_algorithm"],
        "sig_algorithm": packet["sig_algorithm"],
    })

def send_message(message, host="127.0.0.1", port=65432,
                 kem="Kyber512", sig="Dilithium3"):
    print(f"[CLIENT] Encrypting message...")
    print(f"[CLIENT] KEM: {kem}  |  SIG: {sig}")

    packet = run_encrypt(message, kem, sig)
    t = packet["timings"]

    print(f"[CLIENT] Key exchange:      {t['keygen_ms']:.4f} ms")
    print(f"[CLIENT] Encapsulation:     {t['encap_ms']:.4f} ms")
    print(f"[CLIENT] AES-256 encrypt:   {t['aes_encrypt_ms']:.4f} ms")
    print(f"[CLIENT] Signature:         {t['sign_ms']:.4f} ms")
    print(f"[CLIENT] Total:             {t['total_ms']:.4f} ms")

    raw = encode_packet(packet).encode()

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((host, port))
        s.sendall(raw)
    print(f"[CLIENT] Packet sent successfully")

if __name__ == "__main__":
    message = sys.argv[1] if len(sys.argv) > 1 else "Hello from quantum-secure client!"
    send_message(message)
