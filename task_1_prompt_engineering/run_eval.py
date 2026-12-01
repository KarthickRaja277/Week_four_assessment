import json
from pathlib import Path
from classifier import classify

ROOT = Path(__file__).resolve().parent

def run_eval(version: int) -> tuple[int, int, float]:
    rows = [json.loads(line) for line in (ROOT / "golden.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    correct = 0
    for row in rows:
        predicted = classify(row["ticket"], version)
        ok = predicted == row["category"]
        correct += int(ok)
        print(f"{'PASS' if ok else 'FAIL'} | expected={row['category']} predicted={predicted} | {row['ticket']}")
    accuracy = correct / len(rows) if rows else 0
    print(f"v{version}: {correct}/{len(rows)} ({accuracy:.2%})")
    return correct, len(rows), accuracy

if __name__ == "__main__":
    run_eval(1)
    run_eval(2)
