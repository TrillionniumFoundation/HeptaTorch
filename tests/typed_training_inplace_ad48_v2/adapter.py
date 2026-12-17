"""Install complete v1 modules with explicit whole-file model/lifecycle inverses."""
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/typed_training_inplace_ad48_v1"
OWN = ("adapter.py", "model_patch.py", "engine_patch.py", "run.py", "gate_stage.py",
       "check.py", "source-lock.json", "runtime-contract.json")
_INSTALLED = None

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path, expected=None):
    p = Path(path)
    first = p.lstat()
    need(stat.S_ISREG(first.st_mode) and not p.is_symlink(), "ordinary complete observer source")
    raw = p.read_bytes()
    last = p.lstat()
    need(all(getattr(first, k) == getattr(last, k) for k in
             ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "whole observer source remains unchanged")
    need(expected is None or pin(raw) == expected, "entire frozen original observer source " + str(p))
    return raw

def lock():
    value = json.loads(read(HERE / "source-lock.json"))
    need(value["schema"] == "heptatorch.typed2990.ad48.observer-successor.frozen-source.v2",
         "explicit independent observer source profile")
    return value

def fixed():
    spec = lock()
    for name, expected in spec["original_files"].items():
        read(OLD / name, expected)
    for name, expected in spec["successor_files"].items():
        read(HERE / name, expected)
    return spec

def load_module(name, raw, path, extras=None):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    if extras:
        module.__dict__.update(extras)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def source_paths():
    fixed()
    originals = json.loads(read(OLD / "source-lock.json"))["original_sources"]
    for name, expected in originals.items():
        read(ROOT / name, expected)
    runtime = json.loads(read(HERE / "runtime-contract.json"))
    owner = runtime["owner_driver"]
    read(ROOT / owner["path"], owner["identity"])
    return sorted({HERE / name for name in OWN}
                  | {OLD / name for name in lock()["original_files"]}
                  | {ROOT / name for name in originals} | {ROOT / owner["path"]})

def runtime_contract(args):
    spec = json.loads(read(HERE / "runtime-contract.json"))
    path = Path(args.build_report).parent.parent / "aggregate.hepta"
    raw = read(path, spec["aggregate"])
    bodies = {match.group(1).decode(): match.group(0) for match in re.finditer(
        rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", raw, re.M)}
    need(len(bodies) == 2990, "complete actual2990 function partition")
    result = {}
    for name, expected in spec["functions"].items():
        need(name in bodies and pin(bodies[name]) == expected, "entire source-bound lifecycle body " + name)
        result[name] = expected
    owner = read(ROOT / spec["owner_driver"]["path"], spec["owner_driver"]["identity"])
    return dict(schema=spec["schema"], aggregate=pin(raw), functions=result,
                owner_driver=pin(owner), numerical_qualification_transferred=False)

def install():
    global _INSTALLED
    if _INSTALLED is not None:
        return _INSTALLED
    spec = fixed()
    derive = load_module("derive", read(OLD / "derive.py"), OLD / "derive.py")
    model_patch = load_module("ad48_v2_model_patch", read(HERE / "model_patch.py"), HERE / "model_patch.py")
    engine_patch = load_module("ad48_v2_engine_patch", read(HERE / "engine_patch.py"), HERE / "engine_patch.py")
    append = '''_ORIGINAL_OBSERVER_SOURCE_PATHS = source_paths
def source_paths():
    return sorted(set(_ORIGINAL_OBSERVER_SOURCE_PATHS()) | set(_SUCCESSOR_SOURCE_PATHS()))

'''
    raw = read(OLD / "binding.py")
    bind_edits = [
        ('def capture_map():\n', append + 'def capture_map():\n', 1),
        ('    return value\n', '    value["complete_observer_source_contract"] = _SUCCESSOR_RUNTIME_CONTRACT(args)\n    return value\n', 1),
    ]
    bound, bind_proof = derive.apply(raw, bind_edits, "complete old actual2990 admission plus explicit observer source closure")
    binding = load_module("binding", bound, OLD / "binding.py",
        dict(_SUCCESSOR_SOURCE_PATHS=source_paths, _SUCCESSOR_RUNTIME_CONTRACT=runtime_contract))
    reference = load_module("reference", read(OLD / "reference.py"), OLD / "reference.py")
    model_text, model_proof = derive.apply(read(OLD / "model.py"), model_patch.changes(),
        "complete original84word/eight-table model plus source-derived F32 workspace lifecycle")
    model = load_module("model", model_text, HERE / "effective-model.py")
    engine_text, engine_proof = derive.apply(read(OLD / "engine.py"), engine_patch.changes(),
        "complete original48 engine with actual Owner commit and visited-cache lifecycle")
    engine = load_module("engine", engine_text, HERE / "effective-engine.py")
    _INSTALLED = dict(binding=binding, reference=reference, model=model, engine=engine,
        proofs=dict(binding=bind_proof, model=model_proof, engine=engine_proof),
        effective=dict(binding=bound, model=model_text, engine=engine_text))
    return _INSTALLED

def driver(name):
    installed = install()
    path = HERE / name
    raw = read(OLD / name)
    extras = {}
    if name == "gate_stage.py":
        derive = sys.modules["derive"]
        raw, proof = derive.apply(raw, [
            ('binding.read(HERE / "source-lock.json")',
             'binding.read(_COMPLETE_ORIGINAL_GATE_DIRECTORY / "source-lock.json")', 1),
        ], "complete original resource driver reads its original frozen lock")
        installed["proofs"]["resource_driver_path"] = proof
        installed["effective"]["resource_driver"] = raw
        extras["_COMPLETE_ORIGINAL_GATE_DIRECTORY"] = OLD
    return load_module("ad48_v2_complete_original_" + name.replace(".", "_"), raw, path, extras)
