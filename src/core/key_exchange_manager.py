import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.crypto.pqc.kyber import generate_keypair as kyber_keygen
from src.crypto.pqc.kyber import encapsulate as kyber_encap
from src.crypto.pqc.kyber import decapsulate as kyber_decap
from src.crypto.pqc.ntru import generate_keypair as mlkem_keygen
from src.crypto.pqc.ntru import encapsulate as mlkem_encap
from src.crypto.pqc.ntru import decapsulate as mlkem_decap
import time

SUPPORTED = ["Kyber512", "Kyber768", "ML-KEM-512", "ML-KEM-768"]

def establish_shared_key(algorithm="Kyber512"):
    start = time.perf_counter()

    if algorithm in ["Kyber512", "Kyber768"]:
        pub, sec, keygen_time = kyber_keygen(algorithm)
        ct, shared_secret, encap_time = kyber_encap(pub, algorithm)
        shared_secret_dec, decap_time = kyber_decap(sec, ct, algorithm)
    elif algorithm in ["ML-KEM-512", "ML-KEM-768"]:
        pub, sec, keygen_time = mlkem_keygen(algorithm)
        ct, shared_secret, encap_time = mlkem_encap(pub, algorithm)
        shared_secret_dec, decap_time = mlkem_decap(sec, ct, algorithm)
    else:
        raise ValueError(f"Unsupported algorithm: {algorithm}")

    assert shared_secret == shared_secret_dec

    total = (time.perf_counter() - start) * 1000

    return {
        "shared_secret": shared_secret,
        "public_key": pub,
        "secret_key": sec,
        "ciphertext": ct,
        "algorithm": algorithm,
        "timings": {
            "keygen_ms": keygen_time,
            "encap_ms": encap_time,
            "decap_ms": decap_time,
            "total_ms": total
        }
    }

if __name__ == "__main__":
    for algo in ["Kyber512", "Kyber768", "ML-KEM-512"]:
        print(f"\n=== Key Exchange: {algo} ===")
        result = establish_shared_key(algo)
        t = result["timings"]
        print(f"Keygen:  {t['keygen_ms']:.4f} ms")
        print(f"Encap:   {t['encap_ms']:.4f} ms")
        print(f"Decap:   {t['decap_ms']:.4f} ms")
        print(f"Total:   {t['total_ms']:.4f} ms")
        print(f"Secret:  {result['shared_secret'].hex()[:16]}...")
        print("Key exchange: OK")
