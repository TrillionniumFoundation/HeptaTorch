#!/usr/bin/env python3
"""Run complete independent observers with exact integrated-source admission."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("half_ops_integration_projection", HERE / "project.py")
integration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(integration)


def adapt(name):
    if name in ("half-sign", "half-square", "half-reciprocal", "half-sqrt"):
        relative = (("" if name == "half-sqrt" else "opt_in_") +
                    name.replace("-", "_") + "/qualify.py")
        old = b"        report = run(a)\n"
        new = b"        report = run(a, source_admission=integration_source_admission)\n"
    elif name == "half-rounding":
        relative = "opt_in_half_rounding/qualify.py"
        old = b"    r=qualify(p.parse_args())\n"
        new = b"    r=qualify(p.parse_args(), source_admission=integration_source_admission)\n"
    elif name == "empty-f32-view":
        relative = "opt_in_empty_f32_view/qualify.py"
        old = b"        result = qualify(args)\n"
        new = b"        result = qualify(args, source_admission=integration_source_admission)\n"
    else:
        raise ValueError("unknown native source-admission observer")
    original = integration.pinned(relative)
    integration.need(original.count(old) == 1, "complete independent observer entry differs")
    adapted = original.replace(old, new, 1)
    integration.need(adapted.count(new) == 1 and adapted.replace(new, old, 1) == original,
                     "complete independent observer inverse differs")
    return relative, adapted, {
        "schema": "heptatorch.native-integration-source-admission-observer.v1",
        "suite": name, "original_observer": relative,
        "original_sha256": integration.sha(original), "adapted_sha256": integration.sha(adapted),
        "replacement_sites": 1, "whole_observer_inverse_verified": True,
        "original_numerical_matrix_unchanged": True,
        "original_ownership_and_resource_controls_unchanged": True,
        "only_source_admission_callback_added": True,
    }


def main():
    if sys.flags.optimize or len(sys.argv) < 2:
        raise ValueError("an explicit source-admission observer and enabled assertions are required")
    name = sys.argv.pop(1)
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output", type=Path, required=True)
    args, _ = parser.parse_known_args()
    relative, adapted, report = adapt(name)
    context = {"__name__": "__main__", "__file__": str(HERE.parent / relative),
               "integration_source_admission": integration.verify}
    exec(compile(adapted, str(HERE.parent / relative), "exec"), context)
    (args.output / "executed-integrated-observer.py").write_bytes(adapted)
    (args.output / "observer-adapter.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
