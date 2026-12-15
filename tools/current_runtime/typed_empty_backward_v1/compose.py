#!/usr/bin/env python3
"""Admit real empty gradient objects through 220/221 and typed SGD229."""
import argparse
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from derive import derive, identity, need, once

PARENT = dict(bytes=6862022, sha256="527eb76939c166d30f565ebe4144742f6f0559e1f0d1780783b4533ce1b9437a")
PARENT_FUNCTIONS = 2203
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"')


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete input")
    raw = path.read_bytes()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(before) == fields(path.lstat()) and len(raw) == before.st_size, "stable complete input")
    return raw


def functions(raw, header=True):
    found = list(FUNCTION.finditer(raw))
    bodies = {m[1].decode(): m[0] for m in found}
    need(len(bodies) == len(found), "unique complete function population")
    need((HEADER if header else b"") + b"".join(bodies.values()) == raw, "complete HIA source extent")
    return bodies


def externals(bodies):
    return {m[1].decode() for b in bodies.values() for m in CALL.finditer(b)} - set(bodies)


def check_ssa(body):
    values = re.findall(rb"^  (\w+):\w+ =", body, re.M)
    parameters = [p.split(b":")[0] for row in re.findall(rb"^block \w+\(([^\n]*)\)$", body, re.M)
                  for p in row.split(b",") if p]
    need(len(values + parameters) == len(set(values + parameters)), "complete function SSA uniqueness")
    blocks = {m[1]: len(m[2].split(b",")) if m[2] else 0
              for m in re.finditer(rb"^block (\w+)\(([^\n]*)\)$", body, re.M)}
    need(all(n <= 16 for n in blocks.values()), "unchanged native block argument capacity")
    for line in body.splitlines():
        if line.startswith((b"  jump ", b"  branch ")):
            for m in re.finditer(rb"(\w+)\(([^)]*)\)", line):
                need(m[1] in blocks and blocks[m[1]] == (len(m[2].split(b",")) if m[2] else 0),
                     "complete native branch arity")


def compose(parent):
    paths = [Path(parent).resolve(strict=True), HERE / "compose.py", HERE / "derive.py",
             HERE / "changes.hepta", HERE / "kernels.hepta"]
    inputs = {str(p): read(p) for p in paths}
    raw = inputs[str(paths[0])]
    need(identity(raw) == PARENT, "exact complete IEEE plus read-only parent")
    before = functions(raw)
    need(len(before) == PARENT_FUNCTIONS, "whole parent population")
    changed, added, edits = derive(before)
    need(functions(inputs[str(HERE / "changes.hepta")], False) == changed,
         "checked-in changed HIA equals the complete declared edits")
    need(functions(inputs[str(HERE / "kernels.hepta")], False) == added,
         "checked-in new HIA equals the complete derivation")
    source = HEADER + b"".join(changed.get(name, body) for name, body in before.items())
    source += b"".join(added.values())
    after = functions(source)
    need(len(after) == PARENT_FUNCTIONS + 7 and list(after) == list(before) + list(added),
         "complete original order plus exactly seven explicit helpers")
    need({n for n in before if before[n] != after[n]} == set(changed), "only six declared parent functions changed")
    inverse_bodies = {n: after[n] for n in before}
    for edit in edits:
        if edit["function"] in changed:
            body = after[edit["function"]]
            for item in reversed(edit["replacements"]):
                body = once(body, item["after"].encode(), item["before"].encode())
            need(identity(body) == edit["before"], "complete old function recovered")
            inverse_bodies[edit["function"]] = body
    need(HEADER + b"".join(inverse_bodies.values()) == raw, "complete byte-for-byte parent inverse")
    need(externals(after) == externals(before), "unchanged external runtime dependencies")
    for body in [*changed.values(), *added.values()]:
        check_ssa(body)
    need(all(read(p) == inputs[str(p)] for p in paths), "all complete source inputs unchanged")
    report = dict(schema="heptatorch.typed-empty-backward.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=PARENT, source=identity(source), source_sha256=identity(source)["sha256"],
        functions=len(after), parent_functions=len(before), changed_parent_functions=list(changed),
        unchanged_parent_functions=len(before)-len(changed), added_functions=list(added),
        complete_parent_inverse=True, complete_derived_function_inverses=True, edits=edits,
        new_opcodes=[], existing_opcodes=[220, 221, 229], ua_family_removed=False,
        empty_domain=dict(dtype_ids=[5,6], ranks=[5,64], leaf_numel=0, leaf_storage_bytes=0,
            leaf_offset_bytes=0, positive_contiguous_chain=True, nonzero_geometry_product_limit=262144,
            independent_noAD_seed=True, seed_can_have_zero_remaining_storage=True,
            seed_dtype_and_shape_must_match=True, retain_graph_true_only=True),
        gradient=dict(real_tensor_storage_and_version=True, first_version=1,
            repeated_backward_bumps_existing_gradient_version=True,
            public_retention_clear_and_reclaim_unchanged=True, zero_payload_is_defined_gradient=True),
        sgd=dict(defined_empty_gradient_updates_parameter_version=True, none_gradient_remains_separate=True,
                 original_parameter_gradient_and_ownership_checks_retained=True),
        original_u1555_helpers_unchanged=True, nonempty_admission_and_output_use_original_helpers=True,
        original_empty_view_of_nonempty_leaf_refusal_preserved=True,
        input_files={p: identity(data) for p,data in inputs.items()}, native_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    need(read(args.output / "aggregate.hepta") == source, "whole output readback")
    print(json.dumps({k:report[k] for k in ("status","functions","source","changed_parent_functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
