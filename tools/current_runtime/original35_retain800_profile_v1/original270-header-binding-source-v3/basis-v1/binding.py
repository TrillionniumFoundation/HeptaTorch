"""Whole-file inverse and execution binding for the original270 header gate."""
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(ok, message):
    if not ok:
        raise ValueError("original270 header binding: " + message)

def definitions(raw):
    lines = raw.splitlines(keepends=True)
    return {node.name:b"".join(lines[node.lineno - 1:node.end_lineno])
            for node in ast.parse(raw).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}

def check_source(repository):
    need(__debug__ and not sys.flags.optimize, "all original and successor assertions enabled")
    repository = Path(repository).resolve(strict=True)
    lock = json.loads((HERE / "source-lock.json").read_bytes())
    records = {}
    for row in lock["files"]:
        path = HERE / row["path"]
        raw = path.read_bytes()
        info = path.lstat()
        need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1
             and stat.S_IMODE(info.st_mode) == row["mode"]
             and len(raw) == row["bytes"] and sha(raw) == row["sha256"],
             "entire physical frozen source " + row["path"])
        if row["path"].endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        records[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
    policy = json.loads((HERE / "policy.json").read_bytes())
    original = (HERE / "basis/current_runtime270.py").read_bytes()
    derived = (HERE / "derived/current_runtime270.py").read_bytes()
    need(sha(original) == policy["original_sha256"] and sha(derived) == policy["derived_sha256"],
         "whole original and executed reader pins")
    current = original
    for row in policy["edits"]:
        old, new = row["before"].encode(), row["after"].encode()
        need(current.count(old) == row["count"] == 1 and new not in current, "one declared source edit")
        current = current.replace(old, new, 1)
    need(current == derived, "all executed source bytes derive from the complete original")
    for row in reversed(policy["edits"]):
        old, new = row["before"].encode(), row["after"].encode()
        need(current.count(new) == row["count"] == 1, "one declared inverse source edit")
        current = current.replace(new, old, 1)
    need(current == original, "entire original file recovered")
    old_defs, new_defs = definitions(original), definitions(derived)
    need(old_defs.keys() == new_defs.keys()
         and [name for name in old_defs if old_defs[name] != new_defs[name]] == ["make_bindings"],
         "only declared source-domain binding changes")
    need(old_defs["source_tag"] == new_defs["source_tag"], "entire original tag predicate unchanged")
    original_path = repository / "tests/current_runtime270.py"
    need(original_path.read_bytes() == original, "actual original candidate file remains untouched")
    records[str(original_path)] = dict(bytes=len(original), sha256=sha(original))
    for row in policy["dependencies"]:
        path = repository / row["relative"]
        raw = path.read_bytes()
        need(raw == (HERE / row["basis"]).read_bytes()
             and len(raw) == row["bytes"] and sha(raw) == row["sha256"],
             "complete actual proof dependency " + row["relative"])
        records[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
    proof = dict(schema="heptatorch.original270.complete-header-binding-source.v1",
                 status="PASS_COMPLETE_SOURCE_AND_WHOLE_READER_INVERSE_ONLY",
                 actual_source_sha256=policy["actual_source_sha256"],
                 actual_native_sha256=policy["actual_native_sha256"],
                 original_reader_sha256=sha(original), executed_reader_sha256=sha(derived),
                 complete_inverse_exact=True, changed_definitions=["make_bindings"],
                 unchanged_definitions={name:sha(raw) for name,raw in old_defs.items() if name != "make_bindings"},
                 original_source_tag_predicate_unchanged=True,
                 all_numeric_expected_assertions_comparators_unchanged=True,
                 actual_header_domain_required_before_tag_lookup=True,
                 historical_build_or_native_result_substituted=False,
                 records=records, native_executed=False, Torch_executed=False,
                 full_pytorch_rewrite_complete=False)
    return policy, derived, proof

def load_reader(repository, derived):
    original_path = Path(repository) / "tests/current_runtime270.py"
    module = types.ModuleType("original270_explicit_header_binding_reader")
    module.__file__ = str(original_path)
    sys.modules[module.__name__] = module
    exec(compile(derived, str(HERE / "derived/current_runtime270.py"), "exec",
                 dont_inherit=True, optimize=0), module.__dict__)
    return module
