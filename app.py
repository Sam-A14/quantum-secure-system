import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, request, jsonify, send_file
import json
import threading
import time

app = Flask(__name__)

# Global progress tracker for benchmark
benchmark_progress = {
    "running": False,
    "current": "",
    "percent": 0,
    "results": None,
    "error": None
}

# ─────────────────────────────────────────
# PAGE ROUTES
# ─────────────────────────────────────────

@app.route("/")
def dashboard():
    stats = get_dashboard_stats()
    return render_template("dashboard.html", stats=stats)

@app.route("/demo")
def demo():
    return render_template("demo.html")

@app.route("/benchmark")
def benchmark():
    return render_template("benchmark.html")

@app.route("/graphs")
def graphs():
    graphs_list = get_available_graphs()
    csv_data    = get_csv_data("latency")
    return render_template("graphs.html",
                           graphs=graphs_list,
                           csv_data=csv_data)

@app.route("/report")
def report():
    return render_template("report.html")

# ─────────────────────────────────────────
# API — DEMO ENCRYPTION
# ─────────────────────────────────────────

@app.route("/api/encrypt", methods=["POST"])
def api_encrypt():
    try:
        data      = request.get_json()
        message   = data.get("message", "Hello World")
        kem_algo  = data.get("kem_algorithm", "Kyber512")
        sig_algo  = data.get("sig_algorithm", "Dilithium3")

        from src.core.encryption_pipeline import run_encrypt
        result = run_encrypt(message, kem_algo, sig_algo)

        return jsonify({
            "success": True,
            "ciphertext_preview": result["ciphertext"].hex()[:64] + "...",
            "ciphertext_full": result["ciphertext"].hex(),
            "ciphertext_length":  len(result["ciphertext"]),
            "signature_preview":  result["signature"].hex()[:32] + "...",
            "signature_full":   result["signature"].hex(),
            "signature_length":   len(result["signature"]),
            "kem_algorithm":      kem_algo,
            "sig_algorithm":      sig_algo,
            "timings": {
                "keygen_ms":      round(result["timings"]["keygen_ms"], 4),
                "encap_ms":       round(result["timings"]["encap_ms"], 4),
                "aes_encrypt_ms": round(result["timings"]["aes_encrypt_ms"], 4),
                "sign_ms":        round(result["timings"]["sign_ms"], 4),
                "total_ms":       round(result["timings"]["total_ms"], 4)
            },
            "iv_hex":         result["iv"].hex(),
            "kem_ct_hex":     result["kem_ciphertext"].hex(),
            "secret_key_hex": result["secret_key"].hex(),
            "sig_pub_hex":    result["sig_public_key"].hex(),
            "sig_sec_hex":    result["sig_secret_key"].hex(),
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/decrypt", methods=["POST"])
def api_decrypt():
    try:
        data = request.get_json()
        from src.core.encryption_pipeline import run_decrypt
        from src.crypto.pqc.kyber import decapsulate as kyber_decap

        packet = {
            "ciphertext":    bytes.fromhex(data["ciphertext_hex"]),
            "iv":            bytes.fromhex(data["iv_hex"]),
            "kem_ciphertext":bytes.fromhex(data["kem_ct_hex"]),
            "secret_key":    bytes.fromhex(data["secret_key_hex"]),
            "signature":     bytes.fromhex(data["signature_hex"]),
            "sig_public_key":bytes.fromhex(data["sig_pub_hex"]),
            "sig_secret_key":bytes.fromhex(data["sig_sec_hex"]),
            "kem_algorithm": data["kem_algorithm"],
            "sig_algorithm": data["sig_algorithm"],
        }
        result = run_decrypt(packet)
        return jsonify({
            "success":          True,
            "plaintext":        result["plaintext"],
            "signature_valid":  result["signature_valid"],
            "timings":          result["timings"]
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ─────────────────────────────────────────
# API — BENCHMARK
# ─────────────────────────────────────────

@app.route("/api/benchmark/start", methods=["POST"])
def api_benchmark_start():
    global benchmark_progress
    if benchmark_progress["running"]:
        return jsonify({"success": False, "error": "Already running"})

    benchmark_progress = {
        "running": True,
        "current": "Starting...",
        "percent": 0,
        "results": None,
        "error":   None
    }

    thread = threading.Thread(target=run_benchmark_thread)
    thread.daemon = True
    thread.start()
    return jsonify({"success": True})


@app.route("/api/benchmark/progress")
def api_benchmark_progress():
    global benchmark_progress
    return jsonify(benchmark_progress)


@app.route("/api/benchmark/results")
def api_benchmark_results():
    try:
        from src.utils.file_handler import load_json
        results = load_json("data/raw/benchmark_results_latest.json")
        rows = []
        for algo, data in results["latency"].items():
            mem  = results["memory"].get(algo, {})
            ksz  = results["key_sizes"].get(algo, {})
            rows.append({
                "algorithm":      algo,
                "type":           data.get("type", ""),
                "keygen_ms":      data.get("keygen_ms", 0),
                "encap_ms":       data.get("encap_ms", data.get("sign_ms", 0)),
                "decap_ms":       data.get("decap_ms", data.get("verify_ms", 0)),
                "peak_memory_kb": mem.get("peak_memory_kb", 0),
                "public_key_bytes": ksz.get("public_key_bytes", 0),
                "quantum_safe":   ksz.get("quantum_safe", "UNKNOWN")
            })
        return jsonify({"success": True, "rows": rows})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route("/api/compare", methods=["POST"])
def api_compare():
    try:
        data  = request.get_json()
        algo1 = data.get("algo1")
        algo2 = data.get("algo2")
        from src.utils.file_handler import load_json
        results = load_json("data/raw/benchmark_results_latest.json")

        def extract(algo):
            lat = results["latency"].get(algo, {})
            mem = results["memory"].get(algo, {})
            ksz = results["key_sizes"].get(algo, {})
            return {
                "algorithm":        algo,
                "keygen_ms":        lat.get("keygen_ms", 0),
                "encap_ms":         lat.get("encap_ms", lat.get("sign_ms", 0)),
                "decap_ms":         lat.get("decap_ms", lat.get("verify_ms", 0)),
                "peak_memory_kb":   mem.get("peak_memory_kb", 0),
                "public_key_bytes": ksz.get("public_key_bytes", 0),
                "quantum_safe":     ksz.get("quantum_safe", "UNKNOWN")
            }

        return jsonify({
            "success": True,
            "algo1":   extract(algo1),
            "algo2":   extract(algo2)
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

# ─────────────────────────────────────────
# API — GRAPHS
# ─────────────────────────────────────────

@app.route("/api/graphs/regenerate", methods=["POST"])
def api_regenerate_graphs():
    try:
        from src.visualization.bar_charts import (
            plot_latency_comparison,
            plot_keysize_comparison,
            plot_memory_comparison)
        from src.visualization.heatmap import plot_performance_heatmap
        from src.visualization.line_graphs import plot_throughput, plot_keygen_trend
        from src.visualization.pie_charts import (
            plot_security_distribution,
            plot_overhead_distribution)

        plot_latency_comparison()
        plot_keysize_comparison()
        plot_memory_comparison()
        plot_performance_heatmap()
        plot_throughput()
        plot_keygen_trend()
        plot_security_distribution()
        plot_overhead_distribution()
        return jsonify({"success": True,
                        "message": "All graphs regenerated"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route("/api/csv/get/<csv_name>")
def api_get_csv(csv_name):
    try:
        import pandas as pd
        allowed = ["latency","memory","keysize","throughput","heatmap"]
        if csv_name not in allowed:
            return jsonify({"success": False, "error": "Invalid CSV"})
        path = f"data/processed/{csv_name}.csv"
        df   = pd.read_csv(path)
        return jsonify({
            "success": True,
            "columns": list(df.columns),
            "rows":    df.to_dict(orient="records")
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route("/api/csv/update", methods=["POST"])
def api_update_csv():
    try:
        import pandas as pd
        data     = request.get_json()
        csv_name = data.get("csv_name")
        rows     = data.get("rows")
        allowed  = ["latency","memory","keysize","throughput","heatmap"]
        if csv_name not in allowed:
            return jsonify({"success": False, "error": "Invalid CSV"})
        path = f"data/processed/{csv_name}.csv"
        df   = pd.DataFrame(rows)
        df.to_csv(path, index=False)
        return jsonify({"success": True,
                        "message": f"{csv_name}.csv updated"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route("/graphs/image/<filename>")
def serve_graph(filename):
    path = os.path.join("data", "final_graphs", filename)
    if os.path.exists(path):
        return send_file(path, mimetype="image/png")
    return "Not found", 404

# ─────────────────────────────────────────
# API — REPORT
# ─────────────────────────────────────────

@app.route("/api/report/generate", methods=["POST"])
def api_generate_report():
    try:
        from reports.auto_report import build_report
        path = build_report()
        return jsonify({"success": True,
                        "message": "Report generated",
                        "path":    path})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route("/api/report/download")
def api_download_report():
    path = os.path.join("reports", "quantum_secure_report.pdf")
    if os.path.exists(path):
        return send_file(path,
                         mimetype="application/pdf",
                         as_attachment=True,
                         download_name="quantum_secure_report.pdf")
    return jsonify({"error": "Report not found"}), 404


@app.route("/api/report/view")
def api_view_report():
    path = os.path.join("reports", "quantum_secure_report.pdf")
    if os.path.exists(path):
        return send_file(path, mimetype="application/pdf")
    return jsonify({"error": "Report not found"}), 404

# ─────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────

def run_benchmark_thread():
    global benchmark_progress
    try:
        from src.metrics.latency_tracker import (
            measure_kem_latency,
            measure_sig_latency,
            measure_classical_latency)
        from src.metrics.memory_tracker import (
            measure_kem_memory,
            measure_sig_memory,
            measure_classical_memory)
        from src.metrics.throughput_tracker import measure_aes_throughput
        from src.utils.file_handler import save_json
        from datetime import datetime
        import oqs

        results = {
            "metadata":   {"timestamp": datetime.now().isoformat(),
                           "runs": 50},
            "latency":    {},
            "memory":     {},
            "throughput": {},
            "key_sizes":  {}
        }

        steps = [
            ("Kyber512",   "KEM"),
            ("Kyber768",   "KEM"),
            ("ML-KEM-512", "KEM"),
            ("ML-KEM-768", "KEM"),
            ("Dilithium3", "SIG"),
            ("Falcon-512", "SIG"),
            ("RSA2048",    "CLASSICAL"),
            ("ECCP256",    "CLASSICAL"),
        ]
        total = len(steps)

        for i, (algo, atype) in enumerate(steps):
            benchmark_progress["current"] = f"Running {algo}..."
            benchmark_progress["percent"] = int((i / total) * 80)

            if atype == "KEM":
                lat = measure_kem_latency(algo, runs=50)
                mem = measure_kem_memory(algo, runs=10)
                kem = oqs.KeyEncapsulation(algo)
                d   = kem.details
                results["key_sizes"][algo] = {
                    "public_key_bytes":  d["length_public_key"],
                    "secret_key_bytes":  d["length_secret_key"],
                    "ciphertext_bytes":  d["length_ciphertext"],
                    "quantum_safe":      "PROTECTED",
                    "type":              "KEM"
                }
            elif atype == "SIG":
                lat = measure_sig_latency(algo, runs=50)
                mem = measure_sig_memory(algo, runs=10)
                sig = oqs.Signature(algo)
                d   = sig.details
                results["key_sizes"][algo] = {
                    "public_key_bytes": d["length_public_key"],
                    "secret_key_bytes": d["length_secret_key"],
                    "quantum_safe":     "PROTECTED",
                    "type":             "SIG"
                }
            else:
                lat = measure_classical_latency(algo, runs=50)
                mem = measure_classical_memory(algo, runs=10)
                results["key_sizes"][algo] = {
                    "public_key_bytes": 294 if algo == "RSA2048" else 65,
                    "secret_key_bytes": 0,
                    "quantum_safe":     "VULNERABLE",
                    "type":             "CLASSICAL"
                }

            results["latency"][algo] = lat
            results["memory"][algo]  = mem

        benchmark_progress["current"] = "Running throughput tests..."
        benchmark_progress["percent"] = 85
        results["throughput"]["AES256"] = measure_aes_throughput(runs=5)

        benchmark_progress["current"] = "Saving results..."
        benchmark_progress["percent"] = 90
        os.makedirs("data/raw", exist_ok=True)
        save_json(results,
                  "data/raw/benchmark_results_latest.json")

        benchmark_progress["current"] = "Done"
        benchmark_progress["percent"] = 100
        benchmark_progress["running"] = False
        benchmark_progress["results"] = "complete"

    except Exception as e:
        benchmark_progress["running"] = False
        benchmark_progress["error"]   = str(e)
        benchmark_progress["current"] = f"Error: {e}"


def get_dashboard_stats():
    stats = {
        "pqc_count":       6,
        "classical_count": 2,
        "total_algos":     8,
        "system_status":   "READY",
        "last_benchmark":  "Not run yet",
        "kyber_speed":     "0.05 ms",
        "rsa_speed":       "519 ms",
        "speedup":         "~10000x"
    }
    try:
        from src.utils.file_handler import load_json
        r = load_json("data/raw/benchmark_results_latest.json")
        ts = r.get("metadata", {}).get("timestamp", "")
        if ts:
            stats["last_benchmark"] = ts[:19].replace("T", " ")
        k = r["latency"].get("Kyber512", {})
        if k:
            stats["kyber_speed"] = f"{k.get('keygen_ms',0):.4f} ms"
        rsa = r["latency"].get("RSA2048", {})
        if rsa:
            stats["rsa_speed"] = f"{rsa.get('keygen_ms',0):.1f} ms"
            if k and k.get("keygen_ms", 0) > 0:
                ratio = rsa.get("keygen_ms", 0) / k.get("keygen_ms", 1)
                stats["speedup"] = f"~{int(ratio):,}x"
    except:
        pass
    return stats


def get_available_graphs():
    graph_dir = "data/final_graphs"
    graphs    = []
    names = {
        "latency_comparison.png":    "Figure 4 — Latency Comparison",
        "keysize_comparison.png":    "Figure 8 — Key Size Comparison",
        "memory_comparison.png":     "Figure 5 — Memory Usage",
        "heatmap_performance.png":   "Figure 7 — Performance Heatmap",
        "throughput_graph.png":      "Figure 6 — Throughput",
        "keygen_trend.png":          "Keygen Trend",
        "security_distribution.png": "Security Distribution",
        "overhead_distribution.png": "Figure 10 — Overhead Breakdown",
    }
    for fname, label in names.items():
        fpath = os.path.join(graph_dir, fname)
        if os.path.exists(fpath):
            graphs.append({"filename": fname, "label": label})
    return graphs


def get_csv_data(csv_name):
    try:
        import pandas as pd
        df = pd.read_csv(f"data/processed/{csv_name}.csv")
        return {
            "columns": list(df.columns),
            "rows":    df.to_dict(orient="records")
        }
    except:
        return {"columns": [], "rows": []}


def start_socket_server():
    import socket as sock_module
    from src.core.encryption_pipeline import run_decrypt
    import json, base64

    def decode_packet(raw):
        data = json.loads(raw)
        return {
            "ciphertext":     base64.b64decode(data["ciphertext"]),
            "iv":             base64.b64decode(data["iv"]),
            "kem_ciphertext": base64.b64decode(data["kem_ciphertext"]),
            "secret_key":     base64.b64decode(data["secret_key"]),
            "signature":      base64.b64decode(data["signature"]),
            "sig_public_key": base64.b64decode(data["sig_public_key"]),
            "sig_secret_key": base64.b64decode(data["sig_secret_key"]),
            "kem_algorithm":  data["kem_algorithm"],
            "sig_algorithm":  data["sig_algorithm"],
        }

    server_sock = sock_module.socket(sock_module.AF_INET, sock_module.SOCK_STREAM)
    server_sock.setsockopt(sock_module.SOL_SOCKET, sock_module.SO_REUSEADDR, 1)
    try:
        server_sock.bind(("127.0.0.1", 65432))
        server_sock.listen()
        print("[SOCKET SERVER] Running on 127.0.0.1:65432")
        while True:
            try:
                conn, addr = server_sock.accept()
                raw = b""
                while True:
                    chunk = conn.recv(65536)
                    if not chunk:
                        break
                    raw += chunk
                packet = decode_packet(raw.decode())
                result = run_decrypt(packet)
                print(f"[SOCKET SERVER] Decrypted: {result['plaintext'][:60]}")
                conn.close()
            except Exception as e:
                print(f"[SOCKET SERVER] Error: {e}")
    except OSError:
        print("[SOCKET SERVER] Port 65432 already in use - skipping")


if __name__ == "__main__":
    print("\n" + "="*50)
    print("  Quantum Secure System — Web UI")
    print("  Open browser at: http://localhost:5000")
    print("="*50 + "\n")
    sock_thread = threading.Thread(target=start_socket_server)
    sock_thread.daemon = True
    sock_thread.start()
    app.run(debug=True, host="0.0.0.0", port=5000)
