import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import numpy as np

OUT = "data/final_graphs"
os.makedirs(OUT, exist_ok=True)

def plot_performance_heatmap():
    # Exact values from Figure 7 of research paper
    algorithms = ["CRYSTALS-\nKyber", "NTRU\nEncryption",
                  "Dilithium\nSignatures", "AES-256",
                  "Key Derivation", "MAC Computation"]

    metrics = ["Latency\n(Server)", "Latency\n(RPi)", "Memory\n(Server)",
               "Memory\n(RPi)", "Throughput\n(Server)", "Throughput\n(RPi)",
               "Security\nLevel", "Portability"]

    data = np.array([
        [92, 75, 85, 70, 88, 80, 95, 90],
        [89, 72, 82, 68, 85, 78, 92, 88],
        [87, 70, 80, 65, 83, 76, 94, 89],
        [95, 85, 98, 92, 97, 95, 85, 92],
        [90, 78, 92, 80, 89, 82, 88, 91],
        [93, 82, 95, 88, 91, 87, 90, 93],
    ])

    fig, ax = plt.subplots(figsize=(14, 7))
    sns.heatmap(data,
                annot=True, fmt="d",
                cmap="RdYlGn",
                vmin=0, vmax=100,
                xticklabels=metrics,
                yticklabels=algorithms,
                linewidths=0.5,
                linecolor="white",
                ax=ax,
                cbar_kws={"label": "Performance Score (0-100)",
                           "shrink": 0.8})

    ax.set_title("Platform Performance Heatmap – Algorithm Performance Across Metrics",
                 fontsize=13, fontweight="bold", pad=15)
    ax.set_xlabel("", fontsize=11)
    ax.set_ylabel("", fontsize=11)
    plt.xticks(fontsize=10)
    plt.yticks(fontsize=10, rotation=0)

    # Legend
    ex_patch   = mpatches.Patch(color="#2ECC71", label="Excellent (80-100)")
    good_patch = mpatches.Patch(color="#F7DC6F", label="Good (60-79)")
    opt_patch  = mpatches.Patch(color="#E74C3C", label="Needs Optimization (<60)")
    ax.legend(handles=[ex_patch, good_patch, opt_patch],
              loc="lower right", bbox_to_anchor=(1.28, -0.15),
              fontsize=9)

    plt.tight_layout()
    path = os.path.join(OUT, "heatmap_performance.png")
    plt.savefig(path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {path}")

if __name__ == "__main__":
    print("Generating heatmap...\n")
    plot_performance_heatmap()
    print("Heatmap saved")
