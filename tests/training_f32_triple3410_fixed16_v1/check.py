"""Validate the complete three-level reference source before any Torch import."""
import ast
import hashlib
import importlib.util
import json
import stat
from pathlib import Path

BASIS_INDEX = {"bytes": 4212, "sha256": "4ecfd11c6b2c89e3fb3a359339e6644efefd983c963b56e6a8fce834181252ac"}
PLAN = {"bytes": 63100, "sha256": "0e5ed387b6b411c7aea2a01b127f9a2e26738e3f391e8e48d44216a98ce3c6d1"}
POPULATION = {"bytes": 6266, "sha256": "2afb5cb714bd5e4eea04aa8f417b322d4846e51b667e8d43f6ec488e876006ec"}
SCHEMA = "heptatorch.rankn-triple-f32-fixed16.reference-source.v1"
CHANGED = {"cases.json", "run.py", "worker.py", "source-proof.py", "source-index.json"}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link complete source")
    raw = path.read_bytes()
    after = path.lstat()
    keys = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in keys),
         "stable complete source")
    return raw


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def inventory(root):
    need(root.is_dir() and not root.is_symlink(), "ordinary source directory")
    entries = list(root.iterdir())
    need(all(p.is_file() and not p.is_symlink() for p in entries), "flat ordinary source package")
    return {p.name for p in entries}


def verify(root):
    root = Path(root).resolve(strict=True)
    outer = root.parent
    code = outer / "code"
    definition_raw = read(code / "definition.json")
    definition = json.loads(definition_raw)
    need(definition["schema"] == "heptatorch.rankn-triple-f32-fixed16.complete-derivation.v1",
         "complete three-level reference derivation")
    need(pin(read(code / "population.py")) == POPULATION, "whole original literal-only population checker")
    need(pin(read(__file__)) == definition["checker"], "whole new source checker")
    basis = outer / "basis-reference"
    basis_index_raw = read(basis / "source-index.json")
    need(pin(basis_index_raw) == BASIS_INDEX, "entire original reference30 manifest")
    old = json.loads(basis_index_raw)
    wanted = dict(old["files"])
    wanted["source-index.json"] = BASIS_INDEX
    need(len(wanted) == 30 and inventory(basis) == set(wanted) == set(definition["basis_files"]),
         "all original30 reference files")
    for name, expected in wanted.items():
        need(expected == definition["basis_files"][name] and pin(read(basis / name)) == expected,
             "every unchanged original reference byte: " + name)
    prior = module(basis / "source-proof.py", "triple_whole_original_reference_gate").verify(basis)
    need(prior["status"] == "PASS_SOURCE_ONLY" and prior["kind"] == "reference"
         and prior["cases"] == 16 and prior["files"] == 30
         and prior["complete_original_source_inverse"]
         and prior["all_original_reference_custody_and_provenance_checks_preserved"],
         "entire original reference source admission")
    index_raw = read(root / "source-index.json")
    index = json.loads(index_raw)
    need(index["schema"] == SCHEMA and index["kind"] == "reference"
         and inventory(root) == set(index["files"]) | {"source-index.json"} == set(wanted),
         "entire independent reference30 package")
    for name, expected in index["files"].items():
        raw = read(root / name)
        need(pin(raw) == expected, "every current reference source byte: " + name)
        if name.endswith(".py"):
            ast.parse(raw, filename=name)
    need(set(definition["changes"]) == {"run.py", "worker.py"}, "only two complete consumer metadata derivations")
    for name, proof in definition["changes"].items():
        raw = read(root / name)
        need(pin(raw) == proof["derived"] and pin(read(basis / name)) == proof["original"],
             "complete consumer inverse endpoints")
        restored = raw.decode()
        for edit in reversed(proof["edits"]):
            need(restored.count(edit["after"]) == edit["count"], "whole metadata inverse occurrence")
            restored = restored.replace(edit["after"], edit["before"])
        need(restored.encode() == read(basis / name), "entire original consumer restored: " + name)
    for name in set(wanted) - CHANGED:
        need(read(root / name) == read(basis / name), "all other original reference source unchanged: " + name)
    plan_raw = read(root / "cases.json")
    need(pin(plan_raw) == PLAN == definition["literal_plan"], "same exact complete native triple16 literal plan")
    literal = module(code / "population.py", "triple_whole_literal_population")
    counts = literal.population(json.loads(plan_raw))
    need(len(counts) == 16 and all(row["matmul_depth"] == 3 for row in counts.values()),
         "every graph has exactly three matmul levels")
    for name, expected in wanted.items():
        need(pin(read(basis / name)) == expected, "all complete basis inputs unchanged")
    for name, expected in index["files"].items():
        need(pin(read(root / name)) == expected, "all complete current inputs unchanged")
    need(read(root / "source-index.json") == index_raw and read(code / "definition.json") == definition_raw,
         "complete definitions unchanged during admission")
    return dict(
        schema="heptatorch.rankn-triple-f32-fixed16.source-admission.v1",
        status="PASS_SOURCE_ONLY", kind="reference", files=30, basis_files=30, cases=16,
        source_index=pin(index_raw), literal_plan=PLAN, original_reference_source=prior,
        literal_graph_counts=counts, whole_original_run_and_worker_inverse=True,
        original_driver_and_thirteen_field_tensor_observer_unchanged=True,
        original_eleven_provenance_and_complete_private_custody_unchanged=True,
        original_lock_and_timeouts_unchanged=True, all_source_inputs_unchanged=True,
        expected_numeric_outputs_computed=False, reference_values_embedded=False,
        native_executed=False, Torch_executed=False, numerically_qualified=False,
        full_pytorch_rewrite_complete=False,
    )
