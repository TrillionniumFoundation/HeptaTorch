#!/usr/bin/env python3
"""Check complete rank-N leaf-matmul HIA additions against exact current3128.

This source-only stage does not wrap public entry points, build an image, run
native code or claim a numerical result. The final composer adds the separately
reviewed dispatch/lifecycle wrappers to the same pinned parent.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PARENT = {"bytes": 10215323, "sha256": "957b0f7dea1b1acfc70182a81a8f11dcf57781705129a6861513253176afb342"}
PARENT_FUNCTIONS = 3128
PREFIX = "ranknmmad3128_"

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual isolated non-optimized source producer")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    index_raw = (HERE / "source-index.json").read_bytes()
    index = json.loads(index_raw)
    need(index["schema"] == "heptatorch.rankn-leaf-matmul-ad.source-inputs.v1", "source inventory schema")
    need(set(index["files"]) == {"emit_math.py", "emit_state.py", "emit_graph.py", "emit_derived.py",
         "basis-hia-dsl.py", "basis-source-checker.py", "basis-call-checker.py", "preflight.py"},
         "exact eight source inventory")
    for name, expected in index["files"].items():
        raw = (HERE / name).read_bytes()
        need(pin(raw) == expected, "complete source input " + name)
        ast.parse(raw, filename=str(HERE / name))
    C = load(HERE / "basis-call-checker.py", "original_rankn_ad_call_checker")
    S = load(HERE / "basis-source-checker.py", "original_rankn_ad_source_checker")
    B = load(HERE / "basis-hia-dsl.py", "original_rankn_ad_authoring")
    parent = C.read(options.parent)
    need(pin(parent) == PARENT, "entire actual current3128 source")
    old = C.functions(parent.decode())
    need(len(old) == PARENT_FUNCTIONS and PREFIX not in parent.decode(), "whole current3128 census and fresh prefix")
    additions, counts = {}, {}
    for filename, entry in (("emit_math.py", "emit_math"), ("emit_state.py", "emit_state"),
                            ("emit_graph.py", "emit_graph")):
        module = load(HERE / filename, filename.replace(".", "_"))
        emitted = getattr(module, entry)(B)
        need(not set(emitted) & (set(old) | set(additions)), "unique complete new functions")
        additions.update(emitted)
        counts[filename] = len(emitted)
    D = load(HERE / "emit_derived.py", "original_rankn_ad_derivations")
    derived, inverses = D.emit_derived(old)
    need(not set(derived) & (set(old) | set(additions)), "unique full-body specializations")
    additions.update(derived)
    counts["emit_derived.py"] = len(derived)
    need(counts == {"emit_math.py": 6, "emit_state.py": 15, "emit_graph.py": 6, "emit_derived.py": 11},
         "complete native addition census")
    for name, body in additions.items():
        S.check_function(name, body.encode())
    current = dict(old)
    current.update(additions)
    dependencies = C.check_calls(old, current)
    complete = parent + "".join(additions.values()).encode()
    checked = C.functions(complete.decode())
    need(len(checked) == 3166 and set(checked) == set(current), "exact additive complete source")
    need(all(checked[name] == body for name, body in old.items()), "all original3128 bodies unchanged")
    suffix = "".join(additions.values()).encode()
    need(complete.endswith(suffix) and complete[:-len(suffix)] == parent, "whole current3128 source inverse")
    for name, expected in index["files"].items():
        need(pin(C.read(HERE / name)) == expected, "complete source reread " + name)
    need(C.read(options.parent) == parent and (HERE / "source-index.json").read_bytes() == index_raw,
         "whole parent and source manifest reread")
    options.output.mkdir(parents=True, exist_ok=False)
    (options.output / "additions.hepta").write_bytes(suffix)
    report = {"schema": "heptatorch.rankn-leaf-matmul-ad.additions-source-only.v1",
        "status": "PASS_COMPLETE_ADDITIONS_SOURCE_INVERSE_ONLY",
        "parent": pin(parent), "parent_functions": len(old), "source_with_additions": pin(complete),
        "functions_with_additions": len(checked), "additions": len(additions), "source_counts": counts,
        "whole_parent_inverse": True, "all_original_functions_unchanged": True,
        "whole_original_specialization_inverses": inverses,
        "source_inputs": index, "manifest": pin(index_raw), "external_calls": dependencies,
        "all_new_SSA_blocks_checked": True, "all_call_arities_and_DAG_checked": True,
        "public_dispatch_integrated": False, "native_built": False, "native_executed": False,
        "numerical_qualified": False, "full_pytorch_rewrite_complete": False}
    (options.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "additions", "source_counts",
          "source_with_additions", "public_dispatch_integrated", "native_executed")}), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
