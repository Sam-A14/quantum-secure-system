import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import time
import statistics

def measure_operation(func, *args, runs=100):
    times = []
    for _ in range(runs):
        start = time.perf_counter()
        func(*args)
        elapsed = (time.perf_counter() - start) * 1000
        times.append(elapsed)
    return {
        "mean_ms":   round(statistics.mean(times), 4),
        "min_ms":    round(min(times), 4),
        "max_ms":    round(max(times), 4),
        "stdev_ms":  round(statistics.stdev(times), 4),
        "runs":      runs
    }

def measure_kem_latency(algorithm="Kyber512", runs=100):
    import oqs

    keygen_times = []
    encap_times  = []
    decap_times  = []

    for _ in range(runs):
        kem = oqs.KeyEncapsulation(algorithm)

        t0 = time.perf_counter()
        pub = kem.generate_keypair()
        keygen_times.append((time.perf_counter() - t0) * 1000)

        t1 = time.perf_counter()
        ct, ss = kem.encap_secret(pub)
        encap_times.append((time.perf_counter() - t1) * 1000)

        sec = kem.export_secret_key()
        kem2 = oqs.KeyEncapsulation(algorithm, sec)
        t2 = time.perf_counter()
        kem2.decap_secret(ct)
        decap_times.append((time.perf_counter() - t2) * 1000)

    return {
        "algorithm": algorithm,
        "type": "KEM",
        "keygen_ms":  round(statistics.mean(keygen_times), 4),
        "encap_ms":   round(statistics.mean(encap_times), 4),
        "decap_ms":   round(statistics.mean(decap_times), 4),
        "keygen_std": round(statistics.stdev(keygen_times), 4),
        "encap_std":  round(statistics.stdev(encap_times), 4),
        "decap_std":  round(statistics.stdev(decap_times), 4),
        "runs": runs
    }

def measure_sig_latency(algorithm="Dilithium3", runs=100):
    import oqs
    message = b"benchmark test message for signature"

    keygen_times = []
    sign_times   = []
    verify_times = []

    for _ in range(runs):
        sig = oqs.Signature(algorithm)

        t0 = time.perf_counter()
        pub = sig.generate_keypair()
        keygen_times.append((time.perf_counter() - t0) * 1000)

        t1 = time.perf_counter()
        signature = sig.sign(message)
        sign_times.append((time.perf_counter() - t1) * 1000)

        t2 = time.perf_counter()
        sig.verify(message, signature, pub)
        verify_times.append((time.perf_counter() - t2) * 1000)

    return {
        "algorithm":  algorithm,
        "type":       "SIG",
        "keygen_ms":  round(statistics.mean(keygen_times), 4),
        "sign_ms":    round(statistics.mean(sign_times), 4),
        "verify_ms":  round(statistics.mean(verify_times), 4),
        "keygen_std": round(statistics.stdev(keygen_times), 4),
        "sign_std":   round(statistics.stdev(sign_times), 4),
        "verify_std": round(statistics.stdev(verify_times), 4),
        "runs": runs
    }

def measure_classical_latency(algorithm="RSA2048", runs=100):
    keygen_times = []
    enc_times    = []
    dec_times    = []

    for _ in range(runs):
        if algorithm == "RSA2048":
            from cryptography.hazmat.primitives.asymmetric import rsa, padding
            from cryptography.hazmat.primitives import hashes

            t0 = time.perf_counter()
            priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
            pub  = priv.public_key()
            keygen_times.append((time.perf_counter() - t0) * 1000)

            msg = b"benchmark"
            t1 = time.perf_counter()
            ct = pub.encrypt(msg, padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(), label=None))
            enc_times.append((time.perf_counter() - t1) * 1000)

            t2 = time.perf_counter()
            priv.decrypt(ct, padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(), label=None))
            dec_times.append((time.perf_counter() - t2) * 1000)

        elif algorithm == "ECCP256":
            from cryptography.hazmat.primitives.asymmetric import ec
            from cryptography.hazmat.primitives import hashes
            from cryptography.hazmat.primitives.kdf.hkdf import HKDF

            t0 = time.perf_counter()
            priv_a = ec.generate_private_key(ec.SECP256R1())
            pub_a  = priv_a.public_key()
            priv_b = ec.generate_private_key(ec.SECP256R1())
            keygen_times.append((time.perf_counter() - t0) * 1000)

            t1 = time.perf_counter()
            shared = priv_a.exchange(ec.ECDH(), priv_b.public_key())
            enc_times.append((time.perf_counter() - t1) * 1000)

            dec_times.append(0)

    return {
        "algorithm": algorithm,
        "type":      "CLASSICAL",
        "keygen_ms": round(statistics.mean(keygen_times), 4),
        "encap_ms":  round(statistics.mean(enc_times), 4),
        "decap_ms":  round(statistics.mean(dec_times), 4),
        "runs": runs
    }

if __name__ == "__main__":
    print("=== Latency Tracker Test (10 runs each) ===\n")

    for algo in ["Kyber512", "Kyber768", "ML-KEM-512"]:
        r = measure_kem_latency(algo, runs=10)
        print(f"{algo}")
        print(f"  Keygen: {r['keygen_ms']} ms  Encap: {r['encap_ms']} ms  Decap: {r['decap_ms']} ms")

    print()
    for algo in ["Dilithium3", "Falcon-512"]:
        r = measure_sig_latency(algo, runs=10)
        print(f"{algo}")
        print(f"  Keygen: {r['keygen_ms']} ms  Sign: {r['sign_ms']} ms  Verify: {r['verify_ms']} ms")

    print()
    for algo in ["RSA2048", "ECCP256"]:
        r = measure_classical_latency(algo, runs=10)
        print(f"{algo}")
        print(f"  Keygen: {r['keygen_ms']} ms  Enc/Exch: {r['encap_ms']} ms")

    print("\nLatency tracker: OK")
