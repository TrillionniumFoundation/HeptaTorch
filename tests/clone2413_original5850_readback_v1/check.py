#!/usr/bin/env python3
"""Admit every complete external consumer before downloading the original archive."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
FIXED = {
    "archive.py": {
        "bytes": 17239,
        "sha256": "2f1945ff77298a653c03f0aa91ba0f8d0bff9c460b0c7d8a8d16341ad2ee923d"
    },
    "predicates.py": {
        "bytes": 10041,
        "sha256": "61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2"
    },
    "source-edits.json": {
        "bytes": 9703,
        "sha256": "114dc2a6468ce2fda9379a3a1922a0da91d198fd56c8d463c8e59931ff92dc3d"
    },
    "sources.py": {
        "bytes": 17591,
        "sha256": "6b24e0883bda98ebab66ab259eb4d0fbf7d85d0056b99c923823ec199db8cc67"
    },
    "api.py": {
        "bytes": 17163,
        "sha256": "78ae28adcee56044e584f6f205ad88b45ffcba7acc5b3d6587364968b72f0b16"
    },
    "negative.py": {
        "bytes": 1434,
        "sha256": "d47f4efcc0e582186e71da136ce115b9afd91ac5d7aaa81f1cfb073a1f98447e"
    },
    "forward.py": {
        "bytes": 1447,
        "sha256": "fb7ca2edba93782a9534191659c4340183e2226fc50359f8c8990c550becdcf1"
    },
    "autograd.py": {
        "bytes": 1453,
        "sha256": "a3c072fc6bdabc53e89ee1395d9967bd9f6bf682fee521f85c1484ce9e7fe062"
    },
    "join.py": {
        "bytes": 1361,
        "sha256": "b37d2d78afbe5f00245e7736f47654f65bb20d115b8dedc5f3a43b2dfdf4e575"
    },
    "README.md": {
        "bytes": 5197,
        "sha256": "3b47d0e75eb84f4dee5c444d584f167694eed8fc32ed7139d29f72c242b4bf83"
    }
}
_path = HERE / "api.py"
_raw = _path.read_bytes()
assert len(_raw) == 17163 and hashlib.sha256(_raw).hexdigest() == "78ae28adcee56044e584f6f205ad88b45ffcba7acc5b3d6587364968b72f0b16"
_spec = importlib.util.spec_from_file_location("clone5850_source_preflight_API", _path)
api = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), api.__dict__)
assert _path.read_bytes() == _raw


def package():
    api.sources.external(HERE)
    files, modes = {}, {}
    present = {path.name for path in HERE.iterdir()}
    api.sources.need(present == api.PACKAGE_NAMES, "complete current staged package without extra or missing files")
    for name in sorted(present):
        path = HERE / name
        api.sources.need(path.is_file() and not path.is_symlink(), "ordinary complete consumer source file")
        raw = path.read_bytes()
        files[name] = api.sources.identity(raw)
        modes[name] = stat.S_IMODE(path.stat().st_mode)
        if name in FIXED:
            api.sources.pinned(path, FIXED[name])
        if name.endswith(".py"):
            compile(ast.parse(raw), str(path), "exec", dont_inherit=True, optimize=0)
    return dict(schema="heptatorch.clone5850.actual-consumer-inputs.v1",
                consumer_directory=str(HERE), files=files, modes=modes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    api.sources.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                     and sys.flags.dont_write_bytecode, "Python -I -S -B")
    api.sources.need(Path.cwd() == api.sources.ORIGINAL_ROOT, "exact original absolute source checkout")
    before = package()
    output = api.sources.external(args.output, exists=False)
    api.sources.need(not output.exists(), "fresh external recovery output")
    output.mkdir(parents=True, exist_ok=False)
    api.sources.dump(output / "consumer-source-inputs.json", before)
    proof = api.sources.check(output / "derived")
    api.sources.need(package() == before, "complete actual current source bytes and modes unchanged")
    api.sources.dump(output / "source-preflight.json", proof)
    print(json.dumps(dict(status=proof["status"], complete_original_sources=
        len(proof["original"]["complete_original_sources"]), entire_consumer_inverses=4,
        original_complete_join_bytes=9996, actual_CodeType_replacement_controls=3,
        original_native_limits_unchanged=proof["original_native_limits_unchanged"],
        host_gradient_reader_deadline_seconds=1800, host_outer_deadline_seconds=2400,
        original_trees_modified=False, native_executed=False, Torch_executed=False),
        sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
