#!/usr/bin/env python3
"""Compose exact2479 retained gradients with the complete fixed2474 F64 AD donor.

Only the donor's previous tensor-row-release alias is rebound.  The complete
2479 parent and 2474 donor both have independent byte-for-byte inverse proofs.
This source-only operation neither runs numerical work nor qualifies a runtime.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=7829926, sha256="272af636ae412874c6c41cc2c82e5906ea9aea533776af1af1685ed3f5f18aff")
COMMON = dict(bytes=7754152, sha256="76a718ad65646b20dc175be2cc4d06cfb8ad72046e9493123446ccb61499e211")
DONOR = dict(bytes=7843382, sha256="3435959efc0b3b5392e8c54320e90ad9826bdaec624ac2e5ee0cfa438afb2643")
CHECKER_SHA = "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def validate_blocks(h, authored, after):
    for name, body in authored.items():
        h.check_function(name, body)
        h.need(all(m[1].decode() in after for m in h.CALL.finditer(body)),
               "all new and rebound direct callees resolve: " + name)
        edges = {}
        for block in re.split(rb"(?=^block )", body, flags=re.M)[1:]:
            lines = block.splitlines()
            head = re.fullmatch(rb"block (\w+)\(([^\n]*)\)", lines[0])
            h.need(head is not None, "whole block declaration")
            label = head[1]
            known = {x.split(b":")[0] for x in head[2].split(b",") if x}
            edges[label] = set()
            ended = False
            for line in lines[1:]:
                if line == b"end":
                    continue
                h.need(not ended, "no instructions after a terminator")
                if line.startswith(b"  ret("):
                    uses = re.findall(rb"\b[A-Za-z_]\w*\b", line.split(b"(", 1)[1])
                    ended = True
                elif line.startswith(b"  jump "):
                    uses = [x for part in re.findall(rb"\(([^()]*)\)", line)
                            for x in part.split(b",") if x]
                    ended = True
                    edges[label].update(re.findall(rb"(\w+)\([^()]*\)", line))
                elif line.startswith(b"  branch "):
                    uses = [line.split()[1]] + [x for part in re.findall(rb"\(([^()]*)\)", line)
                                                for x in part.split(b",") if x]
                    ended = True
                    edges[label].update(re.findall(rb"(\w+)\([^()]*\)", line))
                else:
                    m = re.fullmatch(rb"  (\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (.*))?", line)
                    h.need(m is not None, "whole instruction syntax")
                    uses = [x for x in m[4].split(b",") if x]
                h.need(all(x in known for x in uses), "every SSA use is block-local: " + name)
                if not ended:
                    known.add(m[1])
            h.need(ended, "each native block terminates")
        visited, pending = set(), [re.search(rb"entry\((\w+)\)", body)[1]]
        while pending:
            label = pending.pop()
            if label not in visited:
                visited.add(label)
                pending.extend(edges[label])
        h.need(visited == set(edges), "all native blocks are reachable: " + name)


def compose(parent):
    checker = HERE / "source-checker.py"
    if identity(checker.read_bytes())["sha256"] != CHECKER_SHA:
        raise ValueError("complete frozen HIA source checker")
    h = module(checker, "combined2504_fixed_source_checker")
    inputs = {}

    def capture(path):
        path = Path(path).resolve(strict=True)
        raw = h.read(path)
        pin = identity(raw)
        h.need(inputs.setdefault(str(path), pin) == pin, "complete stable input")
        return raw

    parent_raw = capture(parent)
    h.need(identity(parent_raw) == PARENT, "exact complete2479 parent source")
    for path in sorted(HERE.rglob("*")):
        h.need(not path.is_symlink(), "ordinary immutable composition input")
        if path.is_file() and "__pycache__" not in path.parts:
            capture(path)
    plan = json.loads(capture(HERE / "composition.json"))
    h.need(plan["parent"] == PARENT and plan["common"] == COMMON and plan["donor"] == DONOR,
           "exact complete three-image composition contract")
    donor_path = HERE / "donor-emit.py"
    h.need(identity(capture(donor_path)) == plan["donor_emitter"], "complete frozen2474 donor emitter")
    before = h.functions(parent_raw)
    h.need(len(before) == 2479, "whole parent function census")
    retained_added = plan["retained_added_functions"]
    aliases = plan["retained_previous_aliases"]
    h.need(len(retained_added) == len(set(retained_added)) == 30 and len(aliases) == 9,
           "exact retained projection census")

    # Restore the complete2449 common ancestor from the fixed2479 source.
    common_raw = parent_raw
    original_retained = {}
    for name, alias in aliases.items():
        h.need(alias in retained_added, "every retained alias belongs to the removed suffix")
        old = h.once(before[alias], ("fn " + alias + "(").encode(), ("fn " + name + "(").encode())
        original_retained[name] = old
        common_raw = h.once(common_raw, before[name], old)
    for name in retained_added:
        common_raw = h.once(common_raw, before[name], b"")
    h.need(identity(common_raw) == COMMON, "complete2479-to2449 source projection")
    common_functions = h.functions(common_raw)
    h.need(len(common_functions) == 2449 and set(before) - set(common_functions) == set(retained_added),
           "all common and retained function identities")

    donor_emit = module(donor_path, "combined2504_frozen_donor_emitter")
    donor_raw, donor_kernels, donor_proof = donor_emit.generate(common_raw)
    h.need(identity(donor_raw) == DONOR and donor_proof["complete_parent_inverse"],
           "full2474 donor regenerated from complete2449")
    donor_functions = h.functions(donor_raw)
    wrapped = list(donor_emit.WRAPPED)
    added = [name for name in donor_functions if name not in common_functions]
    h.need(len(donor_functions) == 2474 and len(wrapped) == len(set(wrapped)) == 9 and len(added) == 25,
           "complete original2474 wrapper and new-function census")
    h.need(not set(added) & set(before), "new donor namespace is unassigned in2479")
    common_changes = {name for name in common_functions if before[name] != common_functions[name]}
    h.need(common_changes & set(wrapped) == {"tensor_row_release"}, "only the proved release overlap")

    rebound = "f64ad_previous_tensor_row_release"
    replacements = {name: donor_functions[name] for name in added}
    for name in wrapped:
        alias = "f64ad_previous_" + name
        old = h.once(donor_functions[alias], ("fn " + alias + "(").encode(), ("fn " + name + "(").encode())
        h.need(old == common_functions[name], "every complete original donor alias inverse")
        if name != "tensor_row_release":
            h.need(old == before[name], "every other donor alias is exact2479")
    replacements[rebound] = h.once(before["tensor_row_release"], b"fn tensor_row_release(",
                                 b"fn f64ad_previous_tensor_row_release(")
    suffix = b"".join(replacements[name] for name in added)
    source = parent_raw
    for name in wrapped:
        source = h.once(source, before[name], donor_functions[name])
    source += suffix
    after = h.functions(source)
    h.need(len(after) == 2504 and set(after) == set(before) | set(added), "complete combined2504 census")
    h.need(all(after[name] == before[name] for name in before if name not in wrapped),
           "all other2479 functions are byte-identical")
    h.need(all(after[name] == donor_functions[name] for name in added if name != rebound),
           "all other original2474 new functions are byte-identical")

    restored_parent = source[:-len(suffix)]
    for name in reversed(wrapped):
        restored_parent = h.once(restored_parent, donor_functions[name], before[name])
    h.need(restored_parent == parent_raw, "complete2479 source inverse")

    projected_donor = source
    for name in aliases:
        if name != "tensor_row_release":
            projected_donor = h.once(projected_donor, before[name], original_retained[name])
    for name in retained_added:
        projected_donor = h.once(projected_donor, before[name], b"")
    projected_donor = h.once(projected_donor, replacements[rebound], donor_functions[rebound])
    h.need(projected_donor == donor_raw, "complete2474 donor projection including original release alias")

    authored = {**{name: donor_functions[name] for name in wrapped}, **replacements}
    h.need(h.external(before) == h.external(after), "no new external native dependency")
    validate_blocks(h, authored, after)
    dependencies, pending = set(authored), list(authored)
    while pending:
        for match in h.CALL.finditer(after[pending.pop()]):
            name = match[1].decode()
            if name in after and name not in dependencies:
                dependencies.add(name)
                pending.append(name)
    for path, expected in inputs.items():
        h.need(identity(h.read(path)) == expected, "whole source input unchanged after full composition")
    kernels = b"".join(authored.values())
    proof = dict(schema="heptatorch.f64-autograd-retained2504.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=identity(parent_raw), source=identity(source), kernels=identity(kernels),
        parent_functions=2479, functions=len(after), changed_parent_functions=wrapped, added_functions=added,
        complete_parent_inverse=True, complete_common_2449_projection=True, complete_donor_2474_projection=True,
        complete_donor_regeneration=True, common=COMMON, donor=DONOR, original_donor_emission=donor_proof,
        unchanged_parent_functions=len(before)-len(wrapped), only_common_changed_function="tensor_row_release",
        rebound_alias=dict(name=rebound, original_donor=identity(donor_functions[rebound]),
                           combined=identity(replacements[rebound]), parent_body=identity(before["tensor_row_release"]),
                           complete_current_parent_body_inverse=True),
        complete_transitive_dependency_identities={name:identity(after[name]) for name in sorted(dependencies)},
        unchanged_external_dependencies=sorted(h.external(before)), new_external_dependencies=[],
        native_blocks_and_callees_validated=True, all_block_local_uses_bound=True,
        partition_units_not_inferred=True, native_executed=False, torch_executed=False,
        parent_native_acceptance_inherited=False, runtime_qualified=False,
        default_runtime_changed=False, full_pytorch_rewrite_complete=False, inputs=inputs)
    return source, kernels, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, kernels, proof = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "kernels.hepta").write_bytes(kernels)
    (args.output / "source-admission.json").write_text(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k:proof[k] for k in ("status","functions","source","complete_parent_inverse", "complete_donor_2474_projection")}))


if __name__ == "__main__":
    main()
