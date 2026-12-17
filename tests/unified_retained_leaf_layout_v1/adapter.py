"""Derive only image/custody wiring; keep the complete frozen8-case engine."""
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/unified_retained_unary_coexistence_v1"
PINS = {
    "run.py": "1ad1a23ec80f3c12b3a0ca5d404b748e67baf76820e071954a646f1dae69dd0f",
    "replay.py": "2991d08c3a83d887b1cf372ea5e489e4a4525ff06ff43530ab3d5ec0484f70ce",
    "engine.py": "7cecad677f6a5f2d82f1c7bd8ae00d8a00a0962ba20b7b753b30b6b38bb01df3",
    "support.py": "aa3aa708540ed69fc7ceeab3e4331995b3e48e87eae879b39d962ae724aefca8",
}


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def original_bytes(name):
    raw = (ORIGINAL / name).read_bytes()
    need(sha(raw) == PINS[name], "complete frozen retained8 producer: " + name)
    return raw


def engine():
    engine_raw, support_raw = original_bytes("engine.py"), original_bytes("support.py")
    result = load(ORIGINAL / "engine.py", "retained_layout_whole_original_eight_case_engine")
    current = load(HERE / "binding.py", "retained_layout_current_image_admission")
    support = result.support
    old_paths = support.source_paths
    support.binding = current
    def paths():
        own = [HERE / name for name in ("adapter.py", "binding.py", "run.py", "replay.py", "adapter-lock.json", "execution-lock.json")]
        return sorted(set(old_paths() + current.source_paths() + own))
    def bind(args):
        return current.bind(args.build_report, args.binary, current.SOURCE_SHA256,
                            args.parent_source, args.donor_parent_source,
                            args.base_build_report, args.common_build_report)
    support.source_paths, support.bind = paths, bind
    need((ORIGINAL / "engine.py").read_bytes() == engine_raw and (ORIGINAL / "support.py").read_bytes() == support_raw,
         "entire engine/reference/Owner/predicate source remains unchanged")
    return result


def derive(kind):
    need(kind in ("run", "replay"), "explicit whole native or pure gate")
    raw = original_bytes(kind + ".py")
    source = raw.decode()
    if kind == "run":
        old_loader = '''spec = importlib.util.spec_from_file_location("common2671_retained_coexistence_engine", HERE / "engine.py")
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)'''
        new_loader = "engine = _load_complete_original_engine()"
    else:
        old_loader = '''spec = importlib.util.spec_from_file_location("common2671_retained_coexistence_native_source", HERE / "run.py")
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)'''
        new_loader = "native = _load_complete_current_native()"
    edits = [(old_loader, new_loader),
             ('"donor-parent-source", "reference"', '"donor-parent-source", "base-build-report", "common-build-report", "reference"'),
             ("common2671", "common2699"), ("COMMON2671", "COMMON2699")]
    records = []
    for before, after in edits:
        count = source.count(before)
        need(count > 0 and after not in source, "exact complete image-only gate substitution")
        source = source.replace(before, after)
        records.append(dict(before=before, after=after, occurrences=count))
    inverse = source
    for row in reversed(records):
        need(inverse.count(row["after"]) == row["occurrences"], "whole gate inverse site")
        inverse = inverse.replace(row["after"], row["before"])
    need(inverse.encode() == raw, "every original native/pure source byte restored")
    return source, dict(schema="heptatorch.retained-leaf-layout.gate-derivation.v1", kind=kind,
        original_path=str(ORIGINAL / (kind + ".py")), original_sha256=sha(raw),
        derived_sha256=sha(source.encode()), edits=records, complete_original_source_inverse=True,
        complete_eight_case_engine_source_unchanged=True,
        all_actual_reference_and_retained_Owner_numeric_lifetime_rollback_EOF_predicates_unchanged=True,
        original_workspace_and_memory_limits_unchanged=True,
        only_explicit_image_and_ancestor_build_binding_changed=True)


def native():
    source, proof = derive("run")
    module = types.ModuleType("retained_layout_complete_current_native")
    module.__file__ = str(ORIGINAL / "run.py")
    module.__dict__.update(_load_complete_original_engine=engine)
    exec(compile(source, str(HERE / "derived-run.py"), "exec", dont_inherit=True, optimize=0), module.__dict__)
    module.DERIVATION = proof
    return module


def replay():
    source, proof = derive("replay")
    module = types.ModuleType("retained_layout_complete_current_pure")
    module.__file__ = str(ORIGINAL / "replay.py")
    module.__dict__.update(_load_complete_current_native=native)
    exec(compile(source, str(HERE / "derived-replay.py"), "exec", dont_inherit=True, optimize=0), module.__dict__)
    module.DERIVATION = proof
    return module
