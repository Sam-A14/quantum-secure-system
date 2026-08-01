from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes
import time

def generate_keypair():
    start = time.perf_counter()
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )
    public_key = private_key.public_key()
    elapsed = (time.perf_counter() - start) * 1000
    return public_key, private_key, elapsed

def encrypt(message, public_key):
    if isinstance(message, str):
        message = message.encode()
    start = time.perf_counter()
    ciphertext = public_key.encrypt(
        message,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    elapsed = (time.perf_counter() - start) * 1000
    return ciphertext, elapsed

def decrypt(ciphertext, private_key):
    start = time.perf_counter()
    plaintext = private_key.decrypt(
        ciphertext,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    elapsed = (time.perf_counter() - start) * 1000
    return plaintext, elapsed

def get_key_size(public_key):
    return public_key.key_size // 8

if __name__ == "__main__":
    print("=== RSA-2048 Test ===")
    pub, priv, keygen_time = generate_keypair()
    print(f"Keygen time:     {keygen_time:.4f} ms")
    print(f"Key size:        {get_key_size(pub) * 8} bits")

    message = "RSA baseline test"
    ct, enc_time = encrypt(message, pub)
    print(f"Encrypt time:    {enc_time:.4f} ms")

    pt, dec_time = decrypt(ct, priv)
    print(f"Decrypt time:    {dec_time:.4f} ms")

    assert pt.decode() == message
    print("RSA-2048 OK")
