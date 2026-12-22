"""Run the original SGD population with explicit F64 admission successors."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "bindings/python"))
import heptatorch as ht


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    old_path = ROOT / "tests/native_python_optim_v1/run_native.py"
    old = load(old_path, "sgd_original_25")
    current = load(Path(__file__).with_name("run.py"), "sgd_f64_controls")
    args.output.mkdir(parents=True, exist_ok=False)
    native = current.pin(args.binary.read_bytes())
    current.need(native["sha256"] == args.expected_sha256, "native image")
    paths = [Path(__file__), old_path, Path(__file__).with_name("run.py")]
    paths += sorted((ROOT / "bindings/python/heptatorch").glob("*.py"))
    inputs = {str(path.relative_to(ROOT)): current.pin(path.read_bytes()) for path in paths}

    def leaf_and_dtype_successor(session):
        x = session.tensor([1.], requires_grad=True)
        old.refuses(ValueError, lambda: ht.optim.SGD([x + x]))
        wide = session.tensor([1.], dtype=ht.float64, requires_grad=True)
        wide.grad = session.tensor([.5], dtype=ht.float64)
        optimizer = ht.optim.SGD([wide], lr=.125)
        optimizer.step()
        current.need(wide.item() == .9375 and wide.metadata().version == 1,
                     "old F64 refusal maps to an actual full-precision native update")
        old.refuses(TypeError, lambda: ht.optim.SGD([session.tensor([1], dtype=ht.int64)]))
        old.refuses(TypeError, lambda: ht.optim.SGD([session.tensor([True], dtype=ht.bool)]))

    def invalid_rates_read_only_dtype_admission(session):
        x = session.tensor([1.], requires_grad=True)
        before = (x.to_bytes(), x.metadata())
        request = session.native.request
        queries = []
        def only_metadata(commands):
            commands = tuple(commands)
            current.need(all(command[0] == 13 or
                             (command[0] == 96 and len(command) > 2 and command[2] == 0)
                             for command in commands), "only read-only dtype admission")
            queries.extend(commands)
            return request(commands)
        session.native.request = only_metadata
        try:
            for rate in (-1., float("nan"), float("inf"), 1e100):
                count = session.native._attempted
                old.refuses(ValueError, lambda rate=rate: ht.optim.SGD([x], lr=rate))
                if rate != 1e100:
                    current.need(session.native._attempted == count, "dtype-independent errors send no request")
            for rate in (True, "0.1", object()):
                count = session.native._attempted
                old.refuses(TypeError, lambda rate=rate: ht.optim.SGD([x], lr=rate))
                current.need(session.native._attempted == count, "type errors send no request")
        finally:
            session.native.request = request
        current.need(queries and (x.to_bytes(), x.metadata()) == before,
                     "F32 range admission reads dtype without mutating native state")

    rows = []
    for case in old.CASES:
        row = dict(name=case.__name__, status="FAIL")
        selected = {"leaf_and_dtype_contracts": leaf_and_dtype_successor,
                    "invalid_rates_no_wire_effect": invalid_rates_read_only_dtype_admission}.get(case.__name__, case)
        try:
            with ht.TensorSession(args.binary, expected_sha256=args.expected_sha256,
                                  trace_directory=args.output / case.__name__) as session:
                selected(session)
                current.need(session.audit(), "ownership audit")
            directories = [args.output / case.__name__]
            if (directories[0] / "peer").exists():
                directories.append(directories[0] / "peer")
            row["frames"] = sum(current.check_trace(path, native) for path in directories)
            row["status"] = "PASS"
        except BaseException:
            row["error"] = traceback.format_exc()
        rows.append(row)
        current.save(args.output / (case.__name__ + ".json"), row)
        print(json.dumps(row), flush=True)
    unchanged = inputs == {str(path.relative_to(ROOT)): current.pin(path.read_bytes()) for path in paths}
    result = dict(schema="heptatorch.sgd-f64.original25-successor.v1", cases=rows, native=native,
                  inputs=inputs, inputs_unchanged=unchanged, unchanged_original_cases=23,
                  explicitly_mapped_cases=["leaf_and_dtype_contracts:F64 refusal -> native success",
                      "invalid_rates_no_wire_effect:F32 overflow requires read-only dtype metadata"],
                  passed=sum(row["status"] == "PASS" for row in rows), total=len(rows),
                  frames=sum(row.get("frames", 0) for row in rows),
                  status="PASS" if unchanged and all(row["status"] == "PASS" for row in rows) else "FAIL")
    current.save(args.output / "report.json", result)
    current.need(result["status"] == "PASS", "original SGD regression with declared successor")


if __name__ == "__main__":
    main()
