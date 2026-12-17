"""Pin complete predecessors and record reversible population specializations."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = "tests/unified_retained_unary_coexistence_v1/"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def original(relative):
    lock = json.loads((HERE / "source-lock.json").read_bytes())
    need(lock["schema"] == "heptatorch.retained-layout240.complete-predecessors.v1", "fixed complete predecessor lock")
    raw = (ROOT / relative).read_bytes()
    need(dict(bytes=len(raw), sha256=sha(raw)) == lock["fixed_sources"][relative], "whole predecessor: " + relative)
    return raw


def load(relative, name):
    original(relative)
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def specialize(source, edits, label):
    derived = source
    rows = []
    for before, after, count in edits:
        need(derived.count(before) == count and after not in derived, "one explicit specialization: " + label)
        derived = derived.replace(before, after)
        rows.append(dict(before=before, after=after, occurrences=count))
    inverse = derived
    for row in reversed(rows):
        need(inverse.count(row["after"]) == row["occurrences"], "complete inverse site: " + label)
        inverse = inverse.replace(row["after"], row["before"])
    need(inverse == source, "every complete predecessor source byte restores: " + label)
    return derived, dict(label=label, original_sha256=sha(source.encode()),
                         derived_sha256=sha(derived.encode()), complete_original_inverse=True, edits=rows)
