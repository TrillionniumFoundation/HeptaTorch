#!/usr/bin/env python3
"""Complete-source spatial log-softmax correction; no numeric qualification transfer."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=11667462, sha256="1a4f15c7c51bbdafbb85e34513c2f68e99bf1b2f2cc927543079d4ec36f6f682")
PARENT_PROOF = dict(bytes=60630, sha256="8a6c810386434093290242fa835015868fcc1a94cc5c078e85a169bc3fdcce1b")
PREFIX = "classndlog3613_"
WRAPPED = ("softmax_group", "softmax_forward_group", "back_softmax_group")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path); a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink == 1,
         "ordinary single-link source: " + str(path))
    raw = path.read_bytes(); b = path.lstat()
    need(len(raw) == a.st_size and all(getattr(a, k) == getattr(b, k) for k in
         ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "whole stable physical source: " + str(path))
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


def source_inputs():
    raw = read(HERE / "source-lock.json"); lock = json.loads(raw)
    need(lock["schema"] == "heptatorch.class-index-spatial-logmath.complete-source-lock.v2", "source lock schema")
    previous_lock = json.loads(read(HERE / "basis-nd3613/source-lock.json"))
    previous = {"basis-nd3613/" + n for n in set(previous_lock["files"]) | {"source-lock.json"}}
    expected = previous | {"emit.py", "graft.py", "compose.py", "contract.json",
        "parent3613-source-admission.json", "composer-inverse.json",
        "official-SoftMaxKernel.cpp", "official-LogSoftmaxKernelImpl.h"}
    need(set(lock["files"]) == expected, "complete 13 previous and 8 new source inputs")
    result = {"source-lock.json": raw}
    for name in sorted(expected):
        content = read(HERE / name)
        need(pin(content) == lock["files"][name], "whole source pin: " + name)
        result[name] = content
    return result


def verify_composer_inverse():
    original = read(HERE / "basis-nd3613/compose.py")
    current = read(HERE / "compose.py")
    record = json.loads(read(HERE / "composer-inverse.json"))
    need(pin(original) == record["original"] and pin(current) == record["derived"],
         "whole original and derived composer pins")
    recovered = current.decode()
    for edit in reversed(record["edits"]):
        need(recovered.count(edit["after"]) == edit["occurrences"], "complete composer inverse occurrence")
        recovered = recovered.replace(edit["after"], edit["before"])
    need(recovered.encode() == original, "whole original N-D composer inverse")
    return dict(original=pin(original), derived=pin(current), edits=len(record["edits"]), complete_inverse=True)

def generate(parent):
    composer_inverse = verify_composer_inverse()
    need(pin(parent) == PARENT, "complete immutable structural3613 parent")
    proof_raw = read(HERE / "parent3613-source-admission.json")
    need(pin(proof_raw) == PARENT_PROOF, "complete actual parent source proof")
    parent_proof = json.loads(proof_raw)
    need(parent_proof["source"] == PARENT and parent_proof["functions"] == 3613 and
         parent_proof["all_inputs_unchanged"] is True and
         parent_proof["status"] == "PASS_COMPLETE_CLASS_INDEX_SPATIAL_SOURCE_ONLY",
         "original parent source identity; numerical failure is retained separately")
    base = HERE / "basis-nd3613"
    G = load(base / "compose.py", "nd_original_source_composer")
    original_source_inputs = G.source_inputs()
    C = load(base / "basis-call-checker.py", "nd_log_original_calls")
    S = load(base / "basis-source-checker.py", "nd_log_original_ssa")
    A = load(base / "basis-ssa-slot-checker.py", "nd_log_original_slots")
    B = load(base / "basis-dense-builder.py", "nd_log_original_dense")
    E = load(HERE / "emit.py", "nd_log_emit")
    I = load(HERE / "graft.py", "nd_log_integrate")
    text = parent.decode(); old = C.functions(text)
    need(len(old) == 3613 and PREFIX not in text, "complete3613 census and fresh namespace")
    # Recover the whole original corrected3595 input, then run all original N-D
    # composition, dense, SSA, ABI, inverse and nineteen corruption controls.
    original_added = {n: b for n, b in old.items() if n.startswith(G.PREFIX)}
    need(len(original_added) == 18, "all twelve N-D kernels and six aliases")
    old_suffix = "".join(original_added[n] for n in sorted(original_added))
    need(text.endswith(old_suffix), "whole exact original N-D suffix")
    grandparent = text[:-len(old_suffix)]
    for name in reversed(G.WRAPPED):
        alias_name = G.PREFIX + "previous_" + name
        alias = old[alias_name]
        old_declaration = "fn " + alias_name + "("
        need(alias.count(old_declaration) == 1, "complete unique prior alias declaration")
        original = alias.replace(old_declaration, "fn " + name + "(", 1)
        need(grandparent.count(old[name]) == 1, "complete old wrapper occurrence")
        grandparent = grandparent.replace(old[name], original, 1)
    grandparent = grandparent.encode()
    regenerated, original_source_proof, original_functions = G.generate(grandparent)
    need(regenerated == parent and original_functions == old, "whole original N-D producer replay")
    original_controls = G.negative_controls(grandparent, parent, old)
    need(len(original_controls) == 19, "all original N-D controls actually reexecuted")
    new = C.functions("".join(E.generate_core()))
    replaced, changes = I.derive(old)
    need(len(new) == 5 and all(n.startswith(PREFIX) for n in new), "all five spatial math helpers")
    need(set(replaced) == set(WRAPPED), "only three complete math entry bodies")
    candidate = text
    for name in WRAPPED:
        need(candidate.count(old[name]) == 1, "one entire replacement body")
        candidate = candidate.replace(old[name], replaced[name], 1)
    suffix = "".join(new[n] for n in sorted(new))
    candidate += suffix
    current = C.functions(candidate)
    need(len(current) == 3618 and set(current) == set(old) | set(new), "all3618 unique functions")
    dense = B.parse_source(candidate.encode())
    need(dense["functions"] == 3618 and {n: b.decode() for n, b in dense["definitions"].items()} == current,
         "original dense parser consumes every candidate byte")
    for name in sorted(set(old) - set(WRAPPED)):
        need(current[name] == old[name], "every other whole original function: " + name)
    highest = 0
    for name, body in sorted(current.items()):
        S.check_function(name, body.encode()); slot = A.highest_slot(body.encode())
        need(slot <= 2047, "unchanged native SSA ceiling: " + name); highest = max(highest, slot)
    external = C.check_calls(old, current)
    recovered = candidate[:-len(suffix)]
    need(candidate.endswith(suffix), "complete new source suffix")
    for name in reversed(WRAPPED):
        body = replaced[name]
        for edit in reversed(changes[name]):
            need(body.count(edit["after"]) == edit["occurrences"], "whole body inverse occurrence")
            body = body.replace(edit["after"], edit["before"])
        need(body == old[name], "entire original arithmetic function inverse")
        need(recovered.count(replaced[name]) == 1, "whole unique inverse candidate")
        recovered = recovered.replace(replaced[name], body, 1)
    need(recovered.encode() == parent, "complete original3613 source inverse")
    protected = ("record", "record_body", "saved_create", "graph_saved_check",
        "release_backward_saved_body", "incoming_describe", "gadd",
        "partial_apply_node", "partial_check_node", "gradient_direct", "softmax",
        "cross_entropy_probs", "command", "classweight3471_backward",
        "native_softmax_backward_add_f32")
    for name in protected:
        need(current[name] == old[name], "complete generic and corrected-NaN function preserved")
    need(all(current[n] == old[n] for n in original_added), "all18 N-D predecessor functions preserved")
    for name, raw in original_source_inputs.items():
        need(G.read(base / name) == raw, "every whole original source remains unchanged")
    proof = dict(parent=PARENT, parent_source_proof=PARENT_PROOF,
        complete_original_parent_source_proof=parent_proof,
        complete_original_ND_producer_replay=original_source_proof,
        complete_original_ND_negative_controls=original_controls,
        whole_parent_inverse=True, complete_dense_source_envelope=True,
        candidate=pin(candidate), functions=3618, parent_functions=3613,
        all3618_original_SSA_checks=True, original_SSA_ceiling=2047,
        highest_SSA_slot=highest, original_max_block_arguments=16,
        dense_envelope={k: dense[k] for k in ("functions", "blocks", "instructions")},
        added={n: pin(b) for n, b in sorted(new.items())},
        replacements={n: dict(original=pin(old[n]), candidate=pin(replaced[n]), edits=changes[n]) for n in WRAPPED},
        unchanged_original_functions=3610, complete_call_ABI_and_DAG=external,
        all18_original_ND_functions_unchanged=True,
        unchanged_generic_and_prior_NaN_functions={n: pin(current[n]) for n in protected},
        composer_inverse=composer_inverse, original192_reference_changed=False,
        original192_comparison_policy_changed=False, numerical_qualification_transferred=False,
        spatial_input_ranks=[3,4], class_axis=1, dtype="F32", process_memory_accessed=False,
        nonlast_maximum_initial_bits="ff800000", maximum_ignores_unordered_inputs=True,
        sum_class_order_unchanged=True, full_eight_spatial_exp_lanes_and_scalar_tail=True,
        vector_logarithm_including_tail=True, backward_fused_subtraction=True)
    return candidate.encode(), proof, current


def verify_candidate(parent, candidate):
    expected, proof, _ = generate(parent)
    need(candidate == expected, "entire declared weighted candidate source")
    return proof


def negative_controls(parent, candidate, current):
    expected, _, _ = generate(parent); controls = []
    def reject(name, p, c):
        try:
            need(pin(p) == PARENT, "whole original3613 parent")
            need(c == expected, "whole spatial math candidate")
        except ValueError as error:
            controls.append(dict(name=name, status="REJECTED", error=str(error)))
        else:
            raise ValueError("corrupt full source accepted: " + name)
    def change(name, function, before, after):
        body = current[function]
        need(before in body and before != after, "actual full corruption target: " + name)
        reject(name, parent, candidate.replace(body.encode(), body.replace(before, after, 1).encode(), 1))
    reject("whole_parent_corrupted", parent[:-1] + b"X", candidate)
    change("old_NLL_vjp_changed", "classnd3595_backward", '"function":"gadd"', '"function":"terror"')
    change("old_probability_branch_changed", "cross_entropy_probs",
        '"function":"classnll3410_probability_rank1"', '"function":"classnll3410_previous_cross_entropy_probs"')
    change("prior_NaN_sum_changed", "native_softmax_backward_add_f32",
        '"function":"native_softmax_exact_add"', '"function":"addf"')
    change("rank_domain_broadened", PREFIX+"eligible", '{"value":3}', '{"value":2}')
    change("operation_guard_removed", PREFIX+"eligible", '{"value":21}', '{"value":20}')
    change("class_axis_changed", PREFIX+"eligible", '{"value":1}', '{"value":2}')
    change("vector_lane_width_changed", PREFIX+"lane", '{"value":8}', '{"value":4}')
    change("max_initial_value_changed", PREFIX+"forward", '{"value":4286578688}', '{"value":0}')
    change("exp_lane_policy_removed", PREFIX+"forward", '"function":"native_softmax_exact_exp"', '"function":"expf"')
    change("sum_payload_policy_removed", PREFIX+"forward", '"function":"native_softmax_exact_add"', '"function":"addf"')
    change("vector_log_tail_removed", PREFIX+"forward", '"function":"native_logsoftmax_log_positive"', '"function":"logf"')
    change("backward_fusion_removed", PREFIX+"backward_value", '"function":"classnll3410_log_fnma"', '"function":"native_softmax_exact_mul"')
    change("old_backprop_fallback_removed", PREFIX+"backward_exp", '"function":"classnll3410_log_exp_payload"', '"function":"expf"')
    reject("complete_spatial_helper_missing", parent, candidate.replace(current[PREFIX+"forward"].encode(), b"", 1))
    B = load(HERE / "basis-nd3613/basis-dense-builder.py", "nd_log_dense_negative")
    at = candidate.index(current[PREFIX+"eligible"].encode())
    damaged = candidate[:at] + b"\n" + candidate[at:]
    try:
        B.parse_source(damaged)
    except ValueError as error:
        need("unparsed HIA top-level bytes" in str(error), "original dense parser rejects extra bytes")
        controls.append(dict(name="unparsed_top_level_separator", status="REJECTED", error=str(error)))
    else:
        raise ValueError("original dense parser accepted undeclared bytes")
    need(len(controls) == 16, "all sixteen new source controls")
    return controls


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "invoke Python -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--parent", type=Path); group.add_argument("--parent-gzip", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    inputs = source_inputs()
    parent_path = arguments.parent or arguments.parent_gzip
    parent_raw = read(parent_path)
    parent = gzip.decompress(parent_raw) if arguments.parent_gzip else parent_raw
    candidate, proof, current = generate(parent)
    controls = negative_controls(parent, candidate, current)
    arguments.output.mkdir(parents=True, exist_ok=False)
    out = arguments.output / "aggregate.hepta"
    with out.open("xb") as stream:
        stream.write(candidate)
    need(read(out) == candidate, "complete candidate physical readback")
    need(read(parent_path) == parent_raw, "complete parent input unchanged")
    for name, raw in inputs.items():
        need(read(HERE / name) == raw, "all complete source inputs unchanged")
    report = dict(schema="heptatorch.class-index-spatial-logmath.source.v2",
        status="PASS_COMPLETE_SPATIAL_LOGSOFTMAX_SOURCE_CORRECTION_ONLY", source=pin(candidate),
        functions=3618, proof=proof, negative_controls=controls,
        source_inputs={n: pin(b) for n, b in sorted(inputs.items())},
        parent_input=dict(path=str(parent_path), compressed=bool(arguments.parent_gzip), **pin(parent_raw)),
        all_inputs_unchanged=True, native_compilation_executed=False,
        fixed_torch_reference_executed=False, numerical_qualification_transferred=False,
        numerically_qualified=False, process_memory_accessed=False, full_pytorch_rewrite_complete=False)
    raw = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
    with (arguments.output / "source-admission.json").open("xb") as stream:
        stream.write(raw)
    need(read(arguments.output / "source-admission.json") == raw, "whole source proof readback")
    print(json.dumps(dict(status=report["status"], source=pin(candidate), functions=3618,
                         source_admission=pin(raw), negative_controls=len(controls))), flush=True)


if __name__ == "__main__":
    main()
