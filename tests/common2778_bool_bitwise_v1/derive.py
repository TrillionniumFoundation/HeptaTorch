"""Whole-source adapters for the frozen465 gate on the actual common2778 image."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/rankn_bool_bitwise_v1"
COORDINATOR_SHA = "c8577cd1dfdc43cfffaa7061d2780f27ac52d440"
REPLAY_SHA = "23b7fb76ff54de8077b9819ad42453c9af08c684"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def fixed(path, git_sha):
    raw = path.read_bytes()
    need(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == git_sha,
         "complete frozen original Git object: " + str(path))
    return raw


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def edited(raw, edits, label):
    text = raw.decode()
    for before, after, count in edits:
        need(text.count(before) == count and after not in text, "exact original forward site: " + label)
        text = text.replace(before, after)
    inverse = text
    for before, after, count in reversed(edits):
        need(inverse.count(after) == count, "complete inverse cardinality: " + label)
        inverse = inverse.replace(after, before)
    need(inverse.encode() == raw, "complete original source restored: " + label)
    compile(text, label, "exec", dont_inherit=True, optimize=0)
    return text.encode(), dict(original_sha256=sha(raw), effective_sha256=sha(text.encode()),
        complete_original_file_inverse=True, original_numerical_reference_Owner_and_resource_predicates_unchanged=True,
        edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])


def coordinator():
    fixed(OLD / "coordinator.py", COORDINATOR_SHA)
    original = module(OLD / "coordinator.py", "common2778_complete_original465_coordinator")
    raw, prior = original.derive()
    flags = '("binary", "build-report", "parent-source", "reference", "output", "parent-build-report", "base-build-report", "common-build-report", "donor-parent-source")'
    widened = '("binary", "build-report", "parent-source", "reference", "output", "parent-build-report", "base-build-report", "common-build-report", "donor-parent-source", "seed-parent-source", "seed-parent-build-report", "ancestor-source", "ancestor-build-report", "layout-build-report", "previous-build-report")'
    edits = [
        ('binder = module(HERE / "binding.py", "minmax_full_binding")',
         'binder = module(ROOT / "tests/common2778_bool_bitwise_v1/binding.py", "common2778_complete465_binding")', 1),
        (flags, widened, 1),
        ('binder.configure({name: getattr(args, name) for name in ("parent_build_report", "base_build_report", "common_build_report", "donor_parent_source")})',
         'binder.configure(args)', 1),
        ('    names |= {str(path.relative_to(ROOT)) for path in binder.source_paths()}\n    sources = {name: s.sha((ROOT / name).read_bytes()) for name in sorted(names)}',
         '    source_paths = binder.capture_paths(names)\n    names = set(source_paths)\n    sources = {name: s.sha(source_paths[name].read_bytes()) for name in sorted(names)}', 1),
        ('        raw = (ROOT / name).read_bytes()',
         '        raw = source_paths[name].read_bytes()', 1),
        ('dict(build=bound, sources=sources,',
         'dict(build=bound, sources=sources, source_paths={name: str(path) for name, path in source_paths.items()},\n        complete_original465_adapter=DERIVATION,', 1),
        ('{name: s.sha((ROOT / name).read_bytes()) for name in sources}',
         '{name: s.sha(source_paths[name].read_bytes()) for name in sources}', 1),
        ('sessions=sessions, build=bound, owner_cas=cas.report(),',
         'sessions=sessions, build=bound, complete_original465_adapter=DERIVATION,\n            source_paths={name: str(path) for name, path in source_paths.items()}, owner_cas=cas.report(),', 1),
    ]
    body, proof = edited(raw, edits, "complete_original465_coordinator_cross_root")
    proof["complete_original_minmax_coordinator_inverse"] = prior
    return body, proof


def pure():
    raw = fixed(OLD / "replay.py", REPLAY_SHA)
    edits = [
        ('"parent-build-report", "base-build-report", "common-build-report", "donor-parent-source")',
         '"parent-build-report", "base-build-report", "common-build-report", "donor-parent-source",\n                 "seed-parent-source", "seed-parent-build-report", "ancestor-source", "ancestor-build-report",\n                 "layout-build-report", "previous-build-report")', 1),
        ('gate = load(HERE / "run.py", "bool_bitwise_entire_numerical_gate_for_pure_replay")',
         'gate = load(ROOT / "tests/common2778_bool_bitwise_v1/run.py", "common2778_entire_numerical_gate_for_pure_replay")', 1),
        ('binder.configure({name: getattr(a, name) for name in ("parent_build_report", "base_build_report", "common_build_report", "donor_parent_source")})',
         'binder.configure(a)', 1),
        ('    for name, expected in inputs["sources"].items():\n        need(sha(pure.read(ROOT / name)) == sha(pure.read(a.native / "producer" / name)) == expected,',
         '    source_paths = binder.validate_capture(inputs["source_paths"])\n    need(inputs["complete_original465_adapter"] == report["complete_original465_adapter"] == gate.DERIVATION,\n         "whole native coordinator derivation, not projected metadata")\n    need(report["source_paths"] == inputs["source_paths"], "same complete physical producer map")\n    for name, expected in inputs["sources"].items():\n        need(sha(pure.read(source_paths[name])) == sha(pure.read(a.native / "producer" / name)) == expected,', 1),
        ('    expected_source_paths = set(inputs["sources"]) | {str(path.relative_to(ROOT)) for path in binder.source_paths()}',
         '    expected_source_paths = set(inputs["sources"]) | set(source_paths)', 1),
        ('{name: sha(pure.read(ROOT / name)) for name in sorted(expected_source_paths)}',
         '{name: sha(pure.read(source_paths[name])) for name in sorted(expected_source_paths)}', 1),
        ('{name: sha(pure.read(ROOT / name)) for name in source_before}',
         '{name: sha(pure.read(source_paths[name])) for name in source_before}', 1),
        ('source_files=source_before, coordinator_derivation=gate.DERIVATION,',
         'source_files=source_before, source_paths={name: str(path) for name, path in source_paths.items()},\n        coordinator_derivation=gate.DERIVATION, complete_original465_pure_adapter=DERIVATION,', 1),
    ]
    return edited(raw, edits, "complete_original465_pure_cross_root")


def load_native():
    body, proof = coordinator()
    value = types.ModuleType("common2778_complete_original465_native")
    value.__file__ = str(OLD / "run.py")
    value.DERIVATION = proof
    exec(compile(body, str(OLD / "run.py") + ":common2778", "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def execute_pure(namespace):
    body, proof = pure()
    namespace.update(__file__=str(OLD / "replay.py"), DERIVATION=proof)
    exec(compile(body, str(OLD / "replay.py") + ":common2778", "exec", dont_inherit=True, optimize=0), namespace)
