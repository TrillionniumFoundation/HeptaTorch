"""Produce two explicitly cached parser sources without running a reader."""
import argparse
import hashlib
import json
import os
import stat
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = {"cache.py", "derive.py", "source.py", "controls.py", "README.md",
         "basis/join3470.py", "basis/guard_relations.py"}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")

def need(ok, message):
    if not ok:
        raise AssertionError("fixed parser cache source: " + message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def identity(path):
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical ordinary input path")
    value = path.lstat()
    need(stat.S_ISREG(value.st_mode) and value.st_nlink == 1, "ordinary independent file")
    return {name: getattr(value, name) for name in FIELDS}

def read(path, expected=None):
    before = identity(path)
    need(stat.S_IMODE(before["st_mode"]) == 0o644, "exact source/evidence file mode")
    with path.open("rb") as stream:
        need({name: getattr(os.fstat(stream.fileno()), name) for name in FIELDS} == before,
             "opened input identity")
        raw = stream.read()
        need({name: getattr(os.fstat(stream.fileno()), name) for name in FIELDS} == before,
             "entire opened input unchanged")
    need(identity(path) == before and len(raw) == before["st_size"], "complete stable file")
    if expected is not None:
        need(pin(raw) == {name: expected[name] for name in ("bytes", "sha256")}, "complete fixed input")
    return raw, dict(path=str(path), **pin(raw), mode=0o644, physical_identity=before)

def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "no duplicate JSON keys")
            result[key] = value
        return result
    def constant(value):
        raise AssertionError("non-finite JSON: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)

def save(path, value):
    raw = value if type(value) is bytes else (json.dumps(value, sort_keys=True, indent=2,
                                                        allow_nan=False) + "\n").encode()
    need(not path.exists() and not path.is_symlink(), "fresh evidence output")
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o644)
    observed, row = read(path, pin(raw))
    need(observed == raw, "complete output readback")
    return row

def load(raw, path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def bootstrap(expected):
    raw, first = read(HERE / "inputs.json")
    need(pin(raw)["sha256"] == expected, "caller-fixed complete package lock")
    lock = parse(raw)
    need(lock["schema"] == "heptatorch.noalias3485.pure-parser-cache-inputs.v1"
         and set(lock["files"]) == FILES, "complete separate source-only package")
    payload, rows = {}, {"inputs.json": first}
    for name, want in lock["files"].items():
        need(want["mode"] == "100644", "fixed original Git file mode")
        payload[name], rows[name] = read(HERE / name, want)
    return payload, rows

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--expected-inputs-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:3] == (3, 12, 16),
         "exact isolated CPython 3.12.16 with assertions")
    payload, before = bootstrap(args.expected_inputs_sha256)
    need(args.output.is_absolute() and args.output.parent.resolve(strict=True) == args.output.parent
         and not args.output.exists() and not args.output.is_symlink()
         and not args.output.is_relative_to(HERE), "fresh output outside fixed source package")
    D = load(payload["derive.py"], HERE / "derive.py", "_fixed_parser_cache_source_derivation")
    args.output.mkdir(mode=0o755)
    proofs, outputs = {}, {}
    for role, basis in D.BASES.items():
        original = payload["basis/" + basis["filename"]]
        candidate, proofs[role] = D.derive(original, role)
        need(D.inverse(candidate, original, role)[0] == original, "whole fixed original inverse")
        outputs[role] = save(args.output / basis["filename"], candidate)
    _, after = bootstrap(args.expected_inputs_sha256)
    need(before == after, "complete package bytes/modes/physical identity unchanged")
    report = dict(
        schema="heptatorch.noalias3485.pure-parser-cache-source-result.v1",
        status="PASS_TWO_FIXED_PURE_PARSER_SOURCE_DERIVATIONS_ONLY",
        inputs_before=before, inputs_after=after, derivations=proofs, outputs=outputs,
        parser_functions_executed=False, full_reader_executed=False,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        performance_qualified=False, runtime_qualified=False)
    save(args.output / "report.json", report)
    print(json.dumps(dict(status=report["status"], output=str(args.output)), sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
