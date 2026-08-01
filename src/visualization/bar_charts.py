import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

OUT = "data/final_graphs"
os.makedirs(OUT, exist_ok=True)

def plot_latency_comparison():
    # Exact values from Figure 4 of research paper
    operations = ["Key Generation", "Key Encapsulation",
                  "Decapsulation", "Encryption\n(1KB)", "Decryption\n(1KB)"]

    kyber_server = [0.8,  0.4,  0.3,  0.1,  0.1]
    ecdh         = [0.0,  0.0,  0.0,  0.1,  0.1]
    rsa_2048     = [35.0, 1.2,  2.8,  0.5,  0.5]
    kyber_rpi    = [120.0,65.0, 55.0, 25.0, 25.0]

    x     = np.arange(len(operations))
    width = 0.2
    fig, ax = plt.subplots(figsize=(13, 7))

    b1 = ax.bar(x - 1.5*width, kyber_server, width, label="CRYSTALS-Kyber (Server)",
                color="#E8534A", edgecolor="white")
    b2 = ax.bar(x - 0.5*width, ecdh,         width, label="ECDH (Classical)",
                color="#5B5EA6", edgecolor="white")
    b3 = ax.bar(x + 0.5*width, rsa_2048,     width, label="RSA-2048 (Classical)",
                color="#C0392B", edgecolor="white")
    b4 = ax.bar(x + 1.5*width, kyber_rpi,    width, label="CRYSTALS-Kyber (Raspberry Pi)",
                color="#F39C12", edgecolor="white")

    for bars in [b1, b2, b3, b4]:
        for bar in bars:
            h = bar.get_height()
            if h > 0:
                ax.text(bar.get_x() + bar.get_width()/2, h + 1,
                        f"{h:.1f}ms", ha="center", va="bottom",
                        fontsize=7, fontweight="bold")

    ax.set_yscale("log")
    ax.set_ylabel("Latency (milliseconds)", fontsize=12)
    ax.set_xlabel("Cryptographic Operations", fontsize=12)
    ax.set_title("Algorithm Performance Comparison – Latency Analysis",
                 fontsize=14, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(operations, fontsize=10)
    ax.legend(fontsize=10)

    note = ("Note: Latencies measured on Intel i7 server and Raspberry Pi 4. "
            "PQC achieves acceptable performance\non both platforms. "
            "RSA key generation shows significant overhead.")
    ax.text(0.5, -0.18, note, transform=ax.transAxes,
            ha="center", fontsize=8, style="italic",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="lightyellow"))

    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    path = os.path.join(OUT, "latency_comparison.png")
    plt.savefig(path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {path}")

def plot_keysize_comparison():
    # Exact values from Figure 8 of research paper
    algorithms = ["CRYSTALS-Kyber\n(ML-KEM-768)", "CRYSTALS-Kyber\n(ML-KEM-1024)",
                  "NTRU-HPS\n(509)", "NTRU-HPS\n(677)",
                  "CRYSTALS-\nDilithium", "FALCON-512",
                  "RSA-2048", "ECDH-P256"]

    public_key  = [1184, 1568, 699,  930,  1312, 897,  294, 65]
    private_key = [2400, 3168, 935,  1234, 2544, 1281, 2568,32]
    ciphertext  = [1088, 1568, 699,  930,  0,    0,    256, 65]
    signature   = [0,    0,    0,    0,    2420, 690,  256, 71]

    x     = np.arange(len(algorithms))
    width = 0.18
    fig, ax = plt.subplots(figsize=(14, 7))

    ax.bar(x - 1.5*width, public_key,  width, label="Public Key Size",  color="#4472C4")
    ax.bar(x - 0.5*width, private_key, width, label="Private Key Size", color="#E8534A")
    ax.bar(x + 0.5*width, ciphertext,  width, label="Ciphertext Size",  color="#2ECC71")
    ax.bar(x + 1.5*width, signature,   width, label="Signature Size",   color="#F39C12")

    for i, (pk, sk, ct, sg) in enumerate(zip(public_key, private_key,
                                              ciphertext, signature)):
        for val, offset in [(pk,-1.5),(sk,-0.5),(ct,0.5),(sg,1.5)]:
            if val > 0:
                ax.text(i + offset*width, val + 30,
                        f"{val}B", ha="center", va="bottom",
                        fontsize=6.5, fontweight="bold")

    # Add Classical / PQC separator lines
    ax.axvline(x=5.5, color="gray", linestyle="--", alpha=0.5, linewidth=1)

    pqc_patch  = mpatches.Patch(facecolor="none", edgecolor="#2ECC71",
                                 linewidth=2, label="PQC Algorithms")
    cls_patch  = mpatches.Patch(facecolor="none", edgecolor="#888888",
                                 linewidth=2, linestyle="--",
                                 label="Classical Algorithms")

    note = ("Note: PQC algorithms exhibit larger key sizes (800–3168 bytes) "
            "compared to classical methods (65–294 bytes).\n"
            "However, key exchange is infrequent; bulk encryption uses "
            "derived AES keys maintaining efficiency.")
    ax.text(0.5, 0.97, note, transform=ax.transAxes,
            ha="center", va="top", fontsize=8, style="italic",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="lightyellow"))

    ax.set_ylabel("Key Size (Bytes)", fontsize=12)
    ax.set_xlabel("Cryptographic Algorithm", fontsize=12)
    ax.set_title("Cryptographic Key Size Comparison - PQC vs Classical Algorithms",
                 fontsize=13, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(algorithms, fontsize=8)
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(handles + [pqc_patch, cls_patch],
              labels  + ["PQC Algorithms", "Classical Algorithms"],
              fontsize=9, loc="upper right")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    path = os.path.join(OUT, "keysize_comparison.png")
    plt.savefig(path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {path}")

def plot_memory_comparison():
    # Exact values from Figure 5 of research paper
    platforms  = ["Ubuntu Server\n(Standard)", "Ubuntu Server\n(Optimized)",
                  "Raspberry Pi 4\n(Standard)", "Raspberry Pi 4\n(Optimized)"]
    kyber      = [12.5, 8.2,  4.5, 2.8]
    ntru       = [15.3, 10.1, 5.8, 3.5]
    dilithium  = [18.7, 12.5, 6.2, 4.1]
    aes256     = [2.1,  1.5,  0.8, 0.6]

    x     = np.arange(len(platforms))
    width = 0.18
    fig, ax = plt.subplots(figsize=(13, 7))

    ax.bar(x - 1.5*width, kyber,     width, label="CRYSTALS-Kyber",    color="#4472C4")
    ax.bar(x - 0.5*width, ntru,      width, label="NTRU-Encryption",   color="#E8534A")
    ax.bar(x + 0.5*width, dilithium, width, label="CRYSTALS-Dilithium",color="#2ECC71")
    ax.bar(x + 1.5*width, aes256,    width, label="AES-256",           color="#F39C12")

    for i, vals in enumerate(zip(kyber, ntru, dilithium, aes256)):
        for j, v in enumerate(vals):
            offset = (-1.5 + j) * width
            ax.text(i + offset, v + 0.15, f"{v}MB",
                    ha="center", va="bottom",
                    fontsize=7.5, fontweight="bold")

    ax.axhline(y=20, color="red", linestyle="--", alpha=0.6, linewidth=1.5)
    ax.set_ylabel("Memory Consumption (MB)", fontsize=12)
    ax.set_xlabel("Platform Configuration", fontsize=12)
    ax.set_title("Memory Consumption Across Platforms and Algorithms",
                 fontsize=13, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(platforms, fontsize=10)
    ax.legend(fontsize=10)

    note = ("Memory consumption remains acceptable across platforms. "
            "Optimization techniques reduce overhead by 30-45%.\n"
            "Raspberry Pi implementations require <5MB for full "
            "cryptographic library, enabling IoT deployment.")
    ax.text(0.5, -0.20, note, transform=ax.transAxes,
            ha="center", fontsize=8, style="italic",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="lightyellow"))

    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    path = os.path.join(OUT, "memory_comparison.png")
    plt.savefig(path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {path}")

if __name__ == "__main__":
    print("Generating bar charts...\n")
    plot_latency_comparison()
    plot_keysize_comparison()
    plot_memory_comparison()
    print("\nAll bar charts saved")
