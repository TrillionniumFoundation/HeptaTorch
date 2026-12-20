"""Build the four-function leaf repair from the complete public 3924 entry."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[3]
ENTRY = ROOT / "tools/current_runtime/scan3924_portable_entry_v1"
INDEX_SHA = "e4a7ffc10b2f47794d0a0a18315d79785375008bfea8283786a6e287274ed3d6"
BASE_NATIVE = "c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf"
CURRENT_NATIVE = "ad3685ab64cc79a48c43068bbb0ae710603e6f21e6b9f76d02c80a5a85224151"
CURRENT_FULL = "3355d616dec4a6cc4e4ab3e896cf64352e14bbeaf232d880805656659657558f"


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, value):
    raw = value if isinstance(value, bytes) else (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)


def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise RuntimeError("use checked Python -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--basis-build", type=Path,
                        help="reuse a completed portable tracked3924 build after checking its actual report and bytes")
    parser.add_argument("--reproduce", action="store_true", help="execute all four unchanged finite regression matrices")
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    inputs, phases = {}, []

    def read(path):
        path = path.resolve(strict=True)
        raw = path.read_bytes()
        assert path not in inputs or inputs[path] == raw, "source changed during execution"
        inputs[path] = raw
        return raw

    def phase(name, argv):
        control = output / "controls" / name
        control.mkdir(parents=True)
        command = [sys.executable, "-I", "-S", "-B", *map(str, argv)]
        save(control / "request.json", dict(argv=command, cwd=str(ROOT)))
        started = time.monotonic()
        with (control / "stdout.txt").open("xb") as stdout, (control / "stderr.txt").open("xb") as stderr:
            result = subprocess.run(command, cwd=ROOT, stdout=stdout, stderr=stderr, check=False)
        row = dict(name=name, exit_code=result.returncode, elapsed_seconds=time.monotonic() - started,
                   stdout=pin((control / "stdout.txt").read_bytes()),
                   stderr=pin((control / "stderr.txt").read_bytes()))
        save(control / "terminal.json", row)
        phases.append(row)
        print(json.dumps(row, sort_keys=True), flush=True)
        assert result.returncode == 0, "phase failed: " + name

    report = dict(schema="heptatorch.detached-leaf3924.public-entry.v1", status="RUNNING",
                  full_pytorch_rewrite_complete=False, physical_admission_transferred=False,
                  previous480_qualification_transferred=False, whole_runtime_qualification=False)
    try:
        save(output / "executed-sources" / "public-entry.py", read(Path(__file__)))
        assert pin(read(ENTRY / "entry-v4-source-index.json"))["sha256"] == INDEX_SHA
        read(ENTRY / "run-tracked-leaf.py")
        basis = args.basis_build.resolve(strict=True) if args.basis_build else output / "basis3924"
        if args.basis_build is None:
            phase("complete-public-basis", [ENTRY / "run-tracked-leaf.py", "--source-lock-sha256", INDEX_SHA,
                                           "--output", basis])
        baseline = json.loads(read(basis / "report.json"))
        assert baseline["status"] == "PASS_COMPLETE_PORTABLE_V4_PAIRED_BUILD_ONLY"
        assert baseline["native"] == dict(bytes=13639680, sha256=BASE_NATIVE)
        assert baseline["immutable_inputs"] == 177 and baseline["unique_immutable_objects"] == 167
        assert baseline["tool_processes"] == 64 and baseline["paired_products"] == 66
        assert baseline["all_entry_inputs_unchanged"] and not baseline["old_physical_qualification_transferred"]
        basis_native = basis / "paired-native/native-first"
        assert pin(read(basis_native / "heptatorch")) == baseline["native"]
        aggregate = basis / "tracked-leaf-v4/generated/aggregate.hepta"
        assert pin(read(aggregate)) == baseline["source"]
        builder = ROOT / "tools/current_runtime/f64_detach_owner_v1/build_candidate.py"
        save(output / "executed-sources" / "build_candidate.py", read(builder))
        for name in ("__init__.py", "_native.py", "_rankn.py", "_tensor.py", "nn.py", "optim.py"):
            path = ROOT / "bindings/python/heptatorch" / name
            save(output / "executed-sources/bindings/python/heptatorch" / name, read(path))
        phase("native-leaf-repair", [builder, "--basis", basis_native,
              "--change", ROOT / "tools/current_runtime/rank5_leaf_dispatch_v1",
              "--change-spec", "source-change-v3.json", "--aggregate", aggregate,
              "--output", output / "native"])
        native_report = json.loads(read(output / "native/report.json"))
        assert native_report["status"] == "PASS_DECLARED_FUNCTION_NATIVE_COLD_BUILD_ONLY"
        assert native_report["native"] == dict(bytes=13643776, sha256=CURRENT_NATIVE)
        assert native_report["units"] == 31 and native_report["unchanged_objects"] == 27
        assert native_report["full_source"]["current"]["sha256"] == CURRENT_FULL
        assert native_report["complete_original_source_inverse"] and native_report["all_inputs_unchanged"]
        binary = output / "native/heptatorch"
        assert pin(read(binary)) == native_report["native"]
        matrices = []
        if args.reproduce:
            tests = [("detached-leaf50", "tests/f64_detach_leaf_v1/run.py", 50),
                     ("canonical-reference24", "tests/f64_detach_leaf_v1/check_references.py", 24),
                     ("rankn26", "tests/python_rankn_transport_v1/run.py", 26),
                     ("tensor21", "tests/python_rankn_transport_v1/legacy.py", 21)]
            for name, source, count in tests:
                save(output / "executed-sources" / source, read(ROOT / source))
                if name == "tensor21":
                    old = "tests/native_python_tensor3844_v1/run_native.py"
                    save(output / "executed-sources" / old, read(ROOT / old))
                phase(name, [ROOT / source, "--binary", binary, "--sha256", CURRENT_NATIVE,
                             "--output", output / "tests" / name])
                raw = read(output / "tests" / name / "report.json")
                result = json.loads(raw)
                assert result["status"] == "PASS"
                actual = result.get("total", result.get("cases_total", len(result.get("cases", []))))
                assert actual == count, (name, actual, count)
                matrices.append(dict(name=name, cases=count, report=pin(raw), status="PASS"))
        for path, raw in inputs.items():
            assert path.read_bytes() == raw, "input changed during execution"
        report.update(status="PASS_BUILD_AND_FINITE_REGRESSIONS" if args.reproduce else "PASS_NATIVE_BUILD_ONLY",
                      basis_rebuilt_here=args.basis_build is None, baseline_report=pin(read(basis / "report.json")),
                      native=native_report["native"], full_source=native_report["full_source"]["current"],
                      binary=str(binary), units=31, unchanged_objects=27,
                      finite_matrices=matrices, all_observed_inputs_unchanged=True)
    except BaseException as error:
        report.update(status="FAIL", failure=dict(type=type(error).__name__, message=str(error),
                                                  traceback=traceback.format_exc()))
        traceback.print_exc()
    report.update(phases=phases, inputs={str(path): pin(raw) for path, raw in inputs.items()})
    save(output / "report.json", report)
    print(json.dumps({key: value for key, value in report.items() if key not in ("phases", "inputs")}, sort_keys=True), flush=True)
    return 1 if report["status"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
