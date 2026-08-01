from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
import time
import os

def generate_keypair():
    start = time.perf_counter()
    private_key = ec.generate_private_key(ec.SECP256R1())
    public_key = private_key.public_key()
    elapsed = (time.perf_counter() - start) * 1000
    return public_key, private_key, elapsed

def key_exchange(private_key, peer_public_key):
    start = time.perf_counter()
    shared_key = private_key.exchange(ec.ECDH(), peer_public_key)
    derived_key = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b"ecdh key exchange"
    ).derive(shared_key)
    elapsed = (time.perf_counter() - start) * 1000
    return derived_key, elapsed

def get_public_key_size(public_key):
    pub_bytes = public_key.public_bytes(
        serialization.Encoding.X962,
        serialization.PublicFormat.UncompressedPoint
    )
    return len(pub_bytes)

if __name__ == "__main__":
    print("=== ECC-P256 Test ===")
    pub_a, priv_a, keygen_time = generate_keypair()
    pub_b, priv_b, _ = generate_keypair()
    print(f"Keygen time:     {keygen_time:.4f} ms")
    print(f"Public key size: {get_public_key_size(pub_a)} bytes")

    shared_a, exchange_time = key_exchange(priv_a, pub_b)
    shared_b, _ = key_exchange(priv_b, pub_a)
    print(f"Key exchange time: {exchange_time:.4f} ms")

    assert shared_a == shared_b
    print("Shared secrets match: OK")
    print("ECC-P256 OK")
