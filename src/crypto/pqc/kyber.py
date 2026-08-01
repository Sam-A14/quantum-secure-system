import oqs
import time

SUPPORTED = ["Kyber512", "Kyber768"]

def generate_keypair(algorithm="Kyber512"):
    start = time.perf_counter()
    kem = oqs.KeyEncapsulation(algorithm)
    public_key = kem.generate_keypair()
    secret_key = kem.export_secret_key()
    elapsed = (time.perf_counter() - start) * 1000
    return public_key, secret_key, elapsed

def encapsulate(public_key, algorithm="Kyber512"):
    start = time.perf_counter()
    kem = oqs.KeyEncapsulation(algorithm)
    ciphertext, shared_secret = kem.encap_secret(public_key)
    elapsed = (time.perf_counter() - start) * 1000
    return ciphertext, shared_secret, elapsed

def decapsulate(secret_key, ciphertext, algorithm="Kyber512"):
    start = time.perf_counter()
    kem = oqs.KeyEncapsulation(algorithm, secret_key)
    shared_secret = kem.decap_secret(ciphertext)
    elapsed = (time.perf_counter() - start) * 1000
    return shared_secret, elapsed

def get_key_sizes(algorithm="Kyber512"):
    kem = oqs.KeyEncapsulation(algorithm)
    details = kem.details
    return {
        "public_key_size": details["length_public_key"],
        "secret_key_size": details["length_secret_key"],
        "ciphertext_size": details["length_ciphertext"],
        "shared_secret_size": details["length_shared_secret"]
    }

if __name__ == "__main__":
    for algo in SUPPORTED:
        print(f"\n=== {algo} Test ===")
        pub, sec, keygen_time = generate_keypair(algo)
        print(f"Keygen time:     {keygen_time:.4f} ms")
        print(f"Public key size: {len(pub)} bytes")

        ct, ss_enc, encap_time = encapsulate(pub, algo)
        print(f"Encap time:      {encap_time:.4f} ms")

        ss_dec, decap_time = decapsulate(sec, ct, algo)
        print(f"Decap time:      {decap_time:.4f} ms")

        assert ss_enc == ss_dec
        print(f"Shared secrets match: OK")

        sizes = get_key_sizes(algo)
        print(f"Key sizes: {sizes}")
