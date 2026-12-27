"""Exact whole-function transformation; no source gate or execution is implied."""
import hashlib
import json

NAME = "native_f32_owned_graph_query_r46_v1"

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def need(condition, message):
    if not condition:
        raise AssertionError(message)

def load_spec(raw):
    value = json.loads(raw)
    need(value["schema"] == "r47.half-saved-query.complete-function-spec.v1", "spec schema")
    need(value["function"] == NAME, "function identity")
    for role in ("whole_before", "whole_after"):
        record = value[role]
        encoded = record["text"].encode("utf-8")
        need(pin(encoded) == {k: record[k] for k in ("bytes", "sha256")}, role + " identity")
    return value

def transform_function(raw, spec, reverse=False):
    before = spec["whole_before"]["text"].encode("utf-8")
    after = spec["whole_after"]["text"].encode("utf-8")
    need(raw == (after if reverse else before), "complete function preimage")
    current = raw
    edits = list(reversed(spec["exact_edits"])) if reverse else spec["exact_edits"]
    for edit in edits:
        old = edit["after" if reverse else "before"].encode("utf-8")
        new = edit["before" if reverse else "after"].encode("utf-8")
        need(current.count(old) == 1, "unique exact span " + edit["name"])
        current = current.replace(old, new, 1)
    need(current == (before if reverse else after), "complete function endpoint")
    return current

def transform_container(raw, spec, reverse=False):
    source = spec["whole_after" if reverse else "whole_before"]["text"].encode("utf-8")
    need(raw.count(source) == 1, "complete container function preimage")
    result = raw.replace(source, transform_function(source, spec, reverse), 1)
    need(result.replace(spec["whole_before" if reverse else "whole_after"]["text"].encode("utf-8"), source, 1) == raw, "container inverse")
    return result
