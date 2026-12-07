#!/usr/bin/env python3
"""Run unchanged full component observers with an exact shared-source admission callback."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("native_view_integration_projection", HERE / "project.py")
projection = importlib.util.module_from_spec(spec)
spec.loader.exec_module(projection)
OBSERVERS = {
    "direct-half-view": "opt_in_half_strided_view/qualify.py",
    "half-view-arithmetic": "half_view_arithmetic/qualify.py",
    "half-view-unary": "half_view_unary/qualify.py",
    "half-view-sqrt": "half_view_sqrt/qualify.py",
    "half-view-abs": "half_view_abs/qualify.py",
    "half-sigmoid": "half_sigmoid/qualify.py",
    "half-tanh": "half_tanh/qualify.py",
    "half-exp": "half_exp/qualify.py",
}


def replace_exact(raw, replacements, name):
    original = raw
    for old, new in replacements:
        projection.need(raw.count(old) == 1, "exact observer adaptation site differs: " + name)
        raw = raw.replace(old, new, 1)
    inverse = raw
    for old, new in reversed(replacements):
        projection.need(inverse.count(new) == 1, "ambiguous observer adaptation inverse: " + name)
        inverse = inverse.replace(new, old, 1)
    projection.need(inverse == original, "whole observer inverse failed: " + name)
    return raw


def adapt_helper(relative):
    projection.need(relative in ("opt_in_half_reciprocal/qualify.py", "half_sqrt/qualify.py"),
                    "unexpected shared artifact-admission helper")
    original = projection.pinned(relative)
    replacements = [
        (b'    assert len(objects[0]) == 16 and objects[0] == objects[1]\n',
         b'    assert len(objects[0]) == 17 and objects[0] == objects[1]\n'),
        (b'        assert receipt["link_exit"] == 0 and len(receipt["units"]) == 16\n',
         b'        assert receipt["link_exit"] == 0 and len(receipt["units"]) == 17\n'),
    ]
    adapted = replace_exact(original, replacements, relative)
    report = {"original_observer": relative, "original_sha256": projection.sha(original),
              "adapted_sha256": projection.sha(adapted), "replacement_sites": 2,
              "whole_observer_inverse_verified": True, "original_units": 16, "required_units": 17,
              "all_object_identities_and_cold_build_receipts_still_required": True}
    return adapted, report


def adapt(name):
    relative = OBSERVERS[name]
    original = projection.pinned(relative)
    if name == "direct-half-view":
        old = b"        result = qualify(args)\n"
        new = b"        result = qualify(args, source_admission=shared_source_admission)\n"
    else:
        argument = "args" if name in ("half-view-arithmetic", "half-view-sqrt") else "a"
        old = ("        report = run(" + argument + ")\n").encode()
        new = ("        report = run(" + argument + ", source_admission=shared_source_admission)\n").encode()
    replacements = [(old, new)]
    if name in ("half-view-unary", "half-view-abs", "half-sigmoid", "half-tanh", "half-exp"):
        replacements.append((b"    assert len(objects) == 16\n", b"    assert len(objects) == 17\n"))
    helpers = []
    if name in ("half-view-arithmetic", "half-view-sqrt"):
        variable = "reciprocal" if name == "half-view-arithmetic" else "sqrt"
        helper = "opt_in_half_reciprocal/qualify.py" if name == "half-view-arithmetic" else "half_sqrt/qualify.py"
        module = "half_view_arithmetic_reciprocal" if name == "half-view-arithmetic" else "half_view_sqrt_reference"
        old = ('    ' + variable + ' = load(RUNTIME / "' + helper + '", "' + module + '")\n').encode()
        new = ('    ' + variable + ' = shared_helper_admission("' + helper + '")\n').encode()
        replacements.append((old, new))
        helpers.append(adapt_helper(helper)[1])
    adapted = replace_exact(original, replacements, name)
    return relative, adapted, {
        "schema": "heptatorch.native-view-integration-observer-adapter.v1", "suite": name,
        "original_observer": relative, "original_sha256": projection.sha(original),
        "adapted_sha256": projection.sha(adapted), "replacement_sites": len(replacements),
        "whole_observer_inverse_verified": True,
        "only_source_and_complete_object_admission_changed": True,
        "original_units": 16, "required_units": 17, "artifact_admission_helpers": helpers,
        "original_numeric_ownership_resource_and_predecessor_checks_unchanged": True,
    }


def main():
    projection.need(not sys.flags.optimize and len(sys.argv) >= 2,
                    "unoptimized Python and an explicit observer are required")
    name = sys.argv.pop(1)
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output", type=Path, required=True)
    args, _ = parser.parse_known_args()
    relative, adapted, report = adapt(name)
    def helper_admission(relative):
        raw, _ = adapt_helper(relative)
        path = projection.RUNTIME / relative
        module = types.ModuleType("shared_native_artifact_" + relative.replace("/", "_"))
        module.__file__ = str(path)
        exec(compile(raw, str(path), "exec"), module.__dict__)
        return module
    context = {"__name__": "__main__", "__file__": str(projection.RUNTIME / relative),
               "shared_source_admission": projection.verify, "shared_helper_admission": helper_admission}
    exec(compile(adapted, str(projection.RUNTIME / relative), "exec"), context)
    (args.output / "executed-shared-observer.py").write_bytes(adapted)
    (args.output / "observer-adapter.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
