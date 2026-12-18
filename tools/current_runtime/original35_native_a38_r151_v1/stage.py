#!/usr/bin/env python3
"""Stage one completely pinned execution package, then replace this interpreter."""
import hashlib
import json
import os
from pathlib import Path
import stat
import sys


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    need(len(sys.argv) == 3 and sys.flags.isolated and sys.flags.no_site
         and sys.dont_write_bytecode and not sys.flags.optimize, "frozen isolated stage request")
    raw = sys.stdin.buffer.read(1048577)
    need(len(raw) <= 1048576 and len(raw) == int(sys.argv[2])
         and identity(raw)["sha256"] == sys.argv[1], "whole exact launch payload")
    package = json.loads(raw)
    need(package["schema"] == "heptatorch.original35-a38-immutable-launch.v1", "exact launch schema")
    root = Path(package["root"])
    need(root.is_absolute() and root.resolve() == root and not root.exists(), "fresh canonical controller root")
    required = {"contract.py", "scope.json", "run.py", "generator.py", "process.py", "config.json"}
    need(set(package["files"]) == required, "complete execution file population")
    materialized = {}
    for name, row in package["files"].items():
        source = row["text"].encode("utf-8")
        need(identity(source) == row["pin"] and row["mode"] == 0o644, "complete frozen staged file")
        materialized[name] = source
    config = json.loads(materialized["config.json"])
    need(config["supervisor"] == str(root / "process.py"), "same original staged supervisor")
    need(Path(config["python"]).resolve(strict=True) == Path(sys.executable).resolve(strict=True),
         "same explicitly configured physical interpreter")
    for name in required - {"config.json"}:
        need(config["fixed_inputs"][str(root / name)] == dict(**identity(materialized[name]), mode=0o644),
             "whole staged executable input is frozen by configuration")
    need(Path(config["output"]) != root and not Path(config["output"]).is_relative_to(root),
         "separate controller and result roots")
    root.mkdir(parents=True, exist_ok=False)
    for name in sorted(required):
        path = root / name
        with path.open("xb") as stream:
            stream.write(materialized[name])
            stream.flush()
            os.fsync(stream.fileno())
        path.chmod(0o644)
        need(path.read_bytes() == materialized[name] and stat.S_IMODE(path.stat().st_mode) == 0o644,
             "whole staged file readback")
    receipt = dict(schema="heptatorch.original35-a38-stage-readback.v1", package=identity(raw),
        root=str(root), inputs={name: dict(**identity(value), mode=0o644)
                               for name, value in materialized.items()},
        all_staged_bytes_read_back=True, native_or_reference_executed=False)
    (root / "stage-readback.json").write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(stage="COMPLETE_FROZEN_INPUTS_STAGED", root=str(root), package=identity(raw))), flush=True)
    os.execv(config["python"], [config["python"], "-I", "-S", "-B", str(root / "run.py"),
                               "--config", str(root / "config.json")])


if __name__ == "__main__":
    main()
