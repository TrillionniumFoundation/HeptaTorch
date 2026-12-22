"""Materialize the exact qualified modern phase-1 client, runners and reference.

No current frontend module is substituted, and no native test runs here.
Only explicitly selected regular archive members are written below a new
output directory. The complete evidence archive is pinned before reading.
"""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile

ARCHIVE_SHA256 = "c69db41614683a9aae99c460b26e5d778c5c420121b0e83726e435001f6fef03"
NATIVE_SHA256 = "c22c747bb74a1b13c10c42a3715e83ab57e3673e97a91c8befa24f8e41279934"
ROOT = Path(__file__).resolve().parents[2]


def pin(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    archive = Path(__file__).parent / "evidence/joint-phase1-execution-records.tar.gz"
    archive_pin = pin(archive.read_bytes())
    if archive_pin["sha256"] != ARCHIVE_SHA256:
        raise RuntimeError("phase-1 evidence archive SHA256 mismatch")
    files = {}
    with tarfile.open(archive, "r:gz") as stream:
        def read(name):
            member = stream.getmember(name)
            if not member.isfile():
                raise RuntimeError("expected a regular archived file: " + name)
            return stream.extractfile(member).read()

        native = json.loads(read("differential/report.json"))
        reference = json.loads(read("reference/reference.json"))
        if native["status"] != "PASS" or native["passed"] != 266 or native["native"]["sha256"] != NATIVE_SHA256:
            raise RuntimeError("phase-1 qualification report does not match")
        files["reference/reference.json"] = read("reference/reference.json")
        for name, expected in native["bindings"].items():
            if Path(name).name != name or not name.endswith(".py"):
                raise RuntimeError("invalid frozen module name")
            data = read("client/heptatorch/" + name)
            if pin(data) != expected:
                raise RuntimeError("frozen phase-1 client mismatch: " + name)
            files["bindings/python/heptatorch/" + name] = data
        mapping = {
            "run.py": "tests/python_sgd_maximize_v1/run.py",
            "protocol.py": "tests/python_sgd_maximize_v1/protocol.py",
            "lifecycle.py": "tests/python_sgd_maximize_v1/lifecycle.py",
            "gates.py": "tests/python_sgd_maximize_v1/gates.py",
            "regressions.py": "tests/python_sgd_maximize_v1/regressions.py",
            "f64-support.py": "tests/python_sgd_f64_v1/run.py",
            "original-sgd25.py": "tests/native_python_optim_v1/run_native.py",
        }
        for source, destination in mapping.items():
            files[destination] = read("runners/" + source)
        if pin(files[mapping["run.py"]]) != reference["source"]["runner"]:
            raise RuntimeError("phase-1 runner does not match the original reference")
        if pin(files[mapping["f64-support.py"]]) != reference["source"]["support"]:
            raise RuntimeError("phase-1 support does not match the original reference")
        lock = (ROOT / "compatibility/pytorch-oracle-lock.json").read_bytes()
        if pin(lock) != reference["runtime_identity"]["oracle_lock"]:
            raise RuntimeError("reference lock differs from the archived oracle")
        files["compatibility/pytorch-oracle-lock.json"] = lock
    args.output.mkdir(parents=True, exist_ok=False)
    for name, data in files.items():
        destination = args.output / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
    receipt = {"schema": "heptatorch.modern-phase1-replay-tree.v1",
               "archive": archive_pin, "native_sha256": NATIVE_SHA256,
               "files": {name: pin(data) for name, data in sorted(files.items())},
               "native_tests_executed": False,
               "f64_no_grad_qualified": False, "feature_bits": 2003}
    (args.output / "replay-tree.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"output": str(args.output.resolve()), "files": len(files),
                      "native_sha256": NATIVE_SHA256, "native_tests_executed": False}))


if __name__ == "__main__":
    main()
