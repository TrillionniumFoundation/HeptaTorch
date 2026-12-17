"""Full exact2699 image delegation and complete source/input custody for the new scope."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503"
NATIVE = "021c12e443ff88a63fcd1e683ededc72d94353053539ffc48dc280d4d33a92a5"
DELEGATE = ROOT / "tests/unified_retained_leaf_layout_v1/binding.py"
DELEGATE_SHA = "5a8e08d596b6ced75d3d4f8c0416f6ea2980bd4586c7e0aa99514811467e1faf"
OWN = ("cases.py", "binding.py", "transport.py", "model.py", "legacy.py", "engine.py",
       "reference.py", "collect_reference.py", "reference_read.py", "run.py", "check.py",
       "source-lock.json", "inputs-lock.json")

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "complete ordinary file: " + str(path))
    count, digest = 0, hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block); count += len(block)
    after = path.lstat()
    keys = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before,k) == getattr(after,k) for k in keys) and count == before.st_size,
         "whole physical input unchanged during read: " + str(path))
    return dict(bytes=count, sha256=digest.hexdigest(), mode=stat.S_IMODE(after.st_mode))

def bytes_identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with Path(path).open("xb") as stream:
        stream.write(raw)

def load(path, name):
    path = Path(path)
    before = identity(path)
    raw = path.read_bytes()
    need(bytes_identity(raw) == {k:before[k] for k in ("bytes","sha256")}
         and identity(path) == before, "complete actual Python source")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

class Inputs:
    def __init__(self):
        self.records = {}
    def bind(self, path, expected=None):
        path = Path(path).absolute()
        actual = identity(path)
        need(expected is None or actual["sha256"] == expected, "complete pinned file: " + str(path))
        need(str(path) not in self.records or self.records[str(path)] == actual, "earlier input changed: " + str(path))
        raw = path.read_bytes()
        need(bytes_identity(raw) == {k:actual[k] for k in ("bytes","sha256")} and identity(path) == actual,
             "entire file and physical identity remain exact")
        self.records[str(path)] = actual
        return raw
    def recheck(self):
        for path, old in list(self.records.items()):
            need(identity(path) == old, "all complete original inputs unchanged after execution: " + path)

def delegate():
    need(identity(DELEGATE)["sha256"] == DELEGATE_SHA, "entire original2699 build admission")
    return load(DELEGATE, "f64_factory_full_common2699_build_admission")

def source_paths():
    lock = json.loads((HERE / "source-lock.json").read_bytes())
    dependencies = []
    for relative, expected in lock["fixed_sources"].items():
        path = ROOT / relative
        actual = identity(path)
        need({k:actual[k] for k in ("bytes","sha256")} == expected, "whole frozen dependency: " + relative)
        dependencies.append(path)
    return sorted(set([HERE / name for name in OWN] + dependencies + delegate().source_paths()))

def bind(args):
    original = delegate()
    proof = original.bind(args.build_report, args.binary, SOURCE, args.parent_source,
                          args.donor_parent_source, args.base_build_report, args.common_build_report)
    need(proof["source_sha256"] == SOURCE and proof["native_sha256"] == NATIVE,
         "exact same observed2699 source and native image")
    runtime = Path(args.build_report).resolve().parent.parent / "aggregate.hepta"
    proof["explicit_f64_factory_model_source_contract"] = model_source_contract(runtime)
    return proof

def model_source_contract(path):
    lock = json.loads((HERE / "source-lock.json").read_bytes())
    before = identity(path)
    raw = Path(path).read_bytes()
    need(bytes_identity(raw) == lock["actual_common2699_source"]
         and raw and identity(path) == before, "entire actual2699 HIA source for the new complete owner contract")
    functions = {m.group(1): m.group(0).encode() for m in re.finditer(
        r'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?(?=^fn |\Z)', raw.decode(), re.M | re.S)}
    need(len(functions) == 2699, "complete fixed HIA function census")
    selected = {name: bytes_identity(functions[name])
                for name in lock["complete_HIA_model_function_pins"]}
    need(selected == lock["complete_HIA_model_function_pins"],
         "all complete constructor, private-gradient, GC and public-generation function bodies")
    return dict(actual_source=before, functions=selected,
                private_gradient_real_Tensor_rows_preserved=True,
                all84_descriptor_words_and_all8_live_tables_required=True,
                native_executed_by_source_contract=False)

def census(directory, inputs):
    rows = {}
    for path in sorted(Path(directory).rglob("*")):
        info = path.lstat()
        need(not stat.S_ISLNK(info.st_mode), "no physical evidence symlink")
        if stat.S_ISDIR(info.st_mode):
            continue
        need(stat.S_ISREG(info.st_mode), "ordinary complete evidence file")
        inputs.bind(path)
        rows[str(path.relative_to(directory))] = inputs.records[str(path.absolute())]
    return rows
