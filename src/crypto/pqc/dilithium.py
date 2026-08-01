import oqs
import time

SUPPORTED = ["Dilithium3", "Falcon-512"]

def generate_keypair(algorithm="Dilithium3"):
    start = time.perf_counter()
    sig = oqs.Signature(algorithm)
    public_key = sig.generate_keypair()
    secret_key = sig.export_secret_key()
    elapsed = (time.perf_counter() - start) * 1000
    return public_key, secret_key, elapsed

def sign(message, secret_key, algorithm="Dilithium3"):
    if isinstance(message, str):
        message = message.encode()
    start = time.perf_counter()
    sig = oqs.Signature(algorithm, secret_key)
    signature = sig.sign(message)
    elapsed = (time.perf_counter() - start) * 1000
    return signature, elapsed

def verify(message, signature, public_key, algorithm="Dilithium3"):
    if isinstance(message, str):
        message = message.encode()
    start = time.perf_counter()
    sig = oqs.Signature(algorithm)
    valid = sig.verify(message, signature, public_key)
    elapsed = (time.perf_counter() - start) * 1000
    return valid, elapsed

def get_key_sizes(algorithm="Dilithium3"):
    sig = oqs.Signature(algorithm)
    details = sig.details
    return {
        "public_key_size": details["length_public_key"],
        "secret_key_size": details["length_secret_key"],
        "signature_size": details["length_signature"]
    }

if __name__ == "__main__":
    for algo in SUPPORTED:
        print(f"\n=== {algo} Test ===")
        pub, sec, keygen_time = generate_keypair(algo)
        print(f"Keygen time:     {keygen_time:.4f} ms")
        print(f"Public key size: {len(pub)} bytes")

        message = "quantum secure test message"
        signature, sign_time = sign(message, sec, algo)
        print(f"Sign time:       {sign_time:.4f} ms")
        print(f"Signature size:  {len(signature)} bytes")

        valid, verify_time = verify(message, signature, pub, algo)
        print(f"Verify time:     {verify_time:.4f} ms")
        print(f"Signature valid: {valid}")

        sizes = get_key_sizes(algo)
        print(f"Key sizes: {sizes}")
