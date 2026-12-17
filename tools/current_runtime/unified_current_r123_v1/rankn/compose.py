#!/usr/bin/env python3
"""Reproduce, check and integrate rank-N leaf matmul AD into exact3128."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PARENT = {"bytes": 10215323, "sha256": "957b0f7dea1b1acfc70182a81a8f11dcf57781705129a6861513253176afb342"}
ADDITIVE = {"bytes": 10376634, "sha256": "a8e68c5da900e87f2724e49016cfb36b1934602930bfe410d93a1c0c995a22f3"}
INTEGRATION_V1 = {"bytes": 10407131, "sha256": "00e71a51114593eaa51ad6030dd215260ee33c0e12a272ff4093c570b7946dcc"}
PREFIX = "ranknmmad3128_"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    raw = raw.encode() if isinstance(raw, str) else raw
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def load(filename, name):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual isolated non-optimized source producer")
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--parent", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    manifest_raw = (HERE / "source-index.json").read_bytes()
    manifest = json.loads(manifest_raw)
    expected_names = {"emit_math.py", "emit_state.py", "emit_graph.py", "emit_derived.py",
        "preflight.py", "basis-hia-dsl.py", "basis-source-checker.py", "basis-call-checker.py",
        "v2-source-index.json", "emit_integration.py", "compose.py", "emit_layout_v2.py"}
    need(manifest["schema"] == "heptatorch.rankn-leaf-matmul-ad.integration-inputs.v2"
         and set(manifest["files"]) == expected_names, "exact twelve input inventory")
    for n, expected in manifest["files"].items():
        raw = (HERE / n).read_bytes()
        need(pin(raw) == expected, "complete source input " + n)
        if n.endswith(".py"):
            ast.parse(raw, filename=str(HERE / n))
    v2 = json.loads((HERE / "v2-source-index.json").read_bytes())
    need(set(v2["files"]) == expected_names - {"v2-source-index.json", "emit_integration.py", "compose.py", "emit_layout_v2.py"},
         "complete frozen additions source inventory")
    for n, expected in v2["files"].items():
        need(pin((HERE / n).read_bytes()) == expected, "unchanged frozen source " + n)
    C = load("basis-call-checker.py", "rankn_ad_original_calls")
    S = load("basis-source-checker.py", "rankn_ad_original_ssa")
    B = load("basis-hia-dsl.py", "rankn_ad_original_dsl")
    parent = C.read(a.parent)
    need(pin(parent) == PARENT, "entire exact original3128 source")
    old = C.functions(parent.decode())
    need(len(old) == 3128 and PREFIX not in parent.decode(), "complete original3128 function census")
    added, counts = {}, {}
    for filename, entry in (("emit_math.py", "emit_math"), ("emit_state.py", "emit_state"), ("emit_graph.py", "emit_graph")):
        bodies = getattr(load(filename, entry), entry)(B)
        need(not set(bodies) & (set(old) | set(added)), "unique additions")
        counts[filename] = len(bodies)
        added.update(bodies)
    D = load("emit_derived.py", "rankn_ad_frozen_derivations")
    bodies, inverse38 = D.emit_derived(old)
    counts["emit_derived.py"] = len(bodies)
    need(not set(bodies) & (set(old) | set(added)), "unique specializations")
    added.update(bodies)
    need(counts == {"emit_math.py": 6, "emit_state.py": 15, "emit_graph.py": 6, "emit_derived.py": 11},
         "frozen38 function partition")
    additive = parent + "".join(added.values()).encode()
    need(pin(additive) == ADDITIVE, "exact previously admitted3166 source")
    I = load("emit_integration.py", "rankn_ad_integration")
    integration, replacements, inverses = I.emit_integration(B, old, added)
    need(not set(integration) & (set(old) | set(added)), "fresh complete integration names")
    need(set(replacements) <= set(old) | set(added), "bounded existing callsite edits")
    current = dict(old)
    current.update(added)
    current.update(integration)
    current.update(replacements)
    v1_current = dict(current)
    v1_source = parent.decode()
    for n in set(old) & set(replacements):
        need(v1_source.count(old[n]) == 1, "whole original integration callsite")
        v1_source = v1_source.replace(old[n], replacements[n], 1)
    v1_source += "".join(current[n] for n in added) + "".join(integration.values())
    need(pin(v1_source) == INTEGRATION_V1, "exact prior3186 integration before correction")
    L = load("emit_layout_v2.py", "rankn_ad_fixed_Torch_layout")
    layout, corrections, correction_inverses = L.emit_layout(B, current)
    need(not set(layout) & set(current) and set(corrections) <= set(added),
         "new helpers and bounded frozen addition corrections")
    current.update(layout)
    current.update(corrections)
    for n in set(added) | set(integration) | set(replacements) | set(layout):
        S.check_function(n, current[n].encode())
    dependencies = C.check_calls(old, current)
    source = parent.decode()
    for n in set(old) & set(replacements):
        need(source.count(old[n]) == 1, "one complete parent body " + n)
        source = source.replace(old[n], replacements[n], 1)
    prefix = source
    suffix = "".join(current[n] for n in added) + "".join(integration.values()) + "".join(layout.values())
    source += suffix
    checked = C.functions(source)
    need(checked == current, "whole emitted source equals checked map")
    restored = source[:-len(suffix)]
    need(restored == prefix, "exact appended-function inverse")
    for n in set(old) & set(replacements):
        need(restored.count(replacements[n]) == 1, "one replaced full body " + n)
        restored = restored.replace(replacements[n], old[n], 1)
    need(restored.encode() == parent, "entire original3128 source inverse")
    restored_v1 = source[:-len("".join(layout.values()))]
    for n, body in corrections.items():
        need(restored_v1.count(body) == 1, "one complete corrected function " + n)
        restored_v1 = restored_v1.replace(body, v1_current[n], 1)
    need(restored_v1 == v1_source, "entire prior3186 source inverse")
    untouched = set(old) - set(replacements)
    need(all(checked[n] == old[n] for n in untouched), "every untouched original body unchanged")
    for n in ("public_node", "public_optional", "private_tensor", "gradient_parent_count", "graph_parent_at",
              "graph_release_edge", "graph_collect_since", "stridedchain2414_incoming_valid",
              "node_retain", "node_release", "bump_version", "version_can_bump"):
        need(checked[n] == old[n], "unmodified general primitive " + n)
    old202, new202 = old["u1524_rankn_leaf_command"], checked["u1524_rankn_leaf_command"]
    for begin, end in (("block enable(", "block lookup("), ("block alias_range(", "block bad(")):
        need(old202[old202.index(begin):old202.index(end)] == new202[new202.index(begin):new202.index(end)],
             "whole opcode202 action1/5 blocks unchanged")
    for n, expected in manifest["files"].items():
        need(pin(C.read(HERE / n)) == expected, "entire input reread " + n)
    need(C.read(a.parent) == parent and (HERE / "source-index.json").read_bytes() == manifest_raw,
         "complete parent and input manifest reread")
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "aggregate.hepta").write_text(source)
    report = {"schema": "heptatorch.rankn-leaf-matmul-ad.integrated-source.v2",
        "status": "PASS_COMPLETE_SOURCE_SSA_DAG_ARITY_AND_INVERSE_ONLY", "parent": PARENT,
        "frozen_additive_source": ADDITIVE, "source": pin(source), "functions": len(checked),
        "frozen_additions": len(added), "integration_additions": len(integration),
        "layout_additions": len(layout), "layout_addition_names": sorted(layout),
        "corrected_addition_names": sorted(corrections), "prior3186_source": INTEGRATION_V1,
        "whole_prior3186_source_inverse": True, "layout_whole_inverses": correction_inverses,
        "replaced_original_names": sorted(set(old) & set(replacements)),
        "replaced_addition_names": sorted(set(added) & set(replacements)),
        "all_untouched_original_bodies_unchanged": len(untouched),
        "source_inputs": manifest, "source_manifest": pin(manifest_raw),
        "whole_parent_inverse": True, "whole_specialization_inverses": inverse38,
        "integration_whole_inverses": inverses, "external_calls": dependencies,
        "public_node_unchanged": True, "private_tensor_unchanged": True,
        "graph_edge_census_unchanged": True, "opcode202_actions1_and5_unchanged": True,
        "all_new_and_changed_SSA_blocks_checked": True, "all_call_arities_and_DAG_checked": True,
        "native_built": False, "native_executed": False, "numerical_qualified": False,
        "allocation_failure_atomicity_qualified": False, "full_pytorch_rewrite_complete": False}
    (a.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "source", "functions", "frozen_additions",
         "integration_additions", "replaced_original_names", "replaced_addition_names", "native_executed")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
