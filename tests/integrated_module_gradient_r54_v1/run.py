#!/usr/bin/env python3
"""Run the complete frozen Module lifecycle population against one explicit native client."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[1]
sys.path.insert(0, str(HERE))
from cases import State, exercise, need
from plan import plan


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def frozen_inputs():
    frozen = json.loads((HERE / "FROZEN_INPUTS.json").read_bytes())
    for name, identity in frozen["files"].items():
        need(pin((REPOSITORY / name).read_bytes()) == identity, "frozen input changed: " + name)
    cases = plan()
    need(cases == json.loads((HERE / "FIXED_PLAN.json").read_bytes())
         and len(cases) == frozen["cases_per_client"] == 187,
         "the complete original Module population must run unchanged")
    return frozen, cases


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--label", required=True)
    args = parser.parse_args()
    need(not sys.flags.optimize and not args.output.exists(), "active assertions and a fresh output required")
    frozen, cases = frozen_inputs()
    client = args.client.resolve()
    paths = sorted((client / "heptatorch").glob("*.py"))
    sources = {path.name: pin(path.read_bytes()) for path in paths}
    need(len(sources) == 14, "complete client14")
    native = pin(args.binary.read_bytes())
    need(native["sha256"] == args.expected_sha256, "explicit native image pin")
    page = load(REPOSITORY / "tests/page_cursor_native_r53_v1/run.py", "module_frozen_frames")
    sys.path.insert(0, str(client))
    import heptatorch as ht
    need(Path(ht.__file__).resolve() == client / "heptatorch/__init__.py", "selected native client import")
    args.output.mkdir(parents=True, exist_ok=False)
    write(args.output / "plan.json", cases)
    write(args.output / "FROZEN_INPUTS.json", frozen)
    rows = []
    for case in cases:
        row = {"case": case, "status": "FAIL", "observation": {}}
        directory = args.output / case["name"]
        try:
            with ht.TensorSession(args.binary, expected_sha256=args.expected_sha256,
                                  trace_directory=directory, timeout=120) as session:
                state = State(ht, session)
                try:
                    exercise(state, case, row["observation"])
                    need(session.audit(), "complete native obligation audit after case")
                    row["status"] = "PASS"
                except BaseException:
                    row["error"] = traceback.format_exc()
                finally:
                    errors = state.cleanup()
                    if errors:
                        row["cleanup_errors"] = errors
                        row["status"] = "FAIL"
            trace = page.frames(directory, native)
            row["frame_count"] = trace["frame_count"]
            row["complete_frame_readback"] = {
                "frame_count": trace["frame_count"],
                "requests": trace["request"]["pin"],
                "responses": trace["response"]["pin"],
                "all_envelopes_events_and_statuses_checked": True}
        except BaseException:
            row["status"] = "FAIL"
            row["process_or_trace_error"] = traceback.format_exc()
        finally:
            ht.set_grad_enabled(True)
        terminal = directory / "transport.json"
        if terminal.exists():
            row["transport"] = json.loads(terminal.read_bytes())
            row["transport_pin"] = pin(terminal.read_bytes())
        rows.append(row)
        write(args.output / (case["name"] + ".json"), row)
        print(json.dumps({"case": case["name"], "status": row["status"],
                          "error": row.get("error", row.get("process_or_trace_error")),
                          "cleanup_errors": row.get("cleanup_errors")}), flush=True)
    unchanged = (sources == {path.name: pin(path.read_bytes()) for path in paths}
                 and native == pin(args.binary.read_bytes()))
    frozen_after, cases_after = frozen_inputs()
    unchanged = unchanged and frozen_after == frozen and cases_after == cases
    passed = sum(row["status"] == "PASS" for row in rows)
    transports = [row["transport"] for row in rows if "transport" in row]
    clean = sum(t["clean_eof"] and t["process_stopped"] and t["exit_code"] == 0
                and not t["cleanup_errors"] for t in transports)
    report = dict(schema="heptatorch.module-gradient.native.r54.v1", label=args.label,
                  status="PASS" if unchanged and passed == 187 and clean == 187 else "FAIL",
                  passed=passed, total=187, cases=rows, native=native,
                  sources=sources, client=str(client), all_inputs_unchanged=unchanged,
                  runner=pin(Path(__file__).read_bytes()), plan=pin((args.output / "plan.json").read_bytes()),
                  native_processes_started=len(transports), clean_native_processes=clean,
                  complete_frame_pairs=sum(row.get("frame_count", 0) for row in rows),
                  observed_completed_frames=sum(t["completed_frames"] for t in transports),
                  partial_or_aborted_captures=len(transports) - clean,
                  native_replay_performed=False, numerical_oracle="literal exact dyadic values",
                  lifecycle_oracle="native weak locks and all eight Storage words",
                  upstream_contract="frozen PyTorch 31a77fc9 Module.zero_grad source",
                  pytorch_215_wheel_executed=False, full_module_contract_qualified=False,
                  full_pytorch_rewrite_complete=False)
    write(args.output / "REPORT.json", report)
    print(json.dumps({key: report[key] for key in ("status", "passed", "total",
                      "native_processes_started", "clean_native_processes", "complete_frame_pairs")}), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
