import json
import csv
import os
import pandas as pd
from datetime import datetime

def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def save_json(data, filepath):
    ensure_dir(os.path.dirname(filepath))
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)
    print(f"Saved JSON: {filepath}")

def load_json(filepath):
    with open(filepath, "r") as f:
        return json.load(f)

def save_csv(data, filepath):
    ensure_dir(os.path.dirname(filepath))
    df = pd.DataFrame(data)
    df.to_csv(filepath, index=False)
    print(f"Saved CSV: {filepath}")

def load_csv(filepath):
    return pd.read_csv(filepath)

def save_results(results, filename, base_path="data/raw"):
    ensure_dir(base_path)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(base_path, f"{filename}_{timestamp}.json")
    save_json(results, filepath)
    latest = os.path.join(base_path, f"{filename}_latest.json")
    save_json(results, latest)
    return filepath

if __name__ == "__main__":
    test_data = {"test": "value", "number": 42}
    save_json(test_data, "data/raw/test.json")
    loaded = load_json("data/raw/test.json")
    assert loaded["test"] == "value"
    print("file_handler working correctly")