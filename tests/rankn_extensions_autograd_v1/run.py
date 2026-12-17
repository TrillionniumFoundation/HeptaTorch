#!/usr/bin/env python3
"""Run a complete original graph population on the explicit integrated2431 image."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("integrated2431_graph_adapter", HERE / "adapter.py")
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--population", choices=adapter.POPULATIONS, required=True)
    for name in ("runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--native-sha256", required=True)
    args = parser.parse_args()
    adapter.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 "use Python -I -S -B with assertions enabled")
    module, proofs = adapter.select(args.population)
    sys.argv = [str(Path(module.__file__)), *adapter.arguments(args)]
    module.main()
    report_path = args.output / "report.json"
    report = json.loads(report_path.read_bytes())
    adapter.need(report["native_executed"] is True and report["actual_torch_differential"] is True
                 and report["counts"] == adapter.COUNTS[args.population]
                 and report["build"]["functions"] == 2431
                 and report["build"] == report["post_execution_build"],
                 "the complete original population ran against the selected integrated executable")
    summary = dict(schema="heptatorch.integrated2431.graph-native-adapter.v1",
        status="PASS_INTEGRATED2431_ORIGINAL_GRAPH_POPULATION", population=args.population,
        original_gate_report=dict(bytes=report_path.stat().st_size, sha256=adapter.sha(report_path.read_bytes())),
        original_gate_status=report["status"], counts=report["counts"], build=report["build"],
        adapter_derivations=proofs, full_original_population_executed=True,
        native_executed=True, numerical_and_owner_predicates_unchanged=True,
        parent_results_transferred=False, default_runtime_changed=False, full_pytorch_rewrite_complete=False)
    (args.output / "integration.json").write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: summary[key] for key in ("status", "population", "counts")}))


if __name__ == "__main__":
    main()
