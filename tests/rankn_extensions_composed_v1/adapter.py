"""Replace only each frozen runner's module-level build-binding assignment."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCK_SHA256 = "8ffe724df86b654447bae6e49c4ef48321999f6ca86d08fc642349f8d54caa88"
BINDINGS = {
    "arg": b'binder = module(HERE / "binding.py", "arg_native_binding")',
    "logical": b'binder = module(HERE / "binding.py", "logical_native_binding")',
    "copy": b'binder = module(HERE / "binding.py", "to_copy_build_binding")',
}
SELECTED = b"binder = _composed_extension_binding"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify_inputs():
    raw = (HERE / "inputs-lock.json").read_bytes()
    need(sha(raw) == LOCK_SHA256, "complete frozen extension source lock")
    lock = json.loads(raw)
    for name, expected in lock["original_sources"].items():
        value = (ROOT / name).read_bytes()
        need(len(value) == expected["bytes"] and sha(value) == expected["sha256"],
             "complete unchanged original extension source: " + name)
    return lock


def source_paths():
    paths = {ROOT / name for name in verify_inputs()["original_sources"]}
    paths.update(HERE / name for name in ("adapter.py", "binding.py", "run.py", "check_bindings.py", "inputs-lock.json"))
    return sorted(paths)


def definitions(raw):
    source = raw.decode()
    return {node.name: ast.get_source_segment(source, node)
            for node in ast.parse(source).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def runner(suite, source_admission=None):
    lock = verify_inputs()
    need(suite in BINDINGS, "one exact frozen extension suite")
    entry = lock["suites"][suite]
    path = ROOT / entry["original_runner"]
    raw = path.read_bytes()
    before = BINDINGS[suite]
    need(raw.count(before) == 1 and SELECTED not in raw,
         "one exact module-level original binding assignment")
    adapted = raw.replace(before, SELECTED, 1)
    need(adapted.count(SELECTED) == 1 and adapted.replace(SELECTED, before, 1) == raw,
         "complete original runner byte inverse")
    old, new = definitions(raw), definitions(adapted)
    need(old == new and {name:sha(body.encode()) for name, body in old.items()}
         == entry["complete_runner_definitions"],
         "every original complete function remains byte-identical, including main")
    proof = dict(schema="heptatorch.rankn-extensions-composed.runner.v1", suite=suite,
        original=entry["original_runner"], original_sha256=sha(raw), adapted_sha256=sha(adapted),
        complete_original_inverse=True, changed_function_definitions=[],
        changed_module_assignments=["binder"], unchanged_complete_definitions=entry["complete_runner_definitions"],
        original_numerical_owner_identity_lifetime_rollback_resource_error_predicates_unchanged=True,
        original_reference_predicates_unchanged=True, original_files_modified=False,
        qualification_transferred=False)
    binder_path = HERE / "binding.py"
    binder_raw = binder_path.read_bytes()
    spec = importlib.util.spec_from_file_location("composed2506_" + suite + "_binding", binder_path)
    binder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(binder)
    need(binder_path.read_bytes() == binder_raw, "new binding source remains unchanged during import")
    result = types.ModuleType("composed2506_original_" + suite + "_runner")
    result.__file__ = str(path)
    result.__dict__["_composed_extension_binding"] = binder.Binding(
        suite, None if source_admission is None else Path(source_admission).resolve(strict=True),
        proof, source_paths, verify_inputs)
    exec(compile(adapted, str(path) + ":composed2506", "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(path.read_bytes() == raw, "entire frozen runner unchanged after adaptation")
    verify_inputs()
    result.DERIVATION = proof
    return result
