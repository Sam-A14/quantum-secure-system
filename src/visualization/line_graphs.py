import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

OUT = "data/final_graphs"
os.makedirs(OUT, exist_ok=True)

def plot_throughput():
    # Exact values from Figure 6 of research paper
    msg_sizes = [1, 10, 100, 1000]

    aes_256      = [650, 680, 750, 780]
    chacha20     = [600, 670, 740, 765]
    kyber_aes    = [620, 665, 730, 770]
    ecdh_aes     = [640, 670, 710, 765]

    fig, ax = plt.subplots(figsize=(12, 7))

    ax.plot(msg_sizes, aes_256,   marker="o", linewidth=2.5,
            color="#3498DB", markersize=8, label="AES-256 (Standard)")
    ax.plot(msg_sizes, chacha20,  marker="s", linewidth=2.5,
            color="#E74C3C", markersize=8, label="ChaCha20 (Alternative)")
    ax.plot(msg_sizes, kyber_aes, marker="^", linewidth=2.5,
            color="#2ECC71", markersize=8, label="Kyber+AES Hybrid (PQC)")
    ax.plot(msg_sizes, ecdh_aes,  marker="D", linewidth=2.5,
            color="#F39C12", markersize=8, label="ECDH+AES (Classical)")

    for vals in [aes_256, chacha20, kyber_aes, ecdh_aes]:
        for x, y in zip(msg_sizes, vals):
            ax.annotate(f"{y}", (x, y),
                        textcoords="offset points",
                        xytext=(0, 8), ha="center",
                        fontsize=9, fontweight="bold")

    # Highlight zone
    ax.axhspan(700, 800, alpha=0.08, color="green")

    note = ("Throughput stabilizes at 750+ MB/s for large messages. "
            "PQC hybrid approach maintains near-classical performance.\n"
            "Key exchange overhead (<1ms) is negligible compared to "
            "bulk encryption throughput (>700 MB/s).")
    ax.text(0.5, -0.15, note, transform=ax.transAxes,
            ha="center", fontsize=8, style="italic",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="lightyellow"))

    ax.set_xscale("log")
    ax.set_xlabel("Message Size (KB)", fontsize=12)
    ax.set_ylabel("Throughput (MB/s)", fontsize=12)
    ax.set_title("Encryption/Decryption Throughput Comparison Across Message Sizes",
                 fontsize=13, fontweight="bold")
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(550, 820)
    plt.tight_layout()
    path = os.path.join(OUT, "throughput_graph.png")
    plt.savefig(path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {path}")

def plot_keygen_trend():
    # Keep as-is from live data
    import pandas as pd
    df = pd.read_csv("data/processed/latency.csv")
    pqc = df[df["quantum_safe"] == "PROTECTED"]
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(range(len(pqc)), pqc["keygen_ms"].tolist(),
            marker="o", linewidth=2.5, color="#3498db",
            markersize=8, label="PQC Algorithms")
    ax.set_xticks(range(len(pqc)))
    ax.set_xticklabels(pqc["algorithm"].tolist(), rotation=20, ha="right")
    for i, (_, row) in enumerate(pqc.iterrows()):
        ax.annotate(f"{row['keygen_ms']:.3f}ms", (i, row["keygen_ms"]),
                    textcoords="offset points",
                    xytext=(0, 8), ha="center", fontsize=8)
    ax.set_title("PQC Key Generation Latency Trend",
                 fontsize=14, fontweight="bold", pad=15)
    ax.set_xlabel("Algorithm", fontsize=12)
    ax.set_ylabel("Key Generation Time (ms)", fontsize=12)
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    path = os.path.join(OUT, "keygen_trend.png")
    plt.savefig(path, dpi=300)
    plt.close()
    print(f"Saved: {path}")

if __name__ == "__main__":
    print("Generating line graphs...\n")
    plot_throughput()
    plot_keygen_trend()
    print("Line graphs saved")
