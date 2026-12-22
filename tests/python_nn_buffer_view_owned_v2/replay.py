#!/usr/bin/env python3
"""Replay frozen Buffer/view/gradient observations on an exact supplied HIA image."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import time

def pin(path):
    raw = Path(path).read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    here = Path(__file__).resolve().parent
    p.add_argument("--archive", type=Path, default=here / "evidence.tar.xz")
    p.add_argument("--index", type=Path, default=here / "evidence-index.json")
    p.add_argument("--variant", choices=("isolated12", "current13"), default="current13")
    p.add_argument("--image", type=Path, required=True)
    p.add_argument("--runtime", type=Path, required=True)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--build-json", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    assert not args.output.exists(), "replay output must be new"
    index_pin = pin(args.index)
    index = json.loads(args.index.read_bytes())
    expected = {r["path"]: {k: r[k] for k in ("bytes", "sha256")} for r in index["files"]}
    variant = index["variants"][args.variant]
    for key, path in (("image", args.image), ("runtime", args.runtime), ("manifest", args.manifest), ("build", args.build_json)):
        assert pin(path) == variant["products"][key], key
    args.output.mkdir(parents=True)
    subprocess.run([sys.executable, "-I", "-S", "-B", str(here / "verify.py"),
                    "--archive", str(args.archive), "--index", str(args.index),
                    "--output", str(args.output / "offline-verification.json")], check=True)
    fixture = args.output / "inputs"
    prefixes = {
        "workers/": fixture / "tests",
        "clients/" + args.variant + "/": fixture / "bindings/python/heptatorch",
        "references/buffer88/": fixture / "reference-v1",
        "references/ownership12/": fixture / "ownership-reference-v1",
        "references/view10/": fixture / "view-reference-v1",
        "references/grad12/": fixture / "grad-reference-v1",
    }
    inputs = {}
    with tarfile.open(args.archive, "r|xz") as archive:
        for member in archive:
            selected = next(((prefix, dst) for prefix, dst in prefixes.items()
                             if member.name.startswith(prefix)), None)
            if selected is None:
                continue
            prefix, dst = selected
            relative = Path(member.name[len(prefix):])
            if relative.parts and relative.parts[0] == "upstream31":
                continue
            assert member.isfile() and not relative.is_absolute() and ".." not in relative.parts
            raw = archive.extractfile(member).read()
            assert {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()} == expected[member.name]
            target = dst / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(raw)
            inputs[str(target)] = expected[member.name]
    assert pin(args.archive) == index["archive"] and pin(args.index) == index_pin
    tests, bindings = fixture / "tests", fixture / "bindings/python"
    records = []
    def stage(label, argv):
        started = time.monotonic()
        r = subprocess.run(argv, capture_output=True, timeout=300)
        (args.output / (label + ".stdout")).write_bytes(r.stdout)
        (args.output / (label + ".stderr")).write_bytes(r.stderr)
        item = {"label": label, "argv": argv, "returncode": r.returncode,
                "seconds": time.monotonic() - started,
                "stdout": pin(args.output / (label + ".stdout")),
                "stderr": pin(args.output / (label + ".stderr"))}
        (args.output / (label + ".process.json")).write_text(json.dumps(item, indent=2) + "\n")
        records.append(item)
        print(json.dumps(item), flush=True)
        assert r.returncode == 0, label
    sha = variant["products"]["image"]["sha256"]
    common = ["--bindings", str(bindings), "--binary", str(args.image),
              "--expected-binary-sha256", sha]
    stage("original110", [sys.executable, "-I", "-S", "-B", str(tests / "qualify_view_candidate_v3.py"),
          "--bindings", str(bindings), "--image", str(args.image), "--expected-image-sha256", sha,
          "--runtime", str(args.runtime), "--manifest", str(args.manifest),
          "--build-json", str(args.build_json), "--output", str(args.output / "original110")])
    stage("grad12-native", [sys.executable, "-I", "-S", "-B", str(tests / "observe_grad.py"),
          "--backend", "native", *common, "--output", str(args.output / "grad12-native")])
    stage("grad12-comparison", [sys.executable, "-I", "-S", "-B", str(tests / "observe_grad.py"),
          "--reference", str(fixture / "grad-reference-v1/results.json"),
          "--candidate", str(args.output / "grad12-native/results.json"),
          "--output", str(args.output / "grad12-comparison")])
    stage("atomic8", [sys.executable, "-I", "-S", "-B", str(tests / "wire_atomic_owned.py"),
          *common, "--output", str(args.output / "atomic8")])
    original = json.loads((args.output / "original110/report.json").read_bytes())
    gradient = json.loads((args.output / "grad12-native/results.json").read_bytes())
    atomic = json.loads((args.output / "atomic8/report.json").read_bytes())
    assert original["qualification_status"] == atomic["status"] == "PASS"
    assert gradient["cleanup_errors"] == []
    for row in gradient["lifetimes"]:
        assert row["snapshots"][-1]["words"][5:11] == [0, 1, 0, 0, 0, 1]
    assert all(pin(path) == identity for path, identity in inputs.items())
    for key, path in (("image", args.image), ("runtime", args.runtime), ("manifest", args.manifest), ("build", args.build_json)):
        assert pin(path) == variant["products"][key]
    report = {"schema": "heptatorch.buffer-view-owned.public-replay.v2", "status": "PASS",
              "variant": args.variant, "real_oracle_cases": 122, "atomic_wire_cases": 8,
              "native_executed": True, "torch_reexecuted": False,
              "image": variant["products"]["image"], "input_files": len(inputs),
              "processes": records, "no_grad_status12_branch_qualified": False}
    (args.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
