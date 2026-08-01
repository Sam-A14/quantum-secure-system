import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.core.key_exchange_manager import establish_shared_key
from src.core.signature_manager import sign_payload, verify_payload
from src.crypto.symmetric.aes import encrypt, decrypt
import time

def run_encrypt(message, kem_algorithm="Kyber512", sig_algorithm="Dilithium3"):
    if isinstance(message, str):
        message_bytes = message.encode()
    else:
        message_bytes = message

    total_start = time.perf_counter()

    # Step 1: PQC Key Exchange
    kem_result = establish_shared_key(kem_algorithm)
    shared_secret = kem_result["shared_secret"][:32]

    # Step 2: AES-256 Encryption
    ciphertext, iv, aes_enc_time = encrypt(message_bytes, shared_secret)

    # Step 3: Digital Signature
    sig_result = sign_payload(ciphertext, sig_algorithm)

    total_time = (time.perf_counter() - total_start) * 1000

    return {
        "ciphertext": ciphertext,
        "iv": iv,
        "kem_ciphertext": kem_result["ciphertext"],
        "secret_key": kem_result["secret_key"],
        "signature": sig_result["signature"],
        "sig_public_key": sig_result["public_key"],
        "sig_secret_key": sig_result["secret_key"],
        "kem_algorithm": kem_algorithm,
        "sig_algorithm": sig_algorithm,
        "timings": {
            "keygen_ms": kem_result["timings"]["keygen_ms"],
            "encap_ms": kem_result["timings"]["encap_ms"],
            "aes_encrypt_ms": aes_enc_time,
            "sign_ms": sig_result["timings"]["sign_ms"],
            "total_ms": total_time
        }
    }

def run_decrypt(packet):
    total_start = time.perf_counter()

    kem_algorithm = packet["kem_algorithm"]
    sig_algorithm = packet["sig_algorithm"]

    # Step 1: Verify signature
    verify_result = verify_payload(
        packet["ciphertext"],
        packet["signature"],
        packet["sig_public_key"],
        sig_algorithm
    )

    if not verify_result["valid"]:
        raise ValueError("Signature verification FAILED — message tampered")

    # Step 2: Recover shared secret
    from src.crypto.pqc.kyber import decapsulate as kyber_decap
    shared_secret, decap_time = kyber_decap(
        packet["secret_key"],
        packet["kem_ciphertext"],
        kem_algorithm
    )
    shared_secret = shared_secret[:32]

    # Step 3: AES Decrypt
    plaintext, aes_dec_time = decrypt(
        packet["ciphertext"],
        shared_secret,
        packet["iv"]
    )

    total_time = (time.perf_counter() - total_start) * 1000

    return {
        "plaintext": plaintext.decode(),
        "signature_valid": verify_result["valid"],
        "timings": {
            "verify_ms": verify_result["timings"]["verify_ms"],
            "decap_ms": decap_time,
            "aes_decrypt_ms": aes_dec_time,
            "total_ms": total_time
        }
    }

if __name__ == "__main__":
    print("=== Full Encryption Pipeline Test ===\n")

    message = "Hello! This is a quantum-secure message."
    print(f"Original message: {message}\n")

    print("--- SENDER SIDE ---")
    packet = run_encrypt(message, "Kyber512", "Dilithium3")
    t = packet["timings"]
    print(f"Key exchange (Kyber512):  {t['keygen_ms']:.4f} ms")
    print(f"Encapsulation:            {t['encap_ms']:.4f} ms")
    print(f"AES-256 encryption:       {t['aes_encrypt_ms']:.4f} ms")
    print(f"Dilithium3 signature:     {t['sign_ms']:.4f} ms")
    print(f"Total send time:          {t['total_ms']:.4f} ms")

    print("\n--- RECEIVER SIDE ---")
    result = run_decrypt(packet)
    t2 = result["timings"]
    print(f"Signature verified:       {result['signature_valid']}")
    print(f"Verify time:              {t2['verify_ms']:.4f} ms")
    print(f"Decapsulation:            {t2['decap_ms']:.4f} ms")
    print(f"AES-256 decryption:       {t2['aes_decrypt_ms']:.4f} ms")
    print(f"Total receive time:       {t2['total_ms']:.4f} ms")

    print(f"\nDecrypted message: {result['plaintext']}")
    assert result["plaintext"] == message
    print("\nFull pipeline: OK")
