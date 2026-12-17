#!/usr/bin/env python3
"""Graft the complete frozen 2975/2986/2990 Half graph layers onto current training."""
import argparse, hashlib, json, re
from pathlib import Path

FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
DONORS = {
    "2975": {"kernels": {"bytes": 61642, "sha256": "29ecf754c3b02f36f734c2e7d9066989f73f58707b37f2c27207ce0e6fbb2bb9"},
             "emission": {"bytes": 16261, "sha256": "ccc73e88bcd289a328257f99b27cc413064f03fa8555017b59514e6db12e8886"}},
    "2986": {"kernels": {"bytes": 63296, "sha256": "ef53c33ca22ff217b53badd028f6bad432f594e73ae069f7d042e0d160390375"},
             "emission": {"bytes": 15363, "sha256": "25449a7a1f37a0f75e4195024b680a17c280a0359c97dfd757ef154df40264e5"}},
    "2990": {"kernels": {"bytes": 26416, "sha256": "f349402475d735ecb10b06d71d6926e6512b00cd3d9b2cb57ea04b1eb3e6e4f6"},
             "emission": {"bytes": 1620, "sha256": "2de69c0d42a96102f4251156d6bb7f83543c0c9dbb6973800b146bd61f1a9cc5"}},
}
CHANGED = ("unary", "binary", "halfclone2806_node_valid", "halfclone2806_chain_check",
           "halfclone2806_step", "halfclone2806_backward", "tensor_row_release",
           "dtype_original_graph_node_release")
GC = ("tensor_row_release", "dtype_original_graph_node_release")

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode("utf-8")
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def partition(raw):
    if isinstance(raw, str):
        raw = raw.encode("utf-8")
    rows = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0].decode() for m in rows}
    need(len(rows) == len(result) == len(re.findall(rb"^fn ", raw, re.M)),
         "every complete unique function")
    return result

def rename(body, old, new):
    before, after = "fn " + old + "(", "fn " + new + "("
    need(body.startswith(before) and body.count(before) == 1, "whole declaration rename")
    result = body.replace(before, after, 1)
    need(result.replace(after, before, 1) == body, "whole declaration inverse")
    return result

def read_donors(directory):
    directory = Path(directory)
    manifest_raw = (directory / "materialization.json").read_bytes()
    manifest = json.loads(manifest_raw)
    need(manifest["source_repository"] == "TrillionniumFoundation/HeptaTorch"
         and manifest["source_ref"] == "9314a19", "exact complete frozen donor origin")
    rows = {}
    for name, binding in manifest["files"].items():
        need(not Path(name).is_absolute() and ".." not in Path(name).parts,
             "ordinary relative donor path")
        raw = (directory / name).read_bytes()
        need(pin(raw) == {k: binding[k] for k in ("bytes", "sha256")}, "whole donor " + name)
        rows[name] = raw
    need(len(rows) == 16, "all sixteen complete original source inputs")
    out = {}
    for stage, fixed in DONORS.items():
        kernels, emission = rows[stage + "/kernels.hepta"], rows[stage + "/emission.json"]
        need(pin(kernels) == fixed["kernels"] and pin(emission) == fixed["emission"],
             "whole fixed donor kernels and complete emission")
        out[stage] = (partition(kernels), json.loads(emission))
    return out, {"manifest": pin(manifest_raw),
                 "files": {n: pin(b) for n, b in sorted(rows.items())}}

