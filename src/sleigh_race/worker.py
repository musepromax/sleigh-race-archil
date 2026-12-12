import json, sys
from pathlib import Path
from .agents import run_agent
from .scoring import judge

def main():
    mode = sys.argv[1]
    if mode == "agent":
        name, root = sys.argv[2], Path(sys.argv[3])
        task = json.loads((root/"task.json").read_text())
        out = root/"agents"/name; out.mkdir(parents=True, exist_ok=True)
        result = run_agent(name, task)
        (out/"result.json").write_text(json.dumps(result, indent=2))
        print(json.dumps({"agent": name, "records": len(result["records"])}))
    elif mode == "judge":
        root, expected_path, label = Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
        results = [json.loads(p.read_text()) for p in sorted((root/"agents").glob("*/result.json"))]
        report = judge(results, json.loads(expected_path.read_text()), label)
        (root/"report.json").write_text(json.dumps(report, indent=2))
        print(json.dumps(report))
    else: raise SystemExit(2)
if __name__ == "__main__": main()
