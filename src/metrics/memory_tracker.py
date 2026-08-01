import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import tracemalloc
import psutil
import statistics

def measure_kem_memory(algorithm="Kyber512", runs=10):
    import oqs
    peak_list = []

    for _ in range(runs):
        tracemalloc.start()
        kem = oqs.KeyEncapsulation(algorithm)
        pub = kem.generate_keypair()
        ct, ss = kem.encap_secret(pub)
        sec = kem.export_secret_key()
        kem2 = oqs.KeyEncapsulation(algorithm, sec)
        kem2.decap_secret(ct)
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        peak_list.append(peak / 1024)

    return {
        "algorithm": algorithm,
        "type": "KEM",
        "peak_memory_kb": round(statistics.mean(peak_list), 4),
        "peak_std_kb":    round(statistics.stdev(peak_list), 4) if len(peak_list) > 1 else 0,
        "runs": runs
    }

def measure_sig_memory(algorithm="Dilithium3", runs=10):
    import oqs
    message = b"memory benchmark test"
    peak_list = []

    for _ in range(runs):
        tracemalloc.start()
        sig = oqs.Signature(algorithm)
        pub = sig.generate_keypair()
        signature = sig.sign(message)
        sig.verify(message, signature, pub)
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        peak_list.append(peak / 1024)

    return {
        "algorithm": algorithm,
        "type": "SIG",
        "peak_memory_kb": round(statistics.mean(peak_list), 4),
        "peak_std_kb":    round(statistics.stdev(peak_list), 4) if len(peak_list) > 1 else 0,
        "runs": runs
    }

def measure_classical_memory(algorithm="RSA2048", runs=10):
    peak_list = []

    for _ in range(runs):
        tracemalloc.start()

        if algorithm == "RSA2048":
            from cryptography.hazmat.primitives.asymmetric import rsa, padding
            from cryptography.hazmat.primitives import hashes
            priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
            pub  = priv.public_key()
            ct   = pub.encrypt(b"test", padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(), label=None))
            priv.decrypt(ct, padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(), label=None))

        elif algorithm == "ECCP256":
            from cryptography.hazmat.primitives.asymmetric import ec
            from cryptography.hazmat.primitives.kdf.hkdf import HKDF
            from cryptography.hazmat.primitives import hashes
            priv_a = ec.generate_private_key(ec.SECP256R1())
            priv_b = ec.generate_private_key(ec.SECP256R1())
            priv_a.exchange(ec.ECDH(), priv_b.public_key())

        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        peak_list.append(peak / 1024)

    return {
        "algorithm": algorithm,
        "type": "CLASSICAL",
        "peak_memory_kb": round(statistics.mean(peak_list), 4),
        "peak_std_kb":    round(statistics.stdev(peak_list), 4) if len(peak_list) > 1 else 0,
        "runs": runs
    }

def get_system_memory():
    mem = psutil.virtual_memory()
    return {
        "total_gb":     round(mem.total / (1024**3), 2),
        "available_gb": round(mem.available / (1024**3), 2),
        "used_percent": mem.percent
    }

if __name__ == "__main__":
    print("=== Memory Tracker Test ===\n")
    sys_mem = get_system_memory()
    print(f"System RAM: {sys_mem['total_gb']} GB total, {sys_mem['used_percent']}% used\n")

    for algo in ["Kyber512", "Kyber768", "ML-KEM-512"]:
        r = measure_kem_memory(algo, runs=5)
        print(f"{algo}: {r['peak_memory_kb']} KB peak")

    print()
    for algo in ["Dilithium3", "Falcon-512"]:
        r = measure_sig_memory(algo, runs=5)
        print(f"{algo}: {r['peak_memory_kb']} KB peak")

    print()
    for algo in ["RSA2048", "ECCP256"]:
        r = measure_classical_memory(algo, runs=5)
        print(f"{algo}: {r['peak_memory_kb']} KB peak")

    print("\nMemory tracker: OK")
