import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import json
import time
from datetime import datetime
from src.metrics.latency_tracker import (
    measure_kem_latency,
    measure_sig_latency,
    measure_classical_latency
)
from src.metrics.memory_tracker import (
    measure_kem_memory,
    measure_sig_memory,
    measure_classical_memory
)
from src.metrics.throughput_tracker import measure_aes_throughput
from src.utils.config_loader import load_config
from src.utils.file_handler import save_json

def run_full_benchmark(runs=100):
    config = load_config()
    actual_runs = config["experiment"]["runs"]

    print("=" * 55)
    print("  QUANTUM SECURE SYSTEM — FULL BENCHMARK")
    print("=" * 55)
    print(f"  Runs per algorithm: {actual_runs}")
    print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 55)

    results = {
        "metadata": {
            "experiment": config["experiment"]["name"],
            "runs": actual_runs,
            "timestamp": datetime.now().isoformat()
        },
        "latency": {},
        "memory":  {},
        "throughput": {},
        "key_sizes": {}
    }

    # ── KEM latency ──────────────────────────────────────
    kem_algos = ["Kyber512", "Kyber768", "ML-KEM-512", "ML-KEM-768"]
    print("\n[1/5] KEM latency benchmarks...")
    for algo in kem_algos:
        print(f"      {algo}...", end=" ", flush=True)
        r = measure_kem_latency(algo, runs=actual_runs)
        results["latency"][algo] = r
        import oqs
        kem = oqs.KeyEncapsulation(algo)
        d = kem.details
        results["key_sizes"][algo] = {
            "public_key_bytes":  d["length_public_key"],
            "secret_key_bytes":  d["length_secret_key"],
            "ciphertext_bytes":  d["length_ciphertext"],
            "quantum_safe":      "PROTECTED",
            "type":              "KEM"
        }
        print(f"keygen={r['keygen_ms']}ms  encap={r['encap_ms']}ms  decap={r['decap_ms']}ms")

    # ── Signature latency ─────────────────────────────────
    sig_algos = ["Dilithium3", "Falcon-512"]
    print("\n[2/5] Signature latency benchmarks...")
    for algo in sig_algos:
        print(f"      {algo}...", end=" ", flush=True)
        r = measure_sig_latency(algo, runs=actual_runs)
        results["latency"][algo] = r
        import oqs
        sig = oqs.Signature(algo)
        d = sig.details
        results["key_sizes"][algo] = {
            "public_key_bytes": d["length_public_key"],
            "secret_key_bytes": d["length_secret_key"],
            "signature_bytes":  d["length_signature"],
            "quantum_safe":     "PROTECTED",
            "type":             "SIG"
        }
        print(f"sign={r['sign_ms']}ms  verify={r['verify_ms']}ms")

    # ── Classical latency ─────────────────────────────────
    classical_algos = ["RSA2048", "ECCP256"]
    print("\n[3/5] Classical algorithm benchmarks...")
    for algo in classical_algos:
        print(f"      {algo}...", end=" ", flush=True)
        r = measure_classical_latency(algo, runs=actual_runs)
        results["latency"][algo] = r
        results["key_sizes"][algo] = {
            "public_key_bytes": 294 if algo == "RSA2048" else 65,
            "quantum_safe":     "VULNERABLE",
            "type":             "CLASSICAL"
        }
        print(f"keygen={r['keygen_ms']}ms  enc={r['encap_ms']}ms")

    # ── Memory ────────────────────────────────────────────
    print("\n[4/5] Memory benchmarks...")
    for algo in kem_algos:
        print(f"      {algo}...", end=" ", flush=True)
        r = measure_kem_memory(algo, runs=20)
        results["memory"][algo] = r
        print(f"{r['peak_memory_kb']} KB")

    for algo in sig_algos:
        print(f"      {algo}...", end=" ", flush=True)
        r = measure_sig_memory(algo, runs=20)
        results["memory"][algo] = r
        print(f"{r['peak_memory_kb']} KB")

    for algo in classical_algos:
        print(f"      {algo}...", end=" ", flush=True)
        r = measure_classical_memory(algo, runs=20)
        results["memory"][algo] = r
        print(f"{r['peak_memory_kb']} KB")

    # ── Throughput ────────────────────────────────────────
    print("\n[5/5] Throughput benchmarks...")
    results["throughput"]["AES256"] = measure_aes_throughput(runs=10)
    print("      AES-256 throughput done")

    # ── Save results ──────────────────────────────────────
    out_path = os.path.join("data", "raw", "benchmark_results_latest.json")
    os.makedirs("data/raw", exist_ok=True)
    save_json(results, out_path)

    print("\n" + "=" * 55)
    print("  BENCHMARK COMPLETE")
    print(f"  Results saved to: {out_path}")
    print("=" * 55)
    return results

if __name__ == "__main__":
    run_full_benchmark()
