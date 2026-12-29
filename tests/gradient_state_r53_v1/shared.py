#!/usr/bin/env python3
"""Four additional native shared-gradient owner lifecycle cases; separate from the frozen160 gate."""
import argparse
import hashlib
import importlib.util
import json
import sys
import traceback
from pathlib import Path


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def need(value, message):
    if not value:
        raise AssertionError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--label", required=True)
    args = parser.parse_args()
    need(not args.output.exists() and not sys.flags.optimize, "fresh result and active assertions")
    tests = Path(__file__).resolve().parents[1]
    original = tests / "python_requires_grad_attribute_r53_v2/run.py"
    need(pin(original.read_bytes())["sha256"] == "838e4527aa913eb7ea45e63a9e2333f1879b2ba604f4435107653affbc34f813", "frozen snapshot and literal helpers")
    spec = importlib.util.spec_from_file_location("_shared_frozen_helpers", original)
    frozen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(frozen)
    native = pin(args.binary.read_bytes())
    need(native["sha256"] == args.expected_sha256, "actual native identity")
    client = args.client.resolve()
    sources = {path.name: pin(path.read_bytes()) for path in (client / "heptatorch").glob("*.py")}
    need(len(sources) == 14, "complete client14")
    sys.path.insert(0, str(client))
    import heptatorch as ht
    need(Path(ht.__file__).resolve() == client / "heptatorch/__init__.py", "selected complete client")
    args.output.mkdir(parents=True, exist_ok=False)
    cases = [{"dtype": dtype, "rank": rank, "name": "shared-" + dtype + "-r" + str(rank)}
             for dtype in ("float32", "float64") for rank in (5, 64)]
    (args.output / "plan.json").write_text(json.dumps(cases, indent=2, sort_keys=True) + "\n")
    rows = []
    check_trace, checker = frozen.trace_checker()
    for case in cases:
        row = {"case": case, "status": "FAIL", "observation": {}}
        held, cleanup = [], []
        try:
            with ht.TensorSession(args.binary, expected_sha256=args.expected_sha256,
                                  trace_directory=args.output / case["name"], timeout=120) as session:
                try:
                    shape = [2] + [1] * (case["rank"] - 1)
                    dtype = getattr(ht, case["dtype"])
                    raw = frozen.literal(case["dtype"], shape)
                    seed_raw = frozen.literal(case["dtype"], shape, seed=True)
                    x = session.from_bytes(raw, shape, dtype=dtype, requires_grad=True)
                    held.append(x)
                    y = session.from_bytes(raw, shape, dtype=dtype, requires_grad=True)
                    held.append(y)
                    seed = session.from_bytes(seed_raw, shape, dtype=dtype)
                    held.append(seed)
                    x.backward(seed)
                    gradient = x.grad
                    need(gradient is not None, "first native backward binds a gradient")
                    held.append(gradient)
                    original_gradient = frozen.snapshot(gradient)
                    y.grad = gradient
                    need(session.audit(), "two active owners have a valid shared binding")
                    row["observation"]["active_shared_audit"] = True
                    y.requires_grad = False
                    need(session.audit(), "one disabled owner remains in the exact gradient census")
                    row["observation"]["one_disabled_audit"] = True
                    x.requires_grad = False
                    need(session.audit(), "both disabled owners remain in the exact gradient census")
                    row["observation"]["both_disabled_audit"] = True
                    queried = y.grad
                    need(queried is not None, "disabled shared gradient remains accessible")
                    held.append(queried)
                    need(frozen.snapshot(queried) == original_gradient, "same public gradient storage and version")
                    x.grad = None
                    need(session.audit() and x.grad is None, "clearing one owner preserves the remaining binding")
                    remaining = y.grad
                    need(remaining is not None, "second owner's binding persists")
                    held.append(remaining)
                    need(frozen.snapshot(remaining) == original_gradient, "clear never mutates a retained shared gradient")
                    y.grad = None
                    need(y.grad is None and frozen.snapshot(gradient) == original_gradient, "last clear preserves public ownership")
                    need(session.audit(), "all public gradient owners remain valid after both clears")
                    row["observation"]["gradient"] = original_gradient
                    row["status"] = "PASS"
                except BaseException:
                    row["error"] = traceback.format_exc()
                finally:
                    for tensor in reversed(held):
                        if not tensor._released:
                            try:
                                tensor.release()
                            except BaseException:
                                cleanup.append(traceback.format_exc())
                    try:
                        need(session.audit(), "complete post-release ownership audit")
                    except BaseException:
                        cleanup.append(traceback.format_exc())
                    if cleanup:
                        row["cleanup_errors"] = cleanup
                        row["status"] = "FAIL"
            row["frames"] = check_trace(args.output / case["name"], native)
        except BaseException:
            row["status"] = "FAIL"
            row["process_or_trace_error"] = traceback.format_exc()
        (args.output / (case["name"] + ".json")).write_text(json.dumps(row, indent=2, sort_keys=True) + "\n")
        rows.append(row)
        print(json.dumps({"case": case["name"], "status": row["status"], "error": row.get("error")}), flush=True)
    stable = sources == {path.name: pin(path.read_bytes()) for path in (client / "heptatorch").glob("*.py")}
    stable = stable and native == pin(args.binary.read_bytes())
    passed = sum(row["status"] == "PASS" for row in rows)
    report = {"schema": "heptatorch.gradient-state.shared-native.r53.v1", "label": args.label,
              "status": "PASS" if stable and passed == 4 else "FAIL", "passed": passed, "total": 4,
              "cases": rows, "native": native, "sources": sources, "all_inputs_unchanged": stable,
              "runner": pin(Path(__file__).read_bytes()), "frozen_helpers": pin(original.read_bytes()),
              "trace_checker": checker, "plan": pin((args.output / "plan.json").read_bytes()),
              "separate_from_frozen160": True, "full_pytorch_rewrite_complete": False}
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
