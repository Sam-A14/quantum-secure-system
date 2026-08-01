import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.crypto.pqc.dilithium import generate_keypair, sign, verify
import time

def sign_payload(payload, algorithm="Dilithium3"):
    if isinstance(payload, str):
        payload = payload.encode()
    pub, sec, keygen_time = generate_keypair(algorithm)
    signature, sign_time = sign(payload, sec, algorithm)
    return {
        "signature": signature,
        "public_key": pub,
        "secret_key": sec,
        "algorithm": algorithm,
        "timings": {
            "keygen_ms": keygen_time,
            "sign_ms": sign_time
        }
    }

def verify_payload(payload, signature, public_key, algorithm="Dilithium3"):
    if isinstance(payload, str):
        payload = payload.encode()
    valid, verify_time = verify(payload, signature, public_key, algorithm)
    return {
        "valid": valid,
        "timings": {
            "verify_ms": verify_time
        }
    }

if __name__ == "__main__":
    for algo in ["Dilithium3", "Falcon-512"]:
        print(f"\n=== Signature Manager: {algo} ===")
        message = "quantum secure message authentication test"

        result = sign_payload(message, algo)
        t = result["timings"]
        print(f"Keygen:    {t['keygen_ms']:.4f} ms")
        print(f"Sign:      {t['sign_ms']:.4f} ms")
        print(f"Sig size:  {len(result['signature'])} bytes")

        verify_result = verify_payload(
            message,
            result["signature"],
            result["public_key"],
            algo
        )
        print(f"Verify:    {verify_result['timings']['verify_ms']:.4f} ms")
        print(f"Valid:     {verify_result['valid']}")
        print("Signature manager: OK")
