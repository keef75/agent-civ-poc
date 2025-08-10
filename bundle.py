import json
import glob
from pathlib import Path
from schemas import canonical_bytes
from provenance import merkle_root

def main():
    """Bundle all artifacts including solution, test results, and conversation logs"""
    leaves = []
    
    # Core artifacts
    for filename in ["solution.py", ".pytest_results.json"]:
        try:
            with open(filename, "rb") as f:
                name = "pytest_results" if filename == ".pytest_results.json" else filename
                leaves.append((name, f.read()))
        except FileNotFoundError:
            pass
    
    # Include conversation logs for full provenance
    log_files = glob.glob("logs/round-*.ndjson")
    for log_file in sorted(log_files):
        try:
            with open(log_file, "rb") as f:
                leaves.append((Path(log_file).name, f.read()))
        except FileNotFoundError:
            pass
    
    # Include policy updates if present
    try:
        with open("policy.json", "rb") as f:
            leaves.append(("policy.json", f.read()))
    except FileNotFoundError:
        pass

    root = merkle_root(leaves)
    bundle = {
        "artifacts": [name for name, _ in leaves], 
        "merkle_root": root,
        "timestamp": __import__('time').time(),
        "version": "1.1.0"
    }
    
    with open("bundle.json", "w", encoding="utf-8") as f:
        json.dump(bundle, f, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    print(root)

if __name__ == "__main__":
    main()