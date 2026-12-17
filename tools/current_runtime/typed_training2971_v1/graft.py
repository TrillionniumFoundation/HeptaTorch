#!/usr/bin/env python3
"""Preserve the complete typed training runtime while extending public command58."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

PARENT = {"bytes": 9680608, "sha256": "4836bfe73403e3cbd3e46d7f0310d54a0ccf8853095d59b5b79a25421d329441"}
DONOR_PARENT = {"bytes": 9482881, "sha256": "a570c2f9dcb71bb73c7267c05bf65973a8a4f93d492b731143e452795d8e990f"}
DONOR = {"bytes": 9511653, "sha256": "641993b6bb66c198814ef2cd96a6dccf76be2cf0ebff7339a82c89d6133dc786"}
FUNCTION = re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \([^\n]*\n[\s\S]*?^end\n', re.M)
CALL = re.compile(r'call\(([^\n]*)\) \{"function":"([^"]+)"\}')
ADDED = tuple("f64partial2850_" + name for name in (
    "retain", "check", "unary", "choose_left", "count", "inputs", "matmul", "execute", "previous_partial_command"))
EXTERNAL = {"cg_putw": 3, "rng_next": 1, "rng_next64": 1, "rng_restore": 3, "rng_seed": 2,
            "rng_unit32": 1, "rng_unit64": 1, "round_bf16": 1, "round_f16": 1}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode("ascii")
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def functions(source, count):
    matches = list(FUNCTION.finditer(source))
    result = {match[1]: match[0] for match in matches}
    need(len(matches) == len(result) == len(re.findall(r'^fn ', source, re.M)) == count,
         "complete unique function population")
    return result


def rename(body, old, new):
    before, after = "fn " + old + "(", "fn " + new + "("
    need(body.startswith(before) and body.count(before) == 1, "whole declaration rename")
    return body.replace(before, after, 1)


def generate(parent_raw, donor_parent_raw, donor_raw, checker):
    need(pin(parent_raw) == PARENT, "complete fixed2962 training parent")
    need(pin(donor_parent_raw) == DONOR_PARENT, "complete fixed2850 donor ancestor")
    need(pin(donor_raw) == DONOR, "complete fixed2859 partial-backward donor")
    parent, donor_parent, donor = (raw.decode("ascii") for raw in (parent_raw, donor_parent_raw, donor_raw))
    old = functions(parent, 2962)
    ancestor = functions(donor_parent, 2850)
    take = functions(donor, 2859)
    changed = [name for name in ancestor if take.get(name) != ancestor[name]]
    added = {name: body for name, body in take.items() if name not in ancestor}
    need(changed == ["partial_command"] and tuple(added) == ADDED,
         "exact original one-function and nine-helper donor delta")
    need(not (set(added) & set(old)), "fresh partial-backward helper namespace")
    alias = "f64partial2850_previous_partial_command"
    preserved = rename(take[alias], alias, "partial_command")
    need(preserved == ancestor["partial_command"] == old["partial_command"],
         "complete donor ancestor equals current public partial command")
    suffix = "".join(added.values())
    need(donor.endswith(suffix), "complete ordered donor helper suffix")
    donor_inverse = donor[:-len(suffix)].replace(take["partial_command"], preserved, 1)
    need(donor_inverse.encode("ascii") == donor_parent_raw, "entire original donor ancestor inverse")

    # The only directly called existing implementation with a different body
    # is the current seed. Its leaf-Version correction remains intact. The new
    # partial retain and root seed call sites copy nonleaf tensors.
    direct = set().union(*(set(callee for _, callee in CALL.findall(body))
                          for body in [take["partial_command"], *added.values()])) - set(added)
    need(all(name in old for name in direct), "all original donor calls resolved in current runtime")
    different = sorted(name for name in direct if ancestor.get(name) != old[name])
    need(different == ["f64ad_seed"], "only the preserved current seed differs among direct donor calls")
    need(rename(old["f64seedversion_original_seed"], "f64seedversion_original_seed", "f64ad_seed")
         == ancestor["f64ad_seed"], "complete original seed is preserved by current runtime")
    need(parent.count(old["partial_command"]) == 1, "unique whole public command replacement")
    result = parent.replace(old["partial_command"], take["partial_command"], 1) + suffix
    current = functions(result, 2971)
    inverse = result[:-len(suffix)].replace(current["partial_command"], preserved, 1)
    need(inverse.encode("ascii") == parent_raw, "entire current2962 source inverse")
    need(all(current[name] == body for name, body in old.items() if name != "partial_command"),
         "all2961 unchanged original functions retained byte for byte")
    need(FUNCTION.sub("", result) == FUNCTION.sub("", parent), "complete nonfunction envelope retained")
    need(all(current[name] == take[name] for name in ["partial_command", *ADDED]),
         "all ten imported function bodies match original donor exactly")

    arities = {match[1]: len(match[2].split(",")) if match[2] else 0 for match in FUNCTION.finditer(result)}
    arities.update(EXTERNAL)
    edges = {name: {callee for _, callee in CALL.findall(body)} for name, body in current.items()}
    need(set().union(*edges.values()) - current.keys() == set(EXTERNAL), "same nine native external functions")
    calls = 0
    for name, body in current.items():
        checker.check_function(name, body.encode("ascii"))
        for arguments, callee in CALL.findall(body):
            need(callee in arities and arities[callee] == (len(arguments.split(",")) if arguments else 0),
                 "complete native call arity " + name + " -> " + callee)
            calls += 1
    active, done = set(), set()

    def visit(name):
        need(name not in active, "whole acyclic native call graph " + name)
        if name in done:
            return
        active.add(name)
        for callee in sorted(edges[name] & current.keys()):
            visit(callee)
        active.remove(name)
        done.add(name)

    for name in current:
        visit(name)
    report = {
        "schema": "heptatorch.typed-training-partial2971.source.v1",
        "status": "PASS_COMPLETE_COMPOSED_SOURCE_ONLY",
        "parent": PARENT, "donor_parent": DONOR_PARENT, "donor": DONOR,
        "source": pin(result), "functions": 2971, "parent_functions": 2962,
        "changed_functions": ["partial_command"], "added_functions": list(ADDED),
        "complete_original_aliases": {"partial_command": alias},
        "complete_parent_inverse": True, "complete_donor_parent_inverse": True,
        "unchanged_parent_functions": 2961, "byte_identical_imported_function_bodies": 10,
        "whole_native_callgraph_acyclic": True, "all_native_call_arities_valid": True,
        "all_function_SSA_and_block_arities_checked": True, "native_calls_checked": calls,
        "exact_current_direct_dependencies": sorted(direct - {"f64ad_seed"}),
        "preserved_current_direct_dependencies": {"f64ad_seed": pin(old["f64ad_seed"])},
        "preserved_all_command57_and_half_view_layout_version_functions": True,
        "native_executed": False, "runtime_qualified": False,
        "numerical_qualification_transferred": False, "full_pytorch_rewrite_complete": False,
    }
    delta = take["partial_command"] + suffix
    return result.encode("ascii"), report, delta.encode("ascii")


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--donor-parent", type=Path, required=True)
    parser.add_argument("--donor", type=Path, required=True)
    parser.add_argument("--checker", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(pin(args.checker.read_bytes())["sha256"] == "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7",
         "whole fixed original source checker")
    spec = importlib.util.spec_from_file_location("training_partial_source_checker", args.checker)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    source, report, delta = generate(args.parent.read_bytes(), args.donor_parent.read_bytes(), args.donor.read_bytes(), checker)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "complete-delta.hepta").write_bytes(delta)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions", "complete_parent_inverse")}))


if __name__ == "__main__":
    main()
