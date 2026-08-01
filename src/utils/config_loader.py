import yaml
import os

def load_config(config_path=None):
    if config_path is None:
        base = os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))))
        config_path = os.path.join(base, "configs", "experiment_config.yaml")

    with open(config_path, "r") as f:
        config = yaml.safe_load(f)
    return config

def get_algorithms(config):
    kem = config["algorithms"]["pqc"]["kem"]
    sigs = config["algorithms"]["pqc"]["signature"]
    classical = config["algorithms"]["classical"]
    return kem, sigs, classical

def get_paths(config):
    return config["paths"]

def get_runs(config):
    return config["experiment"]["runs"]

def get_message_sizes(config):
    return config["message_sizes"]

def get_security_rating(config, algorithm):
    ratings = config.get("security_ratings", {})
    return ratings.get(algorithm, "UNKNOWN")

if __name__ == "__main__":
    config = load_config()
    print("Config loaded successfully")
    print(f"Experiment: {config['experiment']['name']}")
    print(f"Runs: {config['experiment']['runs']}")
    kem, sigs, classical = get_algorithms(config)
    print(f"KEM algorithms: {kem}")
    print(f"Signature algorithms: {sigs}")
    print(f"Classical algorithms: {classical}")