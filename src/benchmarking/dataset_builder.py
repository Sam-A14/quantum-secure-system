import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pandas as pd
import json
from src.utils.file_handler import load_json, save_csv

def load_benchmark_results():
    path = os.path.join("data", "raw", "benchmark_results_latest.json")
    return load_json(path)

def build_latency_csv(results):
    rows = []
    for algo, data in results["latency"].items():
        row = {"algorithm": algo, "type": data.get("type", "KEM")}
        if data["type"] in ["KEM", "CLASSICAL"]:
            row["keygen_ms"]  = data.get("keygen_ms", 0)
            row["encap_ms"]   = data.get("encap_ms", 0)
            row["decap_ms"]   = data.get("decap_ms", 0)
            row["sign_ms"]    = 0
            row["verify_ms"]  = 0
        else:
            row["keygen_ms"]  = data.get("keygen_ms", 0)
            row["encap_ms"]   = 0
            row["decap_ms"]   = 0
            row["sign_ms"]    = data.get("sign_ms", 0)
            row["verify_ms"]  = data.get("verify_ms", 0)
        row["quantum_safe"] = (
            "PROTECTED" if data["type"] in ["KEM", "SIG"] else "VULNERABLE"
        )
        rows.append(row)
    df = pd.DataFrame(rows)
    save_csv(df, os.path.join("data", "processed", "latency.csv"))
    return df

def build_memory_csv(results):
    rows = []
    for algo, data in results["memory"].items():
        rows.append({
            "algorithm":      algo,
            "peak_memory_kb": data["peak_memory_kb"],
            "type":           data["type"],
            "quantum_safe":   (
                "PROTECTED" if data["type"] in ["KEM", "SIG"] else "VULNERABLE"
            )
        })
    df = pd.DataFrame(rows)
    save_csv(df, os.path.join("data", "processed", "memory.csv"))
    return df

def build_keysize_csv(results):
    rows = []
    for algo, data in results["key_sizes"].items():
        rows.append({
            "algorithm":        algo,
            "public_key_bytes": data.get("public_key_bytes", 0),
            "secret_key_bytes": data.get("secret_key_bytes", 0),
            "quantum_safe":     data.get("quantum_safe", "UNKNOWN"),
            "type":             data.get("type", "KEM")
        })
    df = pd.DataFrame(rows)
    save_csv(df, os.path.join("data", "processed", "keysize.csv"))
    return df

def build_throughput_csv(results):
    rows = []
    for entry in results["throughput"].get("AES256", []):
        rows.append({
            "algorithm":          "AES-256",
            "message_size_kb":    entry["message_size_kb"],
            "throughput_mbps":    entry["throughput_mbps"],
            "avg_time_ms":        entry["avg_time_ms"]
        })
    df = pd.DataFrame(rows)
    save_csv(df, os.path.join("data", "processed", "throughput.csv"))
    return df

def build_heatmap_csv(results):
    rows = []
    for algo, lat in results["latency"].items():
        mem  = results["memory"].get(algo, {})
        ksz  = results["key_sizes"].get(algo, {})
        safe = 1 if ksz.get("quantum_safe") == "PROTECTED" else 0

        keygen = lat.get("keygen_ms", 0)
        speed_score = max(0, round(10 - min(keygen / 50, 10), 2))
        mem_kb  = mem.get("peak_memory_kb", 0)
        mem_score = max(0, round(10 - min(mem_kb / 60, 10), 2))
        pub_kb  = ksz.get("public_key_bytes", 0) / 1024
        size_score = max(0, round(10 - min(pub_kb / 30, 10), 2))
        sec_score   = 10 if safe else 2

        rows.append({
            "algorithm":    algo,
            "speed_score":  speed_score,
            "memory_score": mem_score,
            "size_score":   size_score,
            "security_score": sec_score,
            "quantum_safe": "PROTECTED" if safe else "VULNERABLE"
        })

    df = pd.DataFrame(rows)
    save_csv(df, os.path.join("data", "processed", "heatmap.csv"))
    return df

def build_all():
    print("Building all datasets from benchmark results...\n")
    results = load_benchmark_results()

    lat_df  = build_latency_csv(results)
    mem_df  = build_memory_csv(results)
    ksz_df  = build_keysize_csv(results)
    thr_df  = build_throughput_csv(results)
    heat_df = build_heatmap_csv(results)

    print("\n=== Dataset Summary ===")
    print(f"Latency CSV:    {len(lat_df)} rows")
    print(f"Memory CSV:     {len(mem_df)} rows")
    print(f"Key Size CSV:   {len(ksz_df)} rows")
    print(f"Throughput CSV: {len(thr_df)} rows")
    print(f"Heatmap CSV:    {len(heat_df)} rows")
    print("\nAll datasets built successfully")
    return lat_df, mem_df, ksz_df, thr_df, heat_df

if __name__ == "__main__":
    build_all()
