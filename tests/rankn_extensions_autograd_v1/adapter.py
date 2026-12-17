"""Admit one integrated image while retaining the complete original graph gates.

Only the native build binding, producer census and replay import wiring change.
Every numerical, geometry, lifetime, rollback and raw transport definition is
retained byte for byte. The complete transformed files have checked inverses.
"""
import ast
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCES = {
    "chain_native": ("tests/rankn_strided_chained_autograd_native_v1/native.py", "eb466730c42ff4f3f3132885a598c26b98aa96b6d05478c8874acc9e5de4f3c3"),
    "chain_replay": ("tests/rankn_strided_chained_autograd_native_v1/replay.py", "607aad8cc9d7a81868825b40e2d3336f532627d54f3056d3dc93c441eca7949f"),
    "direct_native": ("tests/rankn_strided_autograd_v1/native.py", "d494b1907cd50f4967483ba84f0d7cb1edae8842df0cbf7d94c7420facb81157"),
    "direct_replay": ("tests/rankn_strided_autograd_v1/replay.py", "54f822097072b38b0f0c123b36f391f2784daebb5791cefd59a46a068fe678b7"),
    "target_native": ("tests/rankn_strided_autograd_fix_v1/targeted.py", "cc5cfcd91284b4acfc411d0a3194d9091bd79e1f636a5c115b46563f25f4aaf6"),
    "target_replay": ("tests/rankn_strided_autograd_fix_v1/targeted_replay.py", "561a9b8472677f23743a22c4d47d7e87dfbdcf931418cec2a952d80e73bce890"),
    "version": ("tests/rankn_strided_autograd_fix_v1/version.py", "d3335174ebcb4201571499136fc66586270b00f37ac42b5d033e106256fa72a4"),
}
POPULATIONS = ("chain1032", "direct2088", "layout112", "version60")
COUNTS = {
    "chain1032": dict(cases=1032, view_constructions=2316, backward_success=4128,
                      gradient_clear=1032, prefix_rollbacks=7476, stale_refusals=7476, actual_mismatches=0),
    "direct2088": dict(cases=2088, forward_success=2088, backward_success=8352,
                       gradient_clear=2088, prefix_rollbacks=12528, stale_refusals=10440, actual_mismatches=0),
    "layout112": dict(cases=112, forward_success=112, backward_success=448,
                      gradient_clear=112, prefix_rollbacks=672, stale_refusals=560, actual_mismatches=0),
    "version60": dict(cases=60, forward_success=60, backward_success=240,
                      gradient_clear=60, prefix_rollbacks=420, stale_refusals=300, actual_mismatches=0),
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(path.read_bytes() == raw, "complete adapter dependency unchanged during import")
    return module


admission = load(HERE / "admission.py", "integrated2431_complete_build_admission")


def producer_paths():
    paths = {ROOT / relative for relative, _ in SOURCES.values()}
    paths.update(HERE / name for name in ("adapter.py", "admission.py", "run.py", "replay.py"))
    paths.update(admission.source_paths())
    for relative, expected in SOURCES.values():
        need(sha((ROOT / relative).read_bytes()) == expected, "entire frozen original gate: " + relative)
    return sorted(paths)


def definitions(source):
    return {node.name: ast.get_source_segment(source, node)
            for node in ast.parse(source).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def derive(key, edits, injected=None, permitted_definitions=()):
    relative, expected = SOURCES[key]
    path = ROOT / relative
    raw = path.read_bytes()
    need(sha(raw) == expected, "complete pinned original module: " + relative)
    original = raw.decode()
    transformed = original
    for before, after in edits:
        need(before != after and transformed.count(before) == 1,
             "one exact forward adapter site: " + key)
        transformed = transformed.replace(before, after, 1)
    inverse = transformed
    for before, after in reversed(edits):
        need(inverse.count(after) == 1, "one exact inverse adapter site: " + key)
        inverse = inverse.replace(after, before, 1)
    need(inverse == original and path.read_bytes() == raw, "entire original module inverse: " + key)
    old, new = definitions(original), definitions(transformed)
    changed = {name for name in old if old[name] != new.get(name)}
    need(set(old) == set(new) and changed == set(permitted_definitions),
         "only declared build admission and producer definitions may change: " + key)
    unchanged = {name: sha(body.encode()) for name, body in old.items() if name not in changed}
    proof = dict(original=relative, original_sha256=expected, transformed_sha256=sha(transformed.encode()),
                 complete_original_inverse=True, changed_definitions=sorted(changed),
                 unchanged_complete_definitions=unchanged,
                 original_numerical_geometry_lifetime_rollback_predicates_unchanged=True,
                 original_files_modified=False)
    module = types.ModuleType("integrated2431_" + key)
    module.__file__ = str(path)
    module.__dict__.update(injected or {})
    exec(compile(transformed, str(path) + ":integrated2431", "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "complete original module unchanged after execution")
    module.DERIVATION = proof
    return module


def native_module(chain):
    key = "chain_native" if chain else "direct_native"
    path = ROOT / SOURCES[key][0]
    old_bind = definitions(path.read_text())["bind"]
    new_bind = """def bind(binary, build_report, source_sha256, native_sha256):
    return _integration_admission.bind(binary, build_report, source_sha256, native_sha256)"""
    return derive(key, [
        (old_bind, new_bind),
        ("    return sorted(paths)", "    return sorted(set(paths) | set(_integration_paths()))"),
    ], dict(_integration_admission=admission, _integration_paths=producer_paths),
       permitted_definitions=("bind", "producer_paths"))


def target_module(native):
    return derive("target_native", [
        ('native=load(HERE/"native.py","strided2398_target_native")', 'native=_integration_native'),
    ], dict(_integration_native=native))


def replay_module(key, native, target=None):
    if key == "target_replay":
        before = '''_spec=importlib.util.spec_from_file_location("strided2398_targeted_whole_gate",HERE/"targeted.py")
target=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(target)'''
        after = "target=_integration_target"
        injected = dict(_integration_target=target)
    else:
        name = "chain60016_native_predicates" if key == "chain_replay" else "strided60015_frozen_native_predicates"
        before = f'''spec = importlib.util.spec_from_file_location("{name}", HERE / "native.py")
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)'''
        after = "native = _integration_native"
        injected = dict(_integration_native=native)
    return derive(key, [(before, after)], injected)


def select(population, replay=False):
    need(population in POPULATIONS, "one exact original graph population")
    native = native_module(population == "chain1032")
    if population in ("chain1032", "direct2088"):
        module = replay_module("chain_replay" if population == "chain1032" else "direct_replay", native) if replay else native
        proofs = dict(native=native.DERIVATION)
    else:
        target = target_module(native)
        module = replay_module("target_replay", native, target) if replay else target
        proofs = dict(native=native.DERIVATION, targeted=target.DERIVATION)
    if replay:
        proofs["replay"] = module.DERIVATION
    return module, proofs


def arguments(args, replay=False):
    result = []
    for name in ("runtime", "build_report", "reference", "output", "source_sha256", "native_sha256"):
        result.extend(("--" + name.replace("_", "-"), str(getattr(args, name))))
    if args.population in ("layout112", "version60"):
        result.extend(("--population", args.population))
    if replay:
        result.extend(("--native", str(args.native)))
    return result