def derive(original, donor_directory):
    """Return added functions, replaced functions, and complete multi-stage proof."""
    need(isinstance(original, dict) and set(CHANGED) <= set(original), "complete function mapping")
    before = dict(original)
    need(all(partition(body) == {name: body} for name, body in before.items()),
         "every input mapping is a whole declaration")
    donors, origins = read_donors(donor_directory)
    all_new, stages = {}, []
    current = dict(before)
    forward = {"typedmm_lowrank_half_tensor", "typedmm_lowrank_bf16_tensor",
               "typedmm_lowrank_half_new", "typedmm_lowrank_bf16_new",
               "typedmm_lowrank_half_valid", "typedmm_lowrank_bf16_valid", "typedmm_lowrank_point"}
    need(forward <= set(before), "all seven imported Half/BFloat16 forward helpers")
    protected = {n: b for n, b in before.items() if n.startswith("halfmmad2962_") or n in forward}
    need(len(protected) == 52, "entire current Half matmul45 plus seven forward helpers")
    for stage, prefix, count in (("2975", "halfgraph2914_", 13),
                                  ("2986", "halfscalar2975_", 11)):
        kernels, emission = donors[stage]
        changed, added = emission["changed_functions"], emission["added_functions"]
        need(len(changed) == 7 and len(added) == count and set(kernels) == set(changed) | set(added),
             "complete seven replacements and complete authored addition population")
        need(not set(added) & set(current), "fresh complete donor namespace")
        new = {n: kernels[n] for n in added}
        replacements = {n: kernels[n] for n in changed}
        rebased = []
        # The original donor aliases expose every complete predecessor body.
        # Preserve the complete current unary/binary and matmul-aware GC wrappers.
        for name in changed:
            alias = prefix + "previous_" + name
            need(alias in new, "whole current fallback has original named alias")
            donor_old = rename(kernels[alias], alias, name)
            if name not in ("unary", "binary", *GC):
                need(current[name] == donor_old, "unchanged complete Half graph predecessor " + name)
            elif name in GC and stage == "2975":
                inner = "halfmmad2962_previous_" + name
                need(inner in current and rename(current[inner], inner, name) == donor_old,
                     "original complete Half clone GC is still inside current matmul wrapper")
            elif name in GC:
                old_call = '{"function":"unifiedhalf2876_previous_' + name + '"}'
                new_call = '{"function":"halfgraph2914_previous_' + name + '"}'
                expected = donor_old.replace(old_call, new_call, 1)
                need(donor_old.count(old_call) == 1 and current[name] == expected,
                     "whole elementary GC differs only by the recorded current fallback")
            new[alias] = rename(current[name], name, alias)
            rebased.append({"target": name, "alias": alias, "donor_original": pin(donor_old),
                            "current_original": pin(current[name]), "alias_body": pin(new[alias]),
                            "complete_current_original_preserved": True,
                            "donor_original_equal_current": donor_old == current[name]})
        # The new selector retains the donor's complete node/census/ordered-release
        # checks and delegates every other route through the complete current body.
        for name in GC:
            old_call = '{"function":"unifiedhalf2876_previous_' + name + '"}'
            new_call = '{"function":"' + prefix + "previous_" + name + '"}'
            need(replacements[name].count(old_call) == 1 and new_call not in replacements[name],
                 "one complete GC legacy call specialization")
            replacements[name] = replacements[name].replace(old_call, new_call, 1)
            need(replacements[name].replace(new_call, old_call, 1) == kernels[name],
                 "whole donor GC selector recovered")
        # Reconstruct every original source derivation, including the scalar's
        # private typed record and constant reader whose historical F64 names
        # need not be installed in the current parent.
        original_derivations = []
        for row in emission["complete_original_body_derivations"]:
            name, effective = row["original_name"], row["effective_name"]
            body = kernels[effective]
            need(pin(body) == row["effective"], "whole donor effective derivation")
            for edit in reversed(row["edits"]):
                need(body.count(edit["after"]) == edit["occurrences"], "donor inverse occurrence")
                body = body.replace(edit["after"], edit["before"])
            need(pin(body) == row["original"] and partition(body) == {name: body},
                 "whole historical original source recovered")
            if name not in changed and name in current:
                need(body == current[name], "whole unchanged numeric/physical donor source " + name)
            original_derivations.append({"name": name, "effective": effective,
                                         "original": pin(body), "whole_inverse": True,
                                         "current_body_equal": current.get(name) == body})
        saved = dict(current)
        current.update(replacements)
        current.update(new)
        inverse = dict(current)
        for name in added:
            inverse.pop(name)
        for name in changed:
            alias = prefix + "previous_" + name
            inverse[name] = rename(current[alias], alias, name)
        need(inverse == saved, "whole function map stage inverse")
        need(all(current[n] == b for n, b in protected.items()),
             "all current Half matmul52 remain byte identical")
        all_new.update(new)
        stages.append({"stage": stage, "added": {n: pin(new[n]) for n in added},
                       "replaced": {n: {"before": pin(saved[n]), "after": pin(current[n])} for n in changed},
                       "whole_current_aliases": rebased, "historical_derivations": original_derivations,
                       "complete_predecessor_map_restored": True})
    kernels, emission = donors["2990"]
    target = "halfclone2806_backward"
    added = sorted(set(kernels) - {target})
    need(len(added) == 4 and not set(added) & set(current), "four fresh complete Version helpers")
    alias = "halfgradversion2990_previous_backward"
    need(rename(kernels[alias], alias, target) == current[target]
         and pin(current[target]) == emission["original_target"],
         "entire scalar backward remains the original Version-fix predecessor")
    old = current[target]
    current[target] = kernels[target]
    for name in added:
        current[name] = kernels[name]
        all_new[name] = kernels[name]
    need(rename(current[alias], alias, target) == old, "whole final backward inverse")
    stages.append({"stage": "2990", "added": {n: pin(current[n]) for n in added},
                   "replaced": {target: {"before": pin(old), "after": pin(current[target])}},
                   "complete_predecessor_map_restored": True,
                   "all_five_final_donor_functions_byte_identical": True})
    replacements = {name: current[name] for name in CHANGED}
    need(len(all_new) == 28 and len(current) == len(before) + 28, "28 complete new functions")
    need(all(current[n] == b for n, b in before.items() if n not in CHANGED),
         "all other complete current functions unchanged")
    need(all(current[n] == b for n, b in protected.items()), "whole current Half matmul52 unchanged")
    need(set(current) == set(before) | set(all_new), "no omitted function")
    inverse = dict(current)
    for name in all_new:
        inverse.pop(name)
    inverse.update({name: before[name] for name in CHANGED})
    need(inverse == before, "entire supplied parent function map recovered")
    proof = {"schema": "heptatorch.current-half-elementary-scalar-version-graft.v1",
             "parent_functions": len(before), "functions": len(current),
             "origins": origins, "stages": stages,
             "changed_functions": list(CHANGED), "added_functions": list(all_new),
             "complete_current_parent_map_inverse": True,
             "all_current_half_matmul52_unchanged": True,
             "original_version_fix_requires_grad_seed_shape_and_chain_checks_preserved": True,
             "runtime_executed": False, "runtime_qualified": False}
    return all_new, replacements, proof

