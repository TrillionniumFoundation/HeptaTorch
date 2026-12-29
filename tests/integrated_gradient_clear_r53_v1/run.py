#!/usr/bin/env python3
"""Expose grad=None regressions separately; a native refusal remains a failure."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

import hashlib
REPOSITORY = Path(__file__).resolve().parents[2]
PAGE_RUNNER = REPOSITORY / "tests/page_cursor_native_r53_v1/run.py"
FROZEN_PROBE = REPOSITORY / "tests/page_cursor_native_r53_v1/probe_grad_clear.py"
assert hashlib.sha256(PAGE_RUNNER.read_bytes()).hexdigest() == 'a42abb0ead7f798b184256648e7d25f405ea5c2166143b533d1af58188a26f3d'
assert hashlib.sha256(FROZEN_PROBE.read_bytes()).hexdigest() == '9cf938c649cb0d895b1f917d926cb3ca6e79c562dcde95df253eb73e78581f3e'

spec = importlib.util.spec_from_file_location("page_cursor_runner", PAGE_RUNNER)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
CASES = (("float16", "float32", 5), ("bfloat16", "float32", 5),
         ("complex64", "complex128", 1), ("complex64", "complex128", 5),
         ("complex128", "complex64", 1), ("complex128", "complex64", 5))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--expected-native-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    client, binary, output = args.client.resolve(strict=True), args.native.resolve(strict=True), args.output.resolve()
    runner.need(not output.exists(), "fresh diagnostic output required")
    native_raw, controller_raw = binary.read_bytes(), Path(__file__).read_bytes()
    support_raw = PAGE_RUNNER.read_bytes()
    native = runner.pin(native_raw)
    runner.need(native["sha256"] == args.expected_native_sha256, "exact native diagnostic endpoint")
    client_raw = {str(path.relative_to(client)): path.read_bytes()
                  for path in sorted((client / "heptatorch").rglob("*.py"))}
    runner.need(len(client_raw) == 14, "complete exact client14")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(client))
    import heptatorch as ht
    runner.need(Path(ht.__file__).resolve() == client / "heptatorch/__init__.py", "exact client import")
    output.mkdir(parents=True)
    (output / "CONTROLLER.py").write_bytes(controller_raw)
    (output / "RUNNER.py").write_bytes(support_raw)
    (output / "FROZEN_PROBE.py").write_bytes(FROZEN_PROBE.read_bytes())
    report = {"schema": "heptatorch.integrated-gradient-clear.r53.v1", "status": "RUNNING",
              "native": native, "controller": runner.pin(controller_raw), "support": runner.pin(support_raw),
              "client_files": {name: runner.pin(raw) for name, raw in client_raw.items()},
              "expected_behavior": "x.grad=None succeeds and a subsequent getter returns None",
              "scope": {"separate_known_regression": True, "full_SOURCE_admission": False,
                        "full_3043_qualification": False, "full_pytorch_rewrite_complete": False},
              "cases": []}
    runner.write(output / "REPORT.json", report)
    for source_name, target_name, rank in CASES:
        name = source_name + "-to-" + target_name + "-rank" + str(rank)
        case = {"case": name, "status": "FAIL"}
        directory = output / name
        directory.mkdir()
        try:
            source, target = getattr(ht, source_name), getattr(ht, target_name)
            complex_input = source_name.startswith("complex")
            values = [2 + 1j, -3 + 2j] if complex_input else [2.0, -3.0]
            seeds = [1 + 2j, 2 - 1j] if complex_input else [1.0, 2.0]
            with ht.TensorSession(binary, expected_sha256=native["sha256"],
                                  trace_directory=directory / "capture") as session:
                x = session.tensor(runner.nested(values, rank), dtype=source, requires_grad=True)
                y = x.to(dtype=target)
                seed = session.tensor(runner.nested(seeds, rank), dtype=target)
                y.backward(seed, retain_graph=True)
                gradient = x.grad
                runner.need(gradient is not None and runner.flatten(gradient.tolist()) == seeds,
                            "cast backward succeeds before clear")
                before = gradient.to_bytes()
                gradient.release()
                del gradient
                refused = None
                try:
                    x.grad = None
                except Exception as error:
                    refused = {"type": type(error).__name__, "message": str(error),
                               "native_status": getattr(error, "status", None)}
                after_gradient = x.grad
                cleared = after_gradient is None
                after = None if cleared else after_gradient.to_bytes()
                if after_gradient is not None:
                    after_gradient.release()
                del after_gradient
                case.update(clear_error=refused, gradient_is_None=cleared,
                            gradient_bytes_before=before.hex(),
                            gradient_bytes_after=None if after is None else after.hex(),
                            refused_clear_preserved_gradient=(refused is not None and after == before))
                seed.release()
                y.release()
                x.release()
                case["native_audit"] = session.audit()
                case["status"] = "PASS" if refused is None and cleared else "FAIL"
            streams = runner.frames(directory / "capture", native)
            case.update(frame_count=streams["frame_count"], request=streams["request"]["pin"],
                        response=streams["response"]["pin"])
        except Exception as error:
            case.update(status="FAIL", error={"type": type(error).__name__, "message": str(error)})
        report["cases"].append(case)
        runner.write(directory / "REPORT.json", case)
        runner.write(output / "REPORT.json", report)
        print(json.dumps(case, sort_keys=True), flush=True)
    unchanged = (binary.read_bytes() == native_raw and Path(__file__).read_bytes() == controller_raw
                 and PAGE_RUNNER.read_bytes() == support_raw
                 and all((client / name).read_bytes() == raw for name, raw in client_raw.items()))
    passed = sum(case["status"] == "PASS" for case in report["cases"])
    report.update(status="PASS" if passed == len(CASES) and unchanged else "FAIL",
                  passed=passed, total=len(CASES), inputs_unchanged=unchanged)
    runner.write(output / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "passed": passed, "total": len(CASES),
                      "report": str(output / "REPORT.json")}, sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
