# Quantum-Secure Communication System

A full-stack web application implementing NIST-standardized Post-Quantum Cryptography (PQC) for quantum-resistant secure communication, with live encryption demos, performance benchmarking, visual analytics, and automated PDF reporting.

![Status](https://img.shields.io/badge/status-active-success)
![Python](https://img.shields.io/badge/python-3.12-blue)
![Flask](https://img.shields.io/badge/flask-web%20framework-black)

---

## Overview

This project benchmarks and demonstrates post-quantum cryptographic algorithms against classical cryptography (RSA, ECC), showing how PQC algorithms like CRYSTALS-Kyber, CRYSTALS-Dilithium, and Falcon provide quantum-safe security with performance comparable to, or better than, classical methods.

## Features

- Live Encryption Demo - Real-time encrypt/decrypt with Kyber KEM + Dilithium digital signatures
- Benchmark Suite - Run live performance benchmarks across 8 algorithms (100 runs each)
- Performance Graphs - 8 auto-generated visualizations (latency, memory, throughput, heatmaps)
- PDF Report Generator - One-click professional report with embedded graphs and analysis
- Algorithm Comparison Mode - Side-by-side metric comparison between any two algorithms
- Dashboard - System overview with quantum-safe vs vulnerable algorithm breakdown

## Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Live Encryption Demo
![Live Demo](screenshots/live-demo.png)

### Benchmark Suite
![Benchmark](screenshots/benchmark.png)

### Performance Graphs
![Graphs](screenshots/graphs.png)

### PDF Report
![Report](screenshots/report.png)

---

## Algorithms Implemented

| Algorithm | Type | Category | Status |
|---|---|---|---|
| CRYSTALS-Kyber 512 / 768 | KEM | Lattice-based | Quantum Safe |
| ML-KEM-512 / 768 | KEM | NIST Standard | Quantum Safe |
| CRYSTALS-Dilithium3 | Signature | Lattice-based | Quantum Safe |
| Falcon-512 | Signature | NTRU Lattice | Quantum Safe |
| RSA-2048 | Classical | Factoring | Vulnerable (baseline) |
| ECC P-256 | Classical | Elliptic Curve | Vulnerable (baseline) |

## Tech Stack

Backend: Python, Flask, liboqs-python (PQC cryptography), matplotlib (graphs), ReportLab (PDF)
Frontend: HTML (Jinja2 templates), vanilla JavaScript, CSS (custom dark theme)
Data: JSON (benchmark results), PNG (generated graphs), PDF (generated reports)

## Project Structure
## Getting Started

### Prerequisites
- Python 3.10+
- pip

### Installation

```bash
git clone https://github.com/Sam-A14/quantum-secure-system.git
cd quantum-secure-system
pip install -r requirements.txt
```

### Run the application

```bash
python3 app.py
```

Open your browser at http://localhost:5000

## Key Results

- Kyber768 key generation is roughly 7000x faster than RSA-2048 (0.05ms vs 400ms+)
- All PQC algorithms remain within practical memory budgets (under 20MB) for embedded deployment
- Hybrid PQC+AES architecture adds only about 8% overhead to total system cost vs pure classical

## Academic Context

Developed as part of research into post-quantum cryptographic system design, benchmarking methodology, and practical migration strategies from classical to quantum-resistant cryptography.

## License

This project is for educational and research purposes.

## Author

Samriddhi Srivastava
GitHub: [@Sam-A14](https://github.com/Sam-A14)
