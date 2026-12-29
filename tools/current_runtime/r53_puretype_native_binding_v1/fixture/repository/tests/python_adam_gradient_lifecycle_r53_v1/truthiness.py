#!/usr/bin/env python3
"""Exercise Adam zero_grad truthiness and exception behavior on native storage."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback


HELPER_PATH = Path(__file__).resolve().with_name("run.py")
SPEC = importlib.util.spec_from_file_location("adam_lifecycle_helpers", HELPER_PATH)
H = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(H)


def plan():
    kinds = ("false", "true", "zero", "one", "none", "empty_list", "nonempty_list",
             "empty_string", "nonempty_string", "bool_false", "bool_true",
             "bool_error_with_gradient", "bool_error_without_gradient")
    return [{"name": optimizer + "_" + kind, "optimizer": optimizer, "kind": kind}
            for optimizer in ("Adam", "AdamW") for kind in kinds]


def exercise(ht, session, case, observation):
    parameter = session.tensor([2.0, 3.0], requires_grad=True)
    optimizer = getattr(ht.optim, case["optimizer"])([parameter])
    kind = case["kind"]
    basic = {"false": False, "true": True, "zero": 0, "one": 1, "none": None,
             "empty_list": [], "nonempty_list": [1], "empty_string": "", "nonempty_string": "x"}
    calls = []

    class TruthError(Exception):
        pass

    error = TruthError("caller truthiness failed")

    class Flag:
        def __bool__(self):
            calls.append(1)
            if kind.startswith("bool_error"):
                raise error
            return kind == "bool_true"

    flag = basic[kind] if kind in basic else Flag()
    absent = kind == "bool_error_without_gradient"
    gradient = weak = storage = None
    if not absent:
        gradient = session.tensor([2.0, 4.0])
        parameter.grad = gradient
        storage = gradient.metadata().storage_id
        weak = session.native.command(42, gradient._handle).value
        observation.update(storage_id=storage, weak_handle=weak,
                           initial_storage=H.storage_words(session, storage))
    before = parameter.to_bytes().hex(), parameter._version
    if kind == "bool_error_with_gradient":
        try:
            optimizer.zero_grad(set_to_none=flag)
        except TruthError as actual:
            H.need(actual is error, "preserve the exact caller truthiness exception")
        else:
            raise AssertionError("caller truthiness error must propagate")
        H.need(parameter.grad is gradient and gradient.tolist() == [2.0, 4.0],
               "truthiness failure must preserve gradient identity and values")
        observation["original_exception_preserved"] = True
    else:
        optimizer.zero_grad(set_to_none=flag)
        if absent:
            H.need(parameter.grad is None and not calls,
                   "zero_grad must not evaluate set_to_none when no gradient exists")
        else:
            truth = kind in ("true", "one", "nonempty_list", "nonempty_string", "bool_true")
            H.need(not gradient._released, "truthiness zeroing must preserve the caller gradient")
            if truth:
                H.need(parameter.grad is None and gradient.tolist() == [2.0, 4.0],
                       "truthy set_to_none removes only the parameter binding")
            else:
                H.need(parameter.grad is gradient and gradient.tolist() == [0.0, 0.0],
                       "falsy set_to_none zeros the existing native gradient")
            observation["set_to_none_truth"] = truth
    H.need((parameter.to_bytes().hex(), parameter._version) == before and not optimizer.state,
           "zero_grad must preserve parameter values, version and uninitialized optimizer state")
    if kind.startswith("bool_") and not absent:
        H.need(calls == [1], "set_to_none is evaluated once for a present gradient")
    observation.update(bool_calls=len(calls), parameter_unchanged=True, state_entries=0)
    parameter.grad = None
    if gradient is not None:
        H.need(H.weak_alive(ht, session, weak), "external gradient must retain Storage after clearing")
        observation["gradient_values"] = gradient.tolist()
        gradient.release()
        observation["final_storage"] = H.storage_words(session, storage)
        observation["storage_expired"] = not H.weak_alive(ht, session, weak)
        H.need(observation["storage_expired"] and observation["final_storage"][5] == 0
               and observation["final_storage"][7] == 1, "no temporary native query reference leak")
        dropped = session.native.command(44, weak)
        H.need(dropped.value == 1 and not dropped.payload, "release native weak Storage reference")
    optimizer.close()
    parameter.release()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--label", required=True)
    args = parser.parse_args()
    H.need(not sys.flags.optimize, "assertions must be enabled")
    client = args.client.resolve()
    paths = sorted((client / "heptatorch").glob("*.py"))
    H.need(len(paths) == 14, "complete fourteen-file client required")
    sources = {p.name: H.pin(p.read_bytes()) for p in paths}
    native = H.pin(args.binary.read_bytes())
    H.need(native["sha256"] == args.expected_sha256, "exact native image required")
    sys.path.insert(0, str(client))
    import heptatorch as ht
    H.need(Path(ht.__file__).resolve() == client / "heptatorch/__init__.py", "selected client import")
    args.output.mkdir(parents=True, exist_ok=False)
    cases, rows = plan(), []
    H.write_json(args.output / "plan.json", cases)
    for case in cases:
        row = {"case": case, "status": "FAIL", "observation": {}}
        trace = args.output / case["name"]
        try:
            with ht.TensorSession(args.binary, expected_sha256=args.expected_sha256,
                                  trace_directory=trace, timeout=120) as session:
                try:
                    exercise(ht, session, case, row["observation"])
                    H.need(session.audit(), "complete native object obligation audit")
                except BaseException:
                    row["error"] = traceback.format_exc()
                else:
                    row["status"] = "PASS"
            row["frames"] = H.check_trace(trace, native)
        except BaseException:
            row["status"] = "FAIL"
            row["process_or_trace_error"] = traceback.format_exc()
        rows.append(row)
        H.write_json(args.output / (case["name"] + ".json"), row)
        print(json.dumps({"case": case["name"], "status": row["status"],
                          "error": row.get("error", row.get("process_or_trace_error"))}), flush=True)
    unchanged = sources == {p.name: H.pin(p.read_bytes()) for p in paths} and native == H.pin(args.binary.read_bytes())
    passed = sum(row["status"] == "PASS" for row in rows)
    report = {"schema": "heptatorch.adam-gradient-truthiness.native.r53.v1", "label": args.label,
              "status": "PASS" if unchanged and passed == len(cases) else "FAIL",
              "passed": passed, "total": len(cases), "cases": rows, "native": native,
              "sources": sources, "all_inputs_unchanged": unchanged,
              "runner": H.pin(Path(__file__).read_bytes()), "helper": H.pin(HELPER_PATH.read_bytes()),
              "frames": sum(row.get("frames", 0) for row in rows),
              "tensor_arithmetic": "HIA native commands", "full_optimizer_contract_qualified": False}
    H.write_json(args.output / "report.json", report)
    print(json.dumps({"status": report["status"], "passed": passed, "total": len(cases),
                      "frames": report["frames"]}, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
