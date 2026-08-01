import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import socket
import json
import base64
from src.core.encryption_pipeline import run_decrypt
from src.crypto.pqc.kyber import decapsulate as kyber_decap

def decode_packet(raw):
    data = json.loads(raw)
    return {
        "ciphertext":    base64.b64decode(data["ciphertext"]),
        "iv":            base64.b64decode(data["iv"]),
        "kem_ciphertext":base64.b64decode(data["kem_ciphertext"]),
        "secret_key":    base64.b64decode(data["secret_key"]),
        "signature":     base64.b64decode(data["signature"]),
        "sig_public_key":base64.b64decode(data["sig_public_key"]),
        "sig_secret_key":base64.b64decode(data["sig_secret_key"]),
        "kem_algorithm": data["kem_algorithm"],
        "sig_algorithm": data["sig_algorithm"],
    }

def start_server(host="127.0.0.1", port=65432):
    print(f"[SERVER] Starting on {host}:{port}")
    print("[SERVER] Waiting for connection...\n")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((host, port))
        s.listen()
        conn, addr = s.accept()
        with conn:
            print(f"[SERVER] Connected: {addr}")
            raw = b""
            while True:
                chunk = conn.recv(65536)
                if not chunk:
                    break
                raw += chunk

            packet = decode_packet(raw.decode())
            print(f"[SERVER] Packet received")
            print(f"[SERVER] KEM: {packet['kem_algorithm']}")
            print(f"[SERVER] SIG: {packet['sig_algorithm']}")

            result = run_decrypt(packet)

            print(f"[SERVER] Signature valid:    {result['signature_valid']}")
            print(f"[SERVER] Verify time:        {result['timings']['verify_ms']:.4f} ms")
            print(f"[SERVER] Decap time:         {result['timings']['decap_ms']:.4f} ms")
            print(f"[SERVER] AES decrypt time:   {result['timings']['aes_decrypt_ms']:.4f} ms")
            print(f"\n[SERVER] Decrypted message: {result['plaintext']}")

if __name__ == "__main__":
    start_server()
