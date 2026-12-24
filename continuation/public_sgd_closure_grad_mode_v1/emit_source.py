"""Emit complete stopped SOURCE files with the original fixed 2 MiB emitter."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

P = Path(__file__).absolute().parent
ap = argparse.ArgumentParser(allow_abbrev=False)
ap.add_argument("--scope", required=True, type=Path)
a = ap.parse_args()
scope = a.scope.absolute()
assert scope.resolve(strict=True) == scope and not any(p.is_symlink() for p in (scope, *scope.parents))
path = P / "helpers/emit_complete_outputs.py"
raw = path.read_bytes()
assert len(raw) == 16093 and hashlib.sha256(raw).hexdigest() == "337c3e7d3a3abf478b73aef1b91417fa8d243474f0e5489a9439eaa9f48c2e72"
spec = importlib.util.spec_from_file_location("sgd_closure_original_emitter", path)
emitter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(emitter)
roles = (("sgd-closure-source", "controls/source-report.json"),
         ("sgd-closure-source-stdout", "source.stdout"),
         ("sgd-closure-source-stderr", "source.stderr"),
         ("sgd-closure-source-exit", "source.exit"))
receipt = emitter.emit_complete_or_index(scope, roles, sys.stdout.buffer)
assert receipt["console_bytes_limit"] == 2 * 1024 * 1024
emitter.save(scope / "emission-index.json",
             (json.dumps(receipt, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())
