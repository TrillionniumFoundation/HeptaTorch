"""Observe 16 separately frozen source-branch controls using the original observer."""
import argparse
import hashlib
import importlib
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ORIGINAL = HERE.parent


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--backend", choices=("native", "torch"))
    parser.add_argument("--binary", type=pathlib.Path)
    parser.add_argument("--expected-binary-sha256")
    parser.add_argument("--bindings", type=pathlib.Path)
    parser.add_argument("--reference", type=pathlib.Path)
    parser.add_argument("--native-results", type=pathlib.Path)
    parser.add_argument("--output", type=pathlib.Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists(), "output must be new"
    freeze = json.loads((HERE / "freeze.json").read_text())
    for name, expected in freeze["source"].items():
        assert pin(HERE / name) == expected, name
    for name, expected in freeze["original_observer"].items():
        assert pin(ORIGINAL / name) == expected, name
    assert pin(HERE / "cases.json") == freeze["matrix"]
    matrix_bytes = (HERE / "cases.json").read_bytes()
    manifest = json.loads(matrix_bytes)
    assert len(manifest["cases"]) == 16
    assert manifest["comparison_policy"] == freeze["comparison_policy"]
    spec = importlib.util.spec_from_file_location("frozen_binary_observer", ORIGINAL / "run.py")
    observer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(observer)
    assert manifest["upstream_commit"] == observer.UPSTREAM
    args.output.mkdir(parents=True)
    (args.output / "cases.json").write_bytes(matrix_bytes)
    if args.native_results:
        assert args.reference is not None
        reference = json.loads(args.reference.read_text())
        native = json.loads(args.native_results.read_text())
        assert reference["backend"] == "torch" and native["backend"] == "native"
        assert reference["torch_version"] == observer.ORACLE_VERSION
        assert reference["torch_git_version"] == observer.ORACLE_COMMIT
        assert reference["case_sha256"] == native["case_sha256"] == freeze["matrix"]["sha256"]
        ids = [r["id"] for r in manifest["cases"]]
        assert [r["id"] for r in reference["results"]] == ids
        assert [r["id"] for r in native["results"]] == ids
        rows = []
        for expected, actual in zip(reference["results"], native["results"]):
            differences = observer.differences(expected, actual, expected["dtype"])
            rows.append({"id": expected["id"], "passed": not differences,
                         "differences": differences})
        report = {"schema": "heptatorch.f64-zero-axis-controls.comparison.v1",
                  "cases": 16, "passed": sum(r["passed"] for r in rows),
                  "case_sha256": freeze["matrix"]["sha256"],
                  "reference": pin(args.reference), "native": pin(args.native_results),
                  "policy": manifest["comparison_policy"], "rows": rows}
        write(args.output / "report.json", report)
        print(json.dumps({"cases": 16, "passed": report["passed"]}), flush=True)
        return 0 if report["passed"] == 16 else 1
    assert args.backend is not None
    if args.backend == "native":
        assert args.binary is not None and args.bindings is not None
        assert pin(args.binary)["sha256"] == args.expected_binary_sha256
        bindings = {p.name: pin(p) for p in sorted((args.bindings / "heptatorch").glob("*.py"))}
        assert bindings == freeze["original_bindings"]
    else:
        torch = importlib.import_module("torch")
        assert torch.__version__ == observer.ORACLE_VERSION
        assert torch.version.git_version == observer.ORACLE_COMMIT
        assert torch.backends.cpu.get_cpu_capability() == "AVX512"
    rows = []
    for index, case in enumerate(manifest["cases"]):
        row = observer.capture_case(args, case, index)
        rows.append(row)
        write(args.output / "cases" / f"{index:04d}.json", row)
        print(json.dumps({"id": case["id"], "status": row["status"],
                          "cleanup_error": row.get("cleanup_error")}), flush=True)
    result = {
        "schema": "heptatorch.f64-zero-axis-controls.capture.v1",
        "backend": args.backend, "cases": len(rows), "results": rows,
        "case_sha256": freeze["matrix"]["sha256"],
        "upstream_commit": observer.UPSTREAM, "python": sys.version,
        "executable": sys.executable,
        "source": {name: pin(HERE / name) for name in ("generate.py", "run.py", "freeze.json")},
        "original_observer": freeze["original_observer"],
    }
    if args.backend == "native":
        result["native_image"] = pin(args.binary)
        result["bindings"] = bindings
    else:
        torch = importlib.import_module("torch")
        result.update(torch_version=torch.__version__, torch_git_version=torch.version.git_version,
                      torch_file=torch.__file__, cpu_capability=torch.backends.cpu.get_cpu_capability(),
                      torch_num_threads=torch.get_num_threads())
    write(args.output / "results.json", result)
    return 1 if any("cleanup_error" in r for r in rows) else 0


if __name__ == "__main__":
    raise SystemExit(main())
