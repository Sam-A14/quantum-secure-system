import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

OUT = "data/final_graphs"
os.makedirs(OUT, exist_ok=True)

def plot_security_distribution():
    import pandas as pd
    df = pd.read_csv("data/processed/latency.csv")
    counts = df["quantum_safe"].value_counts()
    colors = ["#2ecc71" if l == "PROTECTED" else "#e74c3c"
              for l in counts.index]
    fig, ax = plt.subplots(figsize=(8, 7))
    wedges, texts, autotexts = ax.pie(
        counts.values, labels=counts.index, autopct="%1.1f%%",
        colors=colors, startangle=90, explode=[0.05]*len(counts),
        textprops={"fontsize": 12})
    for at in autotexts:
        at.set_fontsize(12)
        at.set_fontweight("bold")
    ax.set_title("Algorithm Security Distribution\n(Quantum Safe vs Vulnerable)",
                 fontsize=14, fontweight="bold", pad=20)
    plt.tight_layout()
    path = os.path.join(OUT, "security_distribution.png")
    plt.savefig(path, dpi=300)
    plt.close()
    print(f"Saved: {path}")

def plot_overhead_distribution():
    # Exact values from Figure 10 of research paper — two pie charts
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))

    # Left pie — Session Establishment Overhead
    labels1 = ["Key Generation\n(Kyber)", "Key Encapsulation",
               "Decapsulation", "Key Derivation",
               "MAC Computation", "Session Init"]
    sizes1  = [33.3, 20.0, 16.0, 10.7, 6.7, 13.3]
    colors1 = ["#E8534A", "#4472C4", "#2ECC71",
               "#F39C12", "#9B59B6", "#1ABC9C"]
    wedges1, texts1, auto1 = ax1.pie(
        sizes1, labels=labels1, autopct="%1.1f%%",
        colors=colors1, startangle=90,
        explode=[0.05]*len(sizes1),
        textprops={"fontsize": 9})
    for at in auto1:
        at.set_fontweight("bold")
        at.set_fontsize(9)
    ax1.set_title("Session Establishment\nOverhead Breakdown",
                  fontsize=12, fontweight="bold")
    ax1.text(0, -1.45,
             "Session overhead: ~7.5ms per session establishment\n"
             "(One-time cost per communication session)",
             ha="center", fontsize=8, style="italic",
             bbox=dict(boxstyle="round,pad=0.3", facecolor="lightyellow"))

    # Right pie — Total System Cost Distribution
    labels2 = ["AES Bulk Encryption\n(Per-message)",
               "Authentication\nMAC Computation",
               "Network Overhead\n& Retransmission",
               "System Management\n& Logging",
               "PQC Key Exchange\n(One-time)"]
    sizes2  = [65.0, 12.0, 10.0, 5.0, 8.0]
    colors2 = ["#2ECC71", "#9B59B6", "#F39C12", "#95A5A6", "#E8534A"]
    wedges2, texts2, auto2 = ax2.pie(
        sizes2, labels=labels2, autopct="%1.1f%%",
        colors=colors2, startangle=90,
        explode=[0.05]*len(sizes2),
        textprops={"fontsize": 9})
    for at in auto2:
        at.set_fontweight("bold")
        at.set_fontsize(9)
    ax2.set_title("Total System Cost Distribution\n(Per-Communication)",
                  fontsize=12, fontweight="bold")
    ax2.text(0, -1.45,
             "Per-message cost dominated by AES bulk encryption (65%)\n"
             "PQC overhead minimal in total system cost (8%)",
             ha="center", fontsize=8, style="italic",
             bbox=dict(boxstyle="round,pad=0.3", facecolor="lightyellow"))

    fig.suptitle("Figure 10: Computational Overhead Breakdown Analysis",
                 fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    path = os.path.join(OUT, "overhead_distribution.png")
    plt.savefig(path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {path}")

if __name__ == "__main__":
    print("Generating pie charts...\n")
    plot_security_distribution()
    plot_overhead_distribution()
    print("Pie charts saved")
