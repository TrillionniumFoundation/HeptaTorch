#!/usr/bin/env python3
"""Bind the unchanged 27-observer runner to the complete 933-function source.

Only complete-source inventory and report destinations change. Every adapted
file has a checked whole-byte inverse, and all old numerical and ownership
observers remain pinned at their original identities.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "native_view_integration"
PINS = {
    "ci.py": "abebefe9c5cf5cab2f4443cf71d7324218e9abf9f2607141fa23023585bce657",
    "inherited_ci.py": "79b8e6ce4ec1d9318fd7603153fef7579946f1f97355505190eef7730245af8d",
    "inherited_replay.py": "f30d1894d74500c3e99351a7115534db060c203fe5aef253cf768b6554fdecd1",
    "legacy_replay.py": "6dee4aa0de89824cd36c2561d219d017d2e363f17300bdb404707bc093000724",
    "replay.py": "2e653c4a76090eac64743a668e5ba4183e38de51dc21a99a4e304f98cee245d4",
}
REPLACEMENTS = {
    "ci.py": (
        ('"run.json"', '"inherited27.json"', 8),
        ('heptatorch.native-view-integration-run.v1', 'heptatorch.native-extension-inherited27-run.v1', 1),
        ('b["functions"] == 898', 'b["functions"] == 933', 1),
        ('entire 898-function candidate', 'entire 933-function candidate', 1),
        ('functions=898, units=17', 'functions=933, units=17', 1),
    ),
    "inherited_ci.py": (
        ('built1["functions"] == built2["functions"] == 898',
         'built1["functions"] == built2["functions"] == 933', 1),
        ('the complete 898-function shared native inventory is required',
         'the complete 933-function shared native inventory is required', 1),
        ('row["functions"] == 898', 'row["functions"] == 933', 1),
        ('"required_functions": 898', '"required_functions": 933', 1),
    ),
    "inherited_replay.py": (
        ('result["functions"] == 898', 'result["functions"] == 933', 1),
        ('"functions": 898', '"functions": 933', 1),
    ),
    "legacy_replay.py": (),
    "replay.py": (),
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def transform(original, replacements):
    adapted = original
    for old, new, count in replacements:
        old, new = old.encode(), new.encode()
        need(adapted.count(old) == count, "exact inherited adaptation site differs: " + old.decode())
        adapted = adapted.replace(old, new)
    inverse = adapted
    for old, new, count in reversed(replacements):
        old, new = old.encode(), new.encode()
        need(inverse.count(new) == count, "ambiguous inherited adaptation inverse")
        inverse = inverse.replace(new, old)
    need(inverse == original, "whole inherited adapter inverse failed")
    return adapted


def adapt(name):
    need(not sys.flags.optimize and name in PINS, "enabled assertions and a named pinned runner required")
    path = ORIGINAL / name
    need(path.is_file() and not path.is_symlink(), "regular original runner required")
    original = path.read_bytes()
    need(sha(original) == PINS[name], "original 27-observer runner changed: " + name)
    adapted = transform(original, REPLACEMENTS[name])
    compile(adapted, str(HERE / name), "exec")
    report = {"schema": "heptatorch.extension-inherited-adapter.v1", "file": name,
              "original_sha256": sha(original), "adapted_sha256": sha(adapted),
              "replacement_sites": sum(row[2] for row in REPLACEMENTS[name]),
              "replacements": [{"old": old, "new": new, "count": count}
                               for old, new, count in REPLACEMENTS[name]],
              "whole_file_inverse_verified": True, "required_functions": 933, "required_objects": 17,
              "all_original_numerical_ownership_resource_and_predecessor_checks_preserved": True,
              "native_execution_performed": False}
    return adapted, report


def module(name):
    raw, report = adapt(name)
    value = types.ModuleType("native_extension_inherited_" + name.replace(".", "_"))
    value.__file__ = str(HERE / name)
    previous = sys.modules.get(value.__name__)
    sys.modules[value.__name__] = value
    try:
        exec(compile(raw, value.__file__, "exec"), value.__dict__)
    except BaseException:
        if previous is None:
            sys.modules.pop(value.__name__, None)
        else:
            sys.modules[value.__name__] = previous
        raise
    value.extension_adapter_report = report
    return value


def controls():
    reports, rejected = [], []
    for name in PINS:
        _, report = adapt(name)
        reports.append(report)
        original = (ORIGINAL / name).read_bytes()
        for old, new, count in REPLACEMENTS[name]:
            try:
                transform(original.replace(old.encode(), b"", 1), REPLACEMENTS[name])
            except ValueError:
                rejected.append({"file": name, "removed_site": old})
            else:
                raise AssertionError("a removed source-admission assertion was accepted")
    # The nested adapters must retain the entire old numerical matrices.
    inherited = module("inherited_replay.py").source_controls()
    need(inherited["suite_count"] == 17 and inherited["metadata_replacement_sites"] == 10,
         "all seventeen inherited non-successor adapters remain required")
    legacy = module("legacy_replay.py")
    need(sys.modules[legacy.__name__] is legacy,
         "the original legacy main must resolve its actual module in sys.modules")
    for name, sites in (("half-rank2", 7), ("half-rounding", 4)):
        _, raw, report = legacy.adapt(name)
        compile(raw, name, "exec")
        need(report["replacement_sites"] == sites and report["whole_observer_inverse_verified"],
             "both exact original refusal-successor adapters remain required")
    additional = module("replay.py")
    need(len(additional.OBSERVERS) == 8, "all eight added predecessor matrices remain required")
    for name in additional.OBSERVERS:
        _, raw, report = additional.adapt(name)
        compile(raw, name, "exec")
        need(report["whole_observer_inverse_verified"] and report["required_units"] == 17,
             "complete additional observer admission required")
    raw, inherited_ci = module("inherited_ci.py").adapt()
    compile(raw, "inherited_ci.py", "exec")
    need(inherited_ci["required_functions"] == 933 and inherited_ci["whole_coordinator_inverse_verified"],
         "the original nineteen-suite coordinator must admit the complete new source")
    return {"status": "PASS_SOURCE_ADAPTER_CONTROLS_ONLY", "adapters": reports,
            "removed_assertions_rejected": rejected, "required_original_observers": 27,
            "native_execution_performed": False, "full_pytorch_rewrite_complete": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "new adapter control report required")
    result = controls()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "required_original_observers": 27,
                      "removed_assertions_rejected": len(result["removed_assertions_rejected"])}))
