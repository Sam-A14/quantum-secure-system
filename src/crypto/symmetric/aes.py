import os
import time
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

def generate_key():
    return os.urandom(32)

def encrypt(plaintext, key):
    start = time.perf_counter()
    if isinstance(plaintext, str):
        plaintext = plaintext.encode()
    iv = os.urandom(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(plaintext, AES.block_size))
    elapsed = (time.perf_counter() - start) * 1000
    return ciphertext, iv, elapsed

def decrypt(ciphertext, key, iv):
    start = time.perf_counter()
    cipher = AES.new(key, AES.MODE_CBC, iv)
    plaintext = unpad(cipher.decrypt(ciphertext), AES.block_size)
    elapsed = (time.perf_counter() - start) * 1000
    return plaintext, elapsed

if __name__ == "__main__":
    print("=== AES-256 Test ===")
    key = generate_key()
    message = "Quantum secure communication test message"
    print(f"Original:  {message}")

    ciphertext, iv, enc_time = encrypt(message, key)
    print(f"Encrypted: {ciphertext.hex()[:32]}...")
    print(f"Encrypt time: {enc_time:.4f} ms")

    decrypted, dec_time = decrypt(ciphertext, key, iv)
    print(f"Decrypted: {decrypted.decode()}")
    print(f"Decrypt time: {dec_time:.4f} ms")

    assert decrypted.decode() == message
    print("AES-256 OK")