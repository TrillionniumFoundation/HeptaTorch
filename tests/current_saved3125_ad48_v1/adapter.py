"""Install the complete AD48 v2 observer with an explicit current3125 binding.

The original numerical model, engine, physical reference reader and resource
thresholds are imported through their complete frozen source inverses.
"""
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/typed_training_inplace_ad48_v1"
V2 = ROOT / "tests/typed_training_inplace_ad48_v2"
OWN = ("adapter.py", "binding_patch.py", "runtime_bridge.py", "bridge-contract.json",
       "run.py", "gate_stage.py", "check.py", "source-lock.json", "execution-lock.json")
_INSTALLED = None
_V2 = None
_PATCH = None
_BRIDGE = None


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path, expected=None):
    path = Path(path)
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode) and not path.is_symlink(), "ordinary complete candidate gate source")
    raw = path.read_bytes()
    last = path.lstat()
    need(all(getattr(first, key) == getattr(last, key) for key in
        ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns"))
        and len(raw) == first.st_size, "whole candidate source unchanged")
    need(expected is None or pin(raw) == expected, "complete frozen candidate source: " + str(path))
    return raw


def load_module(name, raw, path, extras=None):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    if extras:
        module.__dict__.update(extras)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def lock():
    value = json.loads(read(HERE / "source-lock.json"))
    need(value["schema"] == "heptatorch.current3125.ad48.complete-binding-source.v1",
         "independent current3125 binding source profile")
    return value


def fixed():
    spec = lock()
    for name, expected in spec["original_sources"].items():
        read(ROOT / name, expected)
    for name, expected in spec["candidate_sources"].items():
        read(HERE / name, expected)
    return spec


def execution():
    spec = fixed()
    value = json.loads(read(HERE / "execution-lock.json", spec["candidate_sources"]["execution-lock.json"]))
    need(value["schema"] == "heptatorch.current3125.ad48.actual-paired-execution.v1"
         and value["source"] == dict(bytes=10237090,
            sha256="16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5"),
         "one explicit current3125 source and future actual cold profile")
    return value


def source_paths():
    spec = fixed()
    return sorted({HERE / name for name in OWN}
        | {ROOT / name for name in spec["original_sources"]})


def runtime_contract(args):
    aggregate = getattr(args, "aggregate", None)
    need(aggregate is not None, "explicit actual composed source path; no legacy directory projection")
    return _BRIDGE.verify(aggregate)


def install():
    global _INSTALLED, _V2, _PATCH, _BRIDGE
    if _INSTALLED is not None:
        return _INSTALLED
    spec = fixed()
    derive = load_module("derive", read(OLD / "derive.py"), OLD / "derive.py")
    _PATCH = load_module("current3125_binding_patch", read(HERE / "binding_patch.py"), HERE / "binding_patch.py")
    _BRIDGE = load_module("current3125_runtime_bridge", read(HERE / "runtime_bridge.py"), HERE / "runtime_bridge.py")
    profile = execution()

    def prepare_binding(raw):
        complete, proof = derive.apply(raw, _PATCH.changes(raw),
            "complete original actual2990 binding to four whole current3125 inputs and paired cold products")
        return complete.encode(), proof

    def extra_paths(args):
        return _PATCH.source_paths(args, sys.modules["binding"], spec["complete_composition_producers"])

    def paired_readback(args, original, first):
        return _PATCH.paired_readback(args, original, first, sys.modules["binding"],
                                     profile, spec["complete_composition_producers"])

    original = read(V2 / "adapter.py")
    text = original.decode()
    start = text.index("def runtime_contract(args):")
    end = text.index("\ndef install():", start)
    old_runtime = text[start:end]
    new_runtime = '''def runtime_contract(args):
    return _CANDIDATE_RUNTIME_CONTRACT(args)

'''
    old_sources = '| {ROOT / name for name in originals} | {ROOT / owner["path"]})'
    new_sources = '| {ROOT / name for name in originals} | {ROOT / owner["path"]}\n                  | set(_CANDIDATE_SOURCE_PATHS()))'
    old_extra = 'dict(_SUCCESSOR_SOURCE_PATHS=source_paths, _SUCCESSOR_RUNTIME_CONTRACT=runtime_contract))'
    new_extra = '''dict(_SUCCESSOR_SOURCE_PATHS=source_paths, _SUCCESSOR_RUNTIME_CONTRACT=runtime_contract,
             _CANDIDATE_PROFILE=_CANDIDATE_PROFILE,
             _CANDIDATE_EXTRA_PATHS=_CANDIDATE_EXTRA_PATHS,
             _CANDIDATE_PAIRED_READBACK=_CANDIDATE_PAIRED_READBACK))'''
    edits = [
        (old_runtime, new_runtime, 1),
        (old_sources, new_sources, 1),
        ('raw = read(OLD / "binding.py")',
         'raw, candidate_binding_proof = _CANDIDATE_BINDING_SOURCE(read(OLD / "binding.py"))', 1),
        (old_extra, new_extra, 1),
        ('proofs=dict(binding=bind_proof, model=model_proof, engine=engine_proof)',
         'proofs=dict(binding=bind_proof, model=model_proof, engine=engine_proof, candidate_binding=candidate_binding_proof)', 1),
        ('path = HERE / name\n', 'path = _CANDIDATE_DIRECTORY / name\n', 1),
    ]
    complete, proof = derive.apply(original, edits,
        "complete original v2 adapter with candidate binding/source path callbacks only")
    _V2 = load_module("current3125_complete_v2_adapter", complete, V2 / "adapter.py",
        dict(_CANDIDATE_DIRECTORY=HERE, _CANDIDATE_RUNTIME_CONTRACT=runtime_contract,
             _CANDIDATE_SOURCE_PATHS=source_paths, _CANDIDATE_BINDING_SOURCE=prepare_binding,
             _CANDIDATE_PROFILE=profile, _CANDIDATE_EXTRA_PATHS=extra_paths,
             _CANDIDATE_PAIRED_READBACK=paired_readback))
    _INSTALLED = _V2.install()
    _INSTALLED["proofs"]["complete_v2_candidate_adapter"] = proof
    _INSTALLED["effective"]["complete_v2_candidate_adapter"] = complete
    return _INSTALLED


def driver(name):
    installed = install()
    original_driver = _V2.driver(name)
    complete, original_proof = original_driver.effective()
    derive = sys.modules["derive"]
    if name == "run.py":
        old = 'for name in ("binary","build-report","parent-source","build-repository","reference","output"):'
        new = 'for name in ("binary","build-report","parent-source","build-repository","saved-donor","seed-parent","base3112","aggregate","paired-report","reference","output"):'
        changes = [
            (old, new, 1),
            ('schema="heptatorch.typed2990.complete-original-ad48."',
             'schema="heptatorch.current3125.complete-original-ad48."', 1),
        ]
    else:
        need(name == "gate_stage.py", "only the original full native and resource entrypoints")
        changes = [
            ('"heptatorch.typed2990.original48-full-resource.v1"',
             '"heptatorch.current3125.original48-full-resource.v1"', 1),
            ('"heptatorch.typed2990.original48-full-gate-attempt.v1"',
             '"heptatorch.current3125.original48-full-gate-attempt.v1"', 1),
        ]
    current, proof = derive.apply(complete.encode(), changes,
        "whole original AD48 coordinator with explicit source-binding arguments and schema only")
    installed["proofs"]["original_" + name] = original_proof
    installed["proofs"]["candidate_" + name] = proof
    installed["effective"]["candidate_" + name] = current
    result = types.ModuleType("current3125_complete_driver_" + name.replace(".", "_"))
    result.effective = lambda: (current, proof)
    def main():
        module = load_module("current3125_original_complete_" + name.replace(".", "_"),
                             current, HERE / name)
        return module.main()
    result.main = main
    return result
