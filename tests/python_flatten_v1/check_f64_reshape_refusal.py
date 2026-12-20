"""Observe the existing tracked-F64 reshape refusal without changing its status."""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def pin(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--bindings", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--operation", choices=("flatten", "reshape"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    native = pin(args.binary)
    assert native == dict(bytes=13795328, sha256="866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac")
    sys.path.insert(0, str(args.bindings.resolve()))
    import heptatorch as ht
    assert Path(ht.__file__).resolve() == args.bindings.resolve() / "heptatorch/__init__.py"
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {str(p): pin(p) for p in sorted((args.bindings / "heptatorch").glob("*.py"))}
    sources[str(Path(__file__).resolve())] = pin(Path(__file__))
    originals = args.output / "executed-sources"
    originals.mkdir()
    for index, path in enumerate(sources):
        (originals / f"{index:02d}-{Path(path).name}").write_bytes(Path(path).read_bytes())
    with ht.TensorSession(args.binary, expected_sha256=native["sha256"],
                          trace_directory=args.output / "native") as session:
        x = session.tensor([[1., 2., 3.], [4., 5., 6.]], dtype=ht.float64, requires_grad=True)
        before, data = x.metadata(), x.to_bytes()
        try:
            x.flatten() if args.operation == "flatten" else x.reshape(6)
        except ht.NativeError as error:
            status = error.status
            assert status == 7
        else:
            raise AssertionError("the recorded missing tracked-F64 reshape path unexpectedly succeeded")
        assert x.metadata() == before and x.to_bytes() == data
        assert session.audit()
    terminal = json.loads((args.output / "native/transport.json").read_text())
    assert terminal["clean_eof"] and terminal["process_stopped"] and terminal["exit_code"] == 0
    assert terminal["binary_before"] == terminal["binary_after"] == native
    assert not terminal["cleanup_errors"]
    report = dict(schema="heptatorch.python.flatten.existing-f64-refusal.v1",
                  status="OBSERVED_EXISTING_NATIVE_REFUSAL", operation=args.operation,
                  native_status=status, source_unchanged=True, session_audit=True,
                  native=native, sources_before=sources,
                  sources_after={path: pin(Path(path)) for path in sources},
                  clean_native_exit=True, frames=terminal["completed_frames"],
                  numerical_case_pass=False, torch_executed=False, original35_qualified=False)
    assert report["sources_before"] == report["sources_after"] and pin(args.binary) == native
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "operation", "native_status", "frames")}, sort_keys=True))


if __name__ == "__main__":
    main()
