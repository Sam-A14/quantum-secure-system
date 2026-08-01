import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import time
import os as _os

def measure_aes_throughput(message_sizes=None, runs=10):
    from src.crypto.symmetric.aes import encrypt, decrypt, generate_key
    if message_sizes is None:
        message_sizes = [1024, 10240, 102400, 1048576]

    results = []
    for size in message_sizes:
        message = _os.urandom(size)
        key = generate_key()
        times = []
        for _ in range(runs):
            start = time.perf_counter()
            ct, iv, _ = encrypt(message, key)
            decrypt(ct, key, iv)
            times.append(time.perf_counter() - start)

        avg_time = sum(times) / len(times)
        throughput_mbps = (size / avg_time) / (1024 * 1024)

        results.append({
            "message_size_bytes": size,
            "message_size_kb":    round(size / 1024, 2),
            "avg_time_ms":        round(avg_time * 1000, 4),
            "throughput_mbps":    round(throughput_mbps, 2)
        })
    return results

def measure_pipeline_throughput(message_sizes=None, runs=5):
    from src.core.encryption_pipeline import run_encrypt, run_decrypt
    if message_sizes is None:
        message_sizes = [1024, 10240, 102400]

    results = []
    for size in message_sizes:
        message = _os.urandom(size).hex()[:size]
        times = []
        for _ in range(runs):
            start = time.perf_counter()
            packet = run_encrypt(message, "Kyber512", "Dilithium3")
            run_decrypt(packet)
            times.append(time.perf_counter() - start)

        avg_time = sum(times) / len(times)
        throughput_mbps = (size / avg_time) / (1024 * 1024)

        results.append({
            "message_size_bytes": size,
            "message_size_kb":    round(size / 1024, 2),
            "avg_time_ms":        round(avg_time * 1000, 4),
            "throughput_mbps":    round(throughput_mbps, 2)
        })
    return results

if __name__ == "__main__":
    print("=== Throughput Tracker Test ===\n")

    print("AES-256 throughput:")
    aes_results = measure_aes_throughput(runs=5)
    for r in aes_results:
        print(f"  {r['message_size_kb']:>8} KB — {r['throughput_mbps']:>8.2f} MB/s  ({r['avg_time_ms']:.2f} ms)")

    print("\nFull pipeline throughput (Kyber512 + AES + Dilithium3):")
    pipe_results = measure_pipeline_throughput(runs=3)
    for r in pipe_results:
        print(f"  {r['message_size_kb']:>8} KB — {r['throughput_mbps']:>8.2f} MB/s  ({r['avg_time_ms']:.2f} ms)")

    print("\nThroughput tracker: OK")
