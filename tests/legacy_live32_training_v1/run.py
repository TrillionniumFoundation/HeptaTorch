#!/usr/bin/env python3
"""Replay every original Live32 frame and full Owner on the fixed 2269 image."""
import ast
import hashlib
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/legacy_live32_successor_v1"
PINS = {
    "run.py": "f8e28f203524f1951e8f0c3b4520a9f7d7a1957579e65bb753afdcfdb9349e20",
    "readers.py": "8d3e9a102d04cf7b9cb313fe1b8fe022e3337af8d54fac79a99e91464888ee4c",
    "archive.py": "db586935dedcdc513e6f104321ede8373d22bd63dbddc3c3de31ac736da8f3dd",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path, expected=None):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link source")
    raw = path.read_bytes()
    signature = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(signature(before) == signature(path.lstat()) and len(raw) == before.st_size,
         "complete stable source")
    if expected is not None:
        need(identity(raw)["sha256"] == expected, "whole original source: " + str(path))
    return raw


def declarations(raw):
    text = raw.decode()
    return {node.name: ast.get_source_segment(text, node) for node in ast.parse(text).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def derive(raw, edits, allowed):
    current, rows = raw, []
    for label, before, after, count in edits:
        a, b = before.encode(), after.encode()
        need(a != b and current.count(a) == count, "exact source edit: " + label)
        current = current.replace(a, b)
        rows.append(dict(label=label, before=before, after=after, count=count))
    inverse = current
    for row in reversed(rows):
        a, b = row["before"].encode(), row["after"].encode()
        need(inverse.count(b) == row["count"], "exact source inverse: " + row["label"])
        inverse = inverse.replace(b, a)
    need(inverse == raw, "entire original source inverse")
    old, new = declarations(raw), declarations(current)
    changed = {name for name in old if old[name] != new.get(name)}
    need(old.keys() == new.keys() and changed == set(allowed),
         "only explicit complete declarations changed: " + repr(changed))
    return current, dict(original=identity(raw), executed=identity(current),
        whole_file_inverse_exact=True, edits=rows, changed_declarations=sorted(changed),
        unchanged_declarations={name: identity(text.encode()) for name, text in old.items() if name not in changed})


def module(path, raw, name, extra=None):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    if extra:
        value.__dict__.update(extra)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def prepare():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use unoptimized python -I -S -B")
    inputs = {}
    def bind(path, expected=None):
        raw = read(path, expected)
        inputs[str(path.absolute())] = identity(raw)
        return raw
    bind(Path(__file__).resolve())
    binding_raw = bind(HERE / "binding.py")
    archive_raw = bind(ORIGINAL / "archive.py", PINS["archive.py"])
    module(ORIGINAL / "archive.py", archive_raw, "archive")
    binding = module(HERE / "binding.py", binding_raw, "live32_training_binding")
    readers_raw = bind(ORIGINAL / "readers.py", PINS["readers.py"])
    readers, readers_proof = derive(readers_raw, [
        ("owner function-count/profile/file labels only", "2154", "2269", 5)
    ], ("derive_owner",))
    module(ORIGINAL / "readers.py", readers, "readers")
    original = bind(ORIGINAL / "run.py", PINS["run.py"])
    previous = declarations(original)["bind_current"]
    replacement = ("def bind_current(inputs,binding,build):\n"
                   "    return TRAINING_BINDING.bind_current(ROOT,inputs,build)")
    edits = [
        ("explicit complete 2269 cold binding", previous, replacement, 1),
        ("actual command description",
         '"""Fresh2154 Live32 replay against whole recorded Torch-compared2019 captures."""',
         '"""Fresh2269 Live32 replay against whole recorded Torch-compared2019 captures."""', 1),
        ("actual new executed Owner source path", 'output/"executed-owner2154.py"',
         'output/"executed-owner2269.py"', 1),
        ("actual new report schema",
         "heptatorch.live32.successor2154-complete-historical-replay.v1",
         "heptatorch.live32.training2269-complete-historical-replay.v1", 1),
        ("actual new success label", "PASS_FRESH_NATIVE2154_FULL_LIVE32_HISTORICAL_GOLDEN",
         "PASS_FRESH_NATIVE2269_FULL_LIVE32_HISTORICAL_GOLDEN", 1),
        ("actual complete cold artifact count message",
         "entire123 current build artifacts and complete tools unchanged",
         "entire129 current build artifacts and complete tools unchanged", 1),
        ("whole fixed historical command-family census",
         '        report["historical_report"]=archive.identity(original_raw)\n',
         '        report["historical_report"]=archive.identity(original_raw)\n'
         '        report["family_zero_request_scan"]=TRAINING_BINDING.check_requests(history,old)\n', 1),
    ]
    executed, runner_proof = derive(original, edits, ("bind_current", "main"))
    proof = dict(schema="heptatorch.live32.training2269.source-inverses.v1",
        runner=runner_proof, readers=readers_proof, source_sha256=binding.SOURCE,
        native_sha256=binding.IMAGE, functions=2269, units=41,
        original_complete_native_transport_and_replay_child_unchanged=True,
        original_current_observation_whole_raw_and_decoded_comparisons_unchanged=True,
        historical_frame_and_owner_readback_functions_unchanged=True,
        owner_family_bytes_not_masked=True, new_native_executed_by_derivation=False,
        historical_Torch_reference_reexecuted=False,
        historical_native_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    need("--output" in sys.argv, "fresh explicit output required")
    output = Path(sys.argv[sys.argv.index("--output") + 1]).absolute()
    binding.configure(output, {"executed-run2269.py": executed, "executed-readers2269.py": readers},
                      proof, inputs)
    return module(ORIGINAL / "run.py", executed, "live32_training_original_runner",
                  {"TRAINING_BINDING": binding})


def main():
    return prepare().main()


if __name__ == "__main__":
    raise SystemExit(main())
