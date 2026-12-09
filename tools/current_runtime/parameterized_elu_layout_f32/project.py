#!/usr/bin/env python3
"""Repair ELU backward iterator and contribution layout over immutable994."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
REPOSITORY = RUNTIME.parents[1]
ORIGINAL = RUNTIME / "parameterized_elu_f32"
PARENT = "05fb69d8a2ef9e863b9af659fe2acc55a0bdd7746091d4b491543e24f97cfe4d"
TARGET = "native_parameterized_elu_backward"
DESCRIBE = "to_original_incoming_describe"
RESERVE = "scalar_previous_incoming_mark_preserve_targets"
HELPER = "native_parameterized_elu_incoming_layout"
BEFORE = b'call(se,pe,ie,istr,gstr) {"function":"native_parameterized_leaky_phase"}'
AFTER = b'call(se,pe,ie,gstr,istr) {"function":"native_parameterized_leaky_phase"}'
HOOK_BEFORE = b'  branch v33 b1(v0,v1,v2,v8) b2(v0,v1,v2,v3,v8,v11)\n'
HOOK_AFTER = b'''  elu_graph_operation:u64 = const() {"value":66}
  elu_graph_match:bool = compare.eq(v11,elu_graph_operation)
  branch elu_graph_match elu_layout(v0,v1) elu_passthrough(v0,v1,v2,v3,v8,v11,v33)
block elu_layout(elu_s:mutbuf,elu_parent:u64)
  elu_destination:u64 = const() {"value":3856}
  elu_result:u64 = call(elu_s,elu_parent,elu_destination) {"function":"native_parameterized_elu_incoming_layout"}
  ret(elu_result)
block elu_passthrough(elu_ps:mutbuf,elu_pp:u64,elu_pt:u64,elu_pi:u64,elu_pd:u64,elu_po:u64,elu_route:bool)
  branch elu_route b1(elu_ps,elu_pp,elu_pt,elu_pd) b2(elu_ps,elu_pp,elu_pt,elu_pi,elu_pd,elu_po)
'''
RESERVE_BEFORE = b'  v63:bool = compare.eq(v61,v62)\n'
RESERVE_AFTER = b'''  elu_preserve_previous:bool = compare.eq(v61,v62)
  elu_preserve_graph:u64 = const() {"value":66}
  elu_preserve_selected:bool = compare.eq(v61,elu_preserve_graph)
  v63:bool = bool.or(elu_preserve_previous,elu_preserve_selected)
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def read(path, expected=None):
    path = Path(path)
    need(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1,
         "regular single-link source: " + str(path))
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected, "source identity: " + str(path))
    return raw


def contract():
    value = json.loads(read(HERE / "source-contract.json"))
    need(value["schema"] == "heptatorch.parameterized-elu-layout-f32.source-contract.v1"
         and value["parent_source_sha256"] == PARENT
         and value["functions"] == 995
         and value["changed_functions"] == [TARGET, DESCRIBE, RESERVE]
         and value["added_functions"] == [HELPER],
         "exact ELU operand-order and contribution-layout contract")
    return value


def original():
    path = ORIGINAL / "project.py"
    raw = read(path, contract()["original_project_sha256"])
    spec = importlib.util.spec_from_file_location("elu_layout_original994", path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def verify_inputs(repository=REPOSITORY):
    need(repository == REPOSITORY and __debug__ and not sys.flags.optimize,
         "exact repository and enabled assertions")
    c = contract()
    values = original().verify_inputs(repository)
    for path, expected in (
        (ORIGINAL / "project.py", c["original_project_sha256"]),
        (ORIGINAL / "backward.hepta", c["original_backward_sha256"]),
        (HERE / "backward.hepta", c["replacement_backward_sha256"]),
        (HERE / "incoming_layout.hepta", c["incoming_layout_sha256"]),
        (HERE / "source-contract.json", None),
        (HERE / "project.py", None),
    ):
        values[path] = read(path, expected)
    return values


def construct(parent):
    c = contract()
    need(sha(parent) == PARENT, "complete immutable original994 source")
    module = original()
    before = read(ORIGINAL / "backward.hepta", c["original_backward_sha256"])
    after = read(HERE / "backward.hepta", c["replacement_backward_sha256"])
    need(before.count(BEFORE) == 1 and before.replace(BEFORE, AFTER, 1) == after,
         "one exact ELU phase argument-order change")
    old = module.bodies(parent)
    need(len(old) == 994 and old[TARGET] == before and parent.count(before) == 1,
         "complete original backward body")
    describe_before = old[DESCRIBE]
    need(describe_before.count(HOOK_BEFORE) == 1, "unique incoming-description branch")
    describe_after = describe_before.replace(HOOK_BEFORE, HOOK_AFTER, 1)
    reserve_before = old[RESERVE]
    need(reserve_before.count(RESERVE_BEFORE) == 1, "one owned-contribution preserve-target predicate")
    reserve_after = reserve_before.replace(RESERVE_BEFORE, RESERVE_AFTER, 1)
    helper = read(HERE / "incoming_layout.hepta", c["incoming_layout_sha256"])
    need(set(module.bodies(b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n" + helper)) == {HELPER},
         "one private ELU contribution-layout helper")
    need(parent.endswith(b"\n") and helper.endswith(b"\n"), "stable source joining")
    candidate = parent.replace(before, after, 1).replace(describe_before, describe_after, 1)
    candidate = candidate.replace(reserve_before, reserve_after, 1) + helper
    current = module.bodies(candidate)
    need(set(current) == set(old) | {HELPER} and len(current) == 995 and
         {name for name in old if old[name] != current[name]} == {TARGET, DESCRIBE, RESERVE},
         "all991 other functions remain identical; one private helper is added")
    need(candidate.count(after) == 1 and candidate.count(describe_after) == 1 and
         candidate.endswith(helper) and
         candidate[:-len(helper)].replace(after, before, 1).replace(describe_after, describe_before, 1)
         .replace(reserve_after, reserve_before, 1) == parent,
         "byte-exact whole-source inverse to original994")
    need(sha(candidate) == c["source_sha256"], "sealed ELU layout successor")
    proof = dict(
        schema="heptatorch.parameterized-elu-layout-f32.source.v1",
        status="SOURCE_CHECKED_NATIVE_NOT_RUN", source_sha256=sha(candidate),
        parent_source_sha256=PARENT, functions=995, changed_functions=[TARGET, DESCRIBE, RESERVE],
        unchanged_functions=991, added_functions=[HELPER],
        whole_source_inverse_verified=True, whole_body_inverse_verified=True,
        backward_operand_order=["incoming_gradient", "saved_input"],
        contribution_layout_operand_order=["incoming_gradient", "saved_input"],
        contribution_storage_kind=2, other_graph_operations_unchanged=True,
        original_backward_sha256=sha(before), replacement_backward_sha256=sha(after),
        native_execution_performed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False,
    )
    return candidate, proof


def admit(parent, candidate):
    """The same complete-source admission used by execution and negative controls."""
    expected, proof = construct(parent)
    need(candidate == expected, "complete ELU layout candidate")
    return proof


def apply_extension(parent):
    watched = verify_inputs()
    candidate, _ = construct(parent)
    need(all(read(path) == raw for path, raw in watched.items()),
         "all original and successor source inputs remain unchanged")
    return candidate


def project(fixed858):
    return apply_extension(original().project(fixed858))


def verify(fixed858, candidate):
    module = original()
    parent = module.project(fixed858)
    expected, proof = construct(parent)
    need(expected == candidate, "complete ELU layout candidate")
    ancestry = module.verify(fixed858, parent)
    need(ancestry["complete_source_inverse_chain_verified"], "original858-to994 ancestry")
    proof.update(inherited994_source_proof=ancestry,
                 complete_source_inverse_chain_verified=True)
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-source", type=Path, required=True,
                        help="Exact immutable original994 aggregate; all original source pins are checked.")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    parent = read(args.original_source, PARENT)
    source = apply_extension(parent)
    _, proof = construct(parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "projection.json").write_text(json.dumps(proof, indent=2, sort_keys=True) + "\n")
    subprocess.run([sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
                    "--runtime", str(args.output / "aggregate.hepta"),
                    "--name", "parameterized-elu-layout-f32", "--prefix", "elulayout",
                    "--output", str(args.output / "source")], check=True)
    print(json.dumps(proof, sort_keys=True))


if __name__ == "__main__":
    main()
