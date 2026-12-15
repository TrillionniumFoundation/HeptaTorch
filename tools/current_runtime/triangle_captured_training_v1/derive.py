"""Derive the joined coordinator while retaining the complete paired-builder inverse."""
import ast
import hashlib
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_triangle_v1/build.py"
ORIGINAL_SHA = "dc5dbcd689bbae2aba53cd5c15079a3f93f30ed3d62ee291b7c4c7b896577ee9"
EDIT_NAMES = (
    "purpose", "parent_identities", "explicit_source_options", "source_mode_admission",
    "report_schema", "derivation_record", "reported_parent_mode", "bind_original_coordinator",
    "construct_exact_training_chain", "join_both_exact_source_parents",
    "require_complete_join_and_dependency_census", "retain_original_training_registry_gates",
    "partition_joined_application", "joined_success_status", "joined_failure_status",
)


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete coordinator input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, field) == getattr(after, field) for field in fields)
         and len(raw) == before.st_size, "stable complete coordinator input")
    return raw


def function_segments(raw):
    text = raw.decode("utf-8")
    found = {}
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            need(node.name not in found, "unique coordinator helper names")
            found[node.name] = ast.get_source_segment(text, node)
    return found


def derive():
    original = read(ORIGINAL)
    need(sha(original) == ORIGINAL_SHA, "exact complete frozen paired coordinator")
    spec_path = HERE / "build-edits.json"
    spec_raw = read(spec_path)
    spec = json.loads(spec_raw)
    need(spec["schema"] == "heptatorch.triangle-captured-training.build-edits.v1"
         and spec["original_sha256"] == ORIGINAL_SHA, "fixed edit schema and parent")
    edits = spec["edits"]
    need(tuple(item["name"] for item in edits) == EDIT_NAMES, "complete ordered named edit census")
    actual = original
    for item in edits:
        before, after = item["before"].encode(), item["after"].encode()
        need(before and after and actual.count(before) == 1 and after not in actual,
             "one exact whole named edit: " + item["name"])
        actual = actual.replace(before, after, 1)
    inverse = actual
    for item in reversed(edits):
        before, after = item["before"].encode(), item["after"].encode()
        need(inverse.count(after) == 1, "one exact reverse edit: " + item["name"])
        inverse = inverse.replace(after, before, 1)
    need(inverse == original, "complete original paired coordinator inverse")
    previous, joined = function_segments(original), function_segments(actual)
    preserved = ("need", "read", "identity", "dump", "inventory", "save", "bind", "child", "run")
    need(all(previous[name] == joined[name] for name in preserved),
         "complete process, input and product helpers retained byte for byte")
    start = b"        builds = {}\n"
    end = b"        report.update(status="
    need(original.count(start) == actual.count(start) == 1
         and original.split(start, 1)[1].split(end, 1)[0] ==
             actual.split(start, 1)[1].split(end, 1)[0],
         "complete paired native compile and final recheck sequence unchanged")
    need(read(ORIGINAL) == original and read(spec_path) == spec_raw,
         "complete derivation inputs unchanged")
    return actual, {
        "schema": "heptatorch.triangle-captured-training.coordinator-derivation.v1",
        "original_sha256": sha(original),
        "derived_sha256": sha(actual),
        "edit_spec_sha256": sha(spec_raw),
        "complete_original_inverse": True,
        "named_edits": list(EDIT_NAMES),
        "preserved_complete_helpers": list(preserved),
        "complete_paired_native_build_and_rechecks_byte_identical": True,
        "native_toolchain_rebuilt": False,
        "numerical_qualification_transferred": False,
        "default_reconstruction_execution_required_separately": True,
    }
