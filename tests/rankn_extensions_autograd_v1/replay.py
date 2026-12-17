#!/usr/bin/env python3
"""Read every integrated2431 graph frame with complete original replay predicates."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("integrated2431_graph_replay_adapter", HERE / "adapter.py")
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--population", choices=adapter.POPULATIONS, required=True)
    for name in ("native", "runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--native-sha256", required=True)
    args = parser.parse_args()
    adapter.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 "use Python -I -S -B with assertions enabled")
    _, native_proofs = adapter.select(args.population)
    source_report = json.loads((args.native / "integration.json").read_bytes())
    original_path = args.native / "report.json"
    adapter.need(source_report["status"] == "PASS_INTEGRATED2431_ORIGINAL_GRAPH_POPULATION"
                 and source_report["population"] == args.population
                 and source_report["counts"] == adapter.COUNTS[args.population]
                 and source_report["adapter_derivations"] == native_proofs
                 and source_report["original_gate_report"] == dict(bytes=original_path.stat().st_size,
                     sha256=adapter.sha(original_path.read_bytes())), "complete original integrated execution binding")
    module, proofs = adapter.select(args.population, replay=True)
    sys.argv = [str(Path(module.__file__)), *adapter.arguments(args, replay=True)]
    module.main()
    report_path = args.output / "report.json"
    report = json.loads(report_path.read_bytes())
    adapter.need(report["counts"] == source_report["counts"] and report["build"] == source_report["build"]
                 and report["native_executed_by_reader"] is False and report["torch_executed_by_reader"] is False,
                 "every original raw replay predicate passed without executing either tensor implementation")
    summary = dict(schema="heptatorch.integrated2431.graph-replay-adapter.v1",
        status="PASS_INTEGRATED2431_ORIGINAL_GRAPH_RAW_REPLAY", population=args.population,
        original_gate_report=dict(bytes=report_path.stat().st_size, sha256=adapter.sha(report_path.read_bytes())),
        original_gate_status=report["status"], counts=report["counts"], build=report["build"],
        adapter_derivations=proofs, original_reader_predicates_unchanged=True,
        native_executed_by_reader=False, torch_executed_by_reader=False,
        parent_results_transferred=False, default_runtime_changed=False, full_pytorch_rewrite_complete=False)
    (args.output / "integration.json").write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: summary[key] for key in ("status", "population", "counts")}))


if __name__ == "__main__":
    main()
