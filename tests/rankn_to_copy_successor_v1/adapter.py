"""Change only one module-level binding import in the frozen complete copy gate."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_to_copy_v1/run.py"
ORIGINAL_SHA256 = "55538782c7ba1615279e4f3166cfe2fee7d640928692343ee902a7acf0b3498e"
LOCK_SHA256 = "b23aab328f48c606ee4c8de116eb4edad6bcd47a1cc1c81d990684b4f77c69ea"
OLD_IMPORT = b'binder = module(HERE / "binding.py", "to_copy_build_binding")'
NEW_IMPORT = b'binder = _copy_successor_binding'


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify_producers():
    raw_lock = (HERE / "inputs-lock.json").read_bytes()
    need(sha(raw_lock) == LOCK_SHA256, "complete original producer lock")
    lock = json.loads(raw_lock)
    for name, expected in lock["original_sources"].items():
        raw = (ROOT / name).read_bytes()
        need(len(raw) == expected["bytes"] and sha(raw) == expected["sha256"],
             "entire frozen original producer: " + name)
    return lock


def source_paths():
    lock = verify_producers()
    paths = {ROOT / name for name in lock["original_sources"]}
    paths.update(HERE / name for name in ("adapter.py", "binding.py", "run.py", "inputs-lock.json"))
    return sorted(paths)


def definitions(raw):
    source = raw.decode()
    return {node.name: ast.get_source_segment(source, node)
            for node in ast.parse(source).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def runner():
    verify_producers()
    raw = ORIGINAL.read_bytes()
    need(sha(raw) == ORIGINAL_SHA256 and raw.count(OLD_IMPORT) == 1 and NEW_IMPORT not in raw,
         "complete pinned runner and one exact binding import")
    transformed = raw.replace(OLD_IMPORT, NEW_IMPORT, 1)
    need(transformed.count(NEW_IMPORT) == 1
         and transformed.replace(NEW_IMPORT, OLD_IMPORT, 1) == raw,
         "complete original runner byte inverse")
    old, new = definitions(raw), definitions(transformed)
    need(old == new, "every original complete function definition unchanged, including main")
    proof = dict(original=str(ORIGINAL.relative_to(ROOT)), original_sha256=ORIGINAL_SHA256,
        transformed_sha256=sha(transformed), complete_original_inverse=True,
        changed_function_definitions=[], changed_module_assignments=["binder"],
        unchanged_complete_definitions={name: sha(body.encode()) for name, body in old.items()},
        original_numerical_geometry_ownership_lifetime_rollback_error_predicates_unchanged=True,
        original_files_modified=False, qualification_transferred=False)
    path = HERE / "binding.py"
    binding_raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location("to_copy_successor_complete_binding", path)
    binding = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(binding)
    need(path.read_bytes() == binding_raw, "complete new binding source unchanged during import")
    adapted = types.ModuleType("to_copy_successor_original_runner")
    adapted.__file__ = str(ORIGINAL)
    adapted.__dict__["_copy_successor_binding"] = binding.Binding(proof, source_paths(), verify_producers)
    exec(compile(transformed, str(ORIGINAL) + ":copy-successor", "exec", dont_inherit=True, optimize=0),
         adapted.__dict__)
    need(ORIGINAL.read_bytes() == raw, "complete original runner unchanged after load")
    verify_producers()
    adapted.DERIVATION = proof
    return adapted
