"""Frozen observer sources and full paired2448 admission; never execute native code."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
SOURCE = "7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853"
IMAGE = "631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de"
POPULATION = "2432c2cfb5eb687bf117220f2e58a067464c513447201a661ab1d1e37d9f11b1"

def need(condition, message):
    if not condition:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def save(path, value):
    with Path(path).open("xb") as stream:
        stream.write(json_bytes(value))

class Inputs:
    def __init__(self):
        self.records = {}
    def bind(self, path, expected=None):
        path = Path(path).absolute()
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary input: " + str(path))
        raw = path.read_bytes()
        after = path.stat()
        physical = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        need(physical(before) == physical(after), "unchanged complete physical read")
        row = dict(**identity(raw), mode=stat.S_IMODE(after.st_mode))
        need(expected is None or row["sha256"] == expected, "fixed SHA: " + str(path))
        need(str(path) not in self.records or self.records[str(path)] == row, "prior input changed: " + str(path))
        self.records[str(path)] = row
        return raw
    def recheck(self):
        for path, pin in list(self.records.items()):
            self.bind(path, pin["sha256"])

def module(path, name, inputs):
    raw = inputs.bind(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result

def bind_sources(repository, inputs):
    repository = Path(repository).resolve(strict=True)
    verifier = module(HERE / "unified_derivation.py", "unified_l9_sqrt51_whole_gate_inverse", inputs)
    source_proof = verifier.verify()
    for source_name, pin in source_proof["inputs"].items():
        inputs.bind(HERE / source_name, pin["sha256"])
    fixed = json.loads(inputs.bind(HERE / "fixed-inputs.json"))
    for relative, pin in fixed.items():
        need(identity(inputs.bind(repository / relative, pin["sha256"])) == pin,
             "whole original observer/custody/source: " + relative)
    for path in sorted(HERE.iterdir()):
        need(path.is_file() and not path.is_symlink(), "flat complete producer package")
        inputs.bind(path)
    for relative in ("compatibility/upstream-lock.json", "build/pytorch-install.json"):
        inputs.bind(repository / relative)
    inputs.bind(Path(sys.executable).resolve(strict=True))
    return fixed

def native_module(repository, inputs):
    bind_sources(repository, inputs)
    sys.path.insert(0, str(Path(repository).resolve(strict=True) / "tests"))
    from numeric_predicates import native
    for name, loaded in list(sys.modules.items()):
        if name.startswith(("numeric_predicates", "half_logical")) and getattr(loaded, "__file__", None):
            path = Path(loaded.__file__).resolve(strict=True)
            need(path.is_relative_to(Path(repository).resolve() / "tests"), "original observer modules only")
            inputs.bind(path)
    return native

def admit(repository, build_report, source_package, inputs):
    bind_sources(repository, inputs)
    path = HERE / "admission.py"
    reader = module(path, "f64_wide_exact2448_complete_admission", inputs)
    for name in ("basis-build-reader.py", "build-reader-edits.json"):
        inputs.bind(path.with_name(name))
    proof = reader.recheck(Path(build_report), Path(source_package))
    need(proof["status"] == "PASS_COMPLETE_UNIFIED_SQRT_L9_BUILD_RECORD_RECHECK"
         and proof["source_sha256"] == SOURCE and proof["native_sha256"] == IMAGE
         and proof["source_inverse_regenerated"] is True
         and proof["counts"] == dict(native_products=320, native_processes=104, coordinator_processes=4),
         "complete paired2448 products/processes/full2436 source inverse")
    for original, pin in proof["inputs"].items():
        need(identity(inputs.bind(original, pin["sha256"])) == {k: pin[k] for k in ("bytes", "sha256")},
             "every complete original build input")
    top = json.loads(inputs.bind(build_report))
    need(top["parent_mode"] == "provided_exact_source_only_2632", "exact admitted parent mode")
    build = Path(top["builds"]["native-first"]["path"]).resolve(strict=True)
    native = json.loads(inputs.bind(build / "build.json"))
    need(native["functions"] == 2662 and len(native["units"]) == 51
         and native["source_sha256"] == SOURCE and native["native_sha256"] == IMAGE,
         "same complete cold native2448 image")
    inputs.bind(build / "heptatorch", IMAGE)
    return build, proof

def census(directory, inputs):
    result = {}
    for path in sorted(Path(directory).rglob("*")):
        info = path.lstat()
        need(not stat.S_ISLNK(info.st_mode), "no evidence symlink")
        if stat.S_ISDIR(info.st_mode):
            continue
        need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "complete ordinary evidence file")
        result[str(path.relative_to(directory))] = dict(**identity(inputs.bind(path)), mode=stat.S_IMODE(info.st_mode))
    return result
