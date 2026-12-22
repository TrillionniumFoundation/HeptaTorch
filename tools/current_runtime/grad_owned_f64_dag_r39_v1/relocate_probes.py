#!/usr/bin/env python3
"""Relocate fixed ownership probes; no native execution or source-root refill."""
import argparse, hashlib, json, os, stat, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
PINS = {"probes/ownership13/probe.py":{"bytes":4826,"sha256":"9d6abc2e11afb8ecc6cb403bd375f97a4ca621853e35f2896df49128f95e31fb"},"probes/ownership13/plan.json":{"bytes":1983,"sha256":"0bc457d3c720602121f9bc6d94156fa5b5ae72890209dfa4e24ae2b7e40ff2c6"},"probes/runner.py":{"bytes":11358,"sha256":"c53a4795a6552cc745642bc95f886b532c20046a4f98d32d423789c5c2478b34"},"probes/ownership5/probe.py":{"bytes":3427,"sha256":"a2fd5714c5e6e17017b11c01b0f7fe60f54c57d3c6cb0af604e37626526b8fca"},"probes/ownership5/plan.json":{"bytes":353,"sha256":"830c615f68aea086aaf466f86af54ad7a8c77b05aaa2d5d4e0ec1c5ddf5c57ef"}}
FIELDS = ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
OLD = b'root=Path("/var/tmp/HeptaTorch-contiguous-r38-v1")'
def need(ok, message):
    if not ok:
        raise RuntimeError(message)
def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
def physical(path):
    value = path.lstat()
    return {key: str(getattr(value, key)) for key in FIELDS}
def regular(path):
    value = path.lstat()
    need(stat.S_ISREG(value.st_mode) and value.st_nlink == 1, "regular single-link input: " + str(path))
    need(not any(p.is_symlink() for p in (path, *path.parents)), "symlink input: " + str(path))
def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete write")
    path.chmod(0o600)
    need(path.read_bytes() == raw, "written bytes")
def materialize(output):
    out = Path(output).absolute()
    need(not os.path.lexists(out) and out.parent.is_dir(), "output must be absent with an existing parent")
    need(not any(p.is_symlink() for p in out.parents), "symlink output parent")
    need(not out.is_relative_to(ROOT), "output must be outside the source package")
    source = {}
    for rel, expected in PINS.items():
        path = ROOT / rel
        regular(path)
        before = physical(path)
        raw = path.read_bytes()
        need(physical(path) == before and pin(raw) == expected, "fixed source: " + rel)
        source[rel] = (path, before, raw)
    out.mkdir(mode=0o700)
    token = b"root=Path(" + json.dumps(str(out)).encode("utf-8") + b")"
    rows = []
    for family in ("ownership13", "ownership5"):
        rel = "probes/" + family + "/probe.py"
        raw = source[rel][2]
        need(raw.count(OLD) == 1 and token not in raw, "one root token")
        adapted = raw.replace(OLD, token, 1)
        need(adapted.count(token) == 1 and adapted.replace(token, OLD, 1) == raw, "exact root inverse")
        target = out / family / "probe.py"
        write(target, adapted)
        plan = "probes/" + family + "/plan.json"
        write(out / family / "plan.json", source[plan][2])
        rows.append({"family": family, "source": pin(raw), "relocated": pin(adapted),
                     "path": str(target), "root_token_only": True, "full_source_inverse": True})
    runner = source["probes/runner.py"][2]
    write(out / "frozen-v2/source/runner.py", runner)
    for rel, (path, before, raw) in source.items():
        need(physical(path) == before and path.read_bytes() == raw, "source unchanged: " + rel)
    report = {"schema": "heptatorch.grad-owned-probe-relocation.r39.v1", "status": "PASS",
              "probes": rows, "runner": pin(runner), "source_paths_not_repopulated": True,
              "all_source_bytes_and_current9_unchanged": True, "products_not_read": True,
              "native_executed": False, "original_assertions_preserved": True,
              "required_probe_python_flags": ["-I", "-S", "-B"],
              "optimized_probe_execution_supported": False,
              "all17_global_gates": "HOLD"}
    write(out / "relocation-report.json", (json.dumps(report, sort_keys=True, indent=2) + "\n").encode())
    return report
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    report = materialize(args.output)
    print(json.dumps({"status": report["status"], "output": str(args.output.absolute()),
                      "native_executed": False}, sort_keys=True))
if __name__ == "__main__":
    main()