def compose(raw, donor_directory):
    before = partition(raw)
    new, replacements, proof = derive(before, donor_directory)
    text = raw.decode()
    for name, body in replacements.items():
        need(text.count(before[name]) == 1, "one complete current source body")
        text = text.replace(before[name], body, 1)
    suffix = "".join(new.values())
    result = (text + suffix).encode()
    inverse = result.decode()
    need(inverse.endswith(suffix), "whole appended source suffix")
    inverse = inverse[:-len(suffix)]
    for name, body in reversed(list(replacements.items())):
        need(inverse.count(body) == 1, "one complete inverse source body")
        inverse = inverse.replace(body, before[name], 1)
    need(inverse.encode() == raw, "every byte of current parent including separators restored")
    proof.update(parent=pin(raw), source=pin(result), entire_parent_bytes_restored=True)
    return result, proof

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--parent", type=Path, required=True)
    p.add_argument("--donors", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    raw = a.parent.read_bytes()
    output, proof = compose(raw, a.donors)
    need(a.parent.read_bytes() == raw, "whole parent unchanged")
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "aggregate.hepta").write_bytes(output)
    (a.output / "emission.json").write_text(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"status": "PASS_COMPLETE_CURRENT_HALF28_GRAFT_SOURCE_ONLY",
                      "parent": proof["parent"], "source": proof["source"],
                      "functions": proof["functions"]}, sort_keys=True))

if __name__ == "__main__":
    main()
