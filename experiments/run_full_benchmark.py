import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.benchmarking.benchmark_runner import run_full_benchmark
from src.benchmarking.dataset_builder import build_all
from src.visualization.bar_charts import (plot_latency_comparison,
                                           plot_keysize_comparison,
                                           plot_memory_comparison)
from src.visualization.heatmap import plot_performance_heatmap
from src.visualization.line_graphs import plot_throughput, plot_keygen_trend
from src.visualization.pie_charts import (plot_security_distribution,
                                           plot_overhead_distribution)
from reports.auto_report import build_report

print("\n" + "="*55)
print("  QUANTUM SECURE SYSTEM — FULL PIPELINE")
print("="*55 + "\n")

print("STEP 1: Running benchmarks...")
run_full_benchmark()

print("\nSTEP 2: Building datasets...")
build_all()

print("\nSTEP 3: Generating graphs...")
plot_latency_comparison()
plot_keysize_comparison()
plot_memory_comparison()
plot_performance_heatmap()
plot_throughput()
plot_keygen_trend()
plot_security_distribution()
plot_overhead_distribution()

print("\nSTEP 4: Generating PDF report...")
build_report()

print("\n" + "="*55)
print("  ALL DONE")
print("  Graphs : data/final_graphs/")
print("  Report : reports/quantum_secure_report.pdf")
print("="*55 + "\n")
