"""Explicit profile identities shared by the reference and native adapters."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROFILE = "compatible-preserve"
SUITES = {
    "rounding": "rankn_rounding_v1",
    "legacy": "f64_rounding_nan_v1",
    "join": "rankn_join_promotion_v1",
}


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_hash(path):
    return sha(Path(path).read_bytes())


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def locked_sources():
    lock = json.loads((HERE / "inputs-lock.json").read_bytes())
    for relative, expected in lock["inherited_sources"].items():
        need(file_hash(ROOT / relative) == expected, "unchanged inherited producer: " + relative)
    return lock["inherited_sources"]


def identities(paths):
    return {str(Path(path).resolve().relative_to(ROOT)): file_hash(path) for path in paths}


def save(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")
