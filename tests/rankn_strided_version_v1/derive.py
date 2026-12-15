#!/usr/bin/env python3
"""Complete reversible population/source admission of the original actual reader."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "rankn_strided_autograd_v1"
ORIGINALS = {
    "reference.py": "af602dbe873e8bbbe599611a4e776e9d40403015d27c223da654441574e57fc6",
    "reference_rows.py": "c7018102f8861893a912135d15b05e8fad45584a0953c42be6c100d3b6f8090e",
    "observe.py": "e1eeb1da0f20bd3e2b2ef389d0deac829c46393113a3ec4ad2d03a28cf7d38b1",
    "observed_rows.py": "6b2c675abd4c4ffc915a51d01c16cb1ea5ed5cdb4ecae034a58fbe50dde556b3",
}


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def build(name):
    if name not in ("reference.py", "reference_rows.py"):
        raise ValueError("one of two explicit complete original reference modules")
    inputs = {key: (OLD / key).read_bytes() for key in ORIGINALS}
    if any(identity(raw)["sha256"] != ORIGINALS[key] for key, raw in inputs.items()):
        raise ValueError("all original actual-reference modules fixed by their complete bytes")
    observation_spec = (HERE / "observation-derivation.json").read_bytes()
    for key, entry in json.loads(observation_spec).items():
        if key not in ("observe.py", "observed_rows.py") or identity(inputs[key]) != entry["original"]:
            raise ValueError("complete fixed original observation and row validator")
        text = inputs[key].decode()
        for edit in entry["edits"]:
            if text.count(edit["before"]) != edit["count"] or edit["after"] in text:
                raise ValueError("exact counted observation event augmentation")
            text = text.replace(edit["before"], edit["after"])
        inverse = text
        for edit in reversed(entry["edits"]):
            if inverse.count(edit["after"]) != edit["count"]:
                raise ValueError("exact observation event inverse")
            inverse = inverse.replace(edit["after"], edit["before"])
        if inverse.encode() != inputs[key] or text.encode() != (HERE / key).read_bytes() or identity(text.encode()) != entry["source"]:
            raise ValueError("entire old observation recovered and exact new event module")
        ast.parse(text)
    if (HERE / "observation-derivation.json").read_bytes() != observation_spec:
        raise ValueError("observation derivation input changed")
    edits_raw = (HERE / "derivation.json").read_bytes()
    item = json.loads(edits_raw)[name]
    original = inputs[name]
    if identity(original) != item["original"]:
        raise ValueError("entire original module identity")
    source = original.decode()
    for edit in item["edits"]:
        if source.count(edit["before"]) != edit["count"] or edit["after"] in source:
            raise ValueError("exact counted source/population binding change")
        source = source.replace(edit["before"], edit["after"])
    inverse = source
    for edit in reversed(item["edits"]):
        if inverse.count(edit["after"]) != edit["count"]:
            raise ValueError("exact inverse source/population binding change")
        inverse = inverse.replace(edit["after"], edit["before"])
    if inverse.encode() != original or identity(source.encode()) != item["derived"]:
        raise ValueError("complete original module recovered byte for byte")
    ast.parse(source)
    if any((OLD / key).read_bytes() != raw for key, raw in inputs.items()) or (HERE / "derivation.json").read_bytes() != edits_raw:
        raise ValueError("all fixed derivation inputs unchanged")
    return source, dict(status="PASS_COMPLETE_STRIDED_VERSION_REFERENCE_SOURCE_INVERSE",
        original=item["original"], derived=item["derived"], complete_parent_inverse=True,
        complete_original_observation_and_row_validator_inverse=True,
        observation_derivation=identity(observation_spec),
        original_sources={key: identity(raw) for key, raw in inputs.items()},
        binding_edits=identity(edits_raw), actual_torch_executed=False, native_executed=False)
