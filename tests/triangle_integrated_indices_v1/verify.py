#!/usr/bin/env python3
"""Admit only the combined2322 image and reuse all original index predicates."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = HERE.parent / "rankn_triangle_indices_v1"
SOURCE = "c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e"
NATIVE = "e478f549d4523d93fb04b4aaaad94e8a47d3e9551a2bc57d717583cc9971a44d"
INPUTS_SHA = "020dad091c73eae6712fe65f646991bf0c4c135f6b39c78b4432aa3ed405b075"


def original_inputs():
    manifest = json.loads((HERE / "original-inputs.json").read_bytes())
    assert manifest["original_semantic_source_edits"] == 0
    assert manifest["original_population_edits"] == 0
    assert manifest["original_reference_edits"] == 0
    assert manifest["original_numerical_lifetime_rollback_predicates_edits"] == 0
    assert set(manifest["files"]) == {"native.py", "replay.py", "resources.py", "counts_control.py", "verify.py"}
    paths = {HERE / "original-inputs.json", HERE / "verify.py"}
    for name, expected in manifest["files"].items():
        path = ORIGINAL / name
        raw = path.read_bytes()
        assert expected["original"] == path.relative_to(ROOT).as_posix()
        assert len(raw) == expected["bytes"] and hashlib.sha256(raw).hexdigest() == expected["sha256"]
        paths.add(path)
        if name != "verify.py":
            assert expected["complete_copy_unchanged"] is True and (HERE / name).read_bytes() == raw
            paths.add(HERE / name)
        else:
            assert expected["sha256"] == INPUTS_SHA and expected["reused_complete_semantic_functions"] is True
    return paths


original_inputs()
_spec = importlib.util.spec_from_file_location("integrated_original_index_predicates", ORIGINAL / "verify.py")
original = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(original)
s, cases, reader, native = original.s, original.cases, original.reader, original.native
execute, controls, prepare, command = original.execute, original.controls, original.prepare, original.command


def bind(binary, build_report):
    value = native.bind(binary, build_report)
    s.need(value["functions"] == 2322 and value["native_sha256"] == NATIVE
           and value["source_sha256"] == SOURCE and value["units_planned"] == 42,
           "exact complete combined2322 source, image and unit census")
    original_inputs()
    return value


def producer_paths():
    return sorted(set(original.producer_paths()) | original_inputs())
