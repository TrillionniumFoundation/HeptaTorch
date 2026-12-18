#!/usr/bin/env python3
"""Complete-source weighted-class successor of the immutable qualified 3471 source."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=11316532, sha256="5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f")
PARENT_PROOF = dict(bytes=123315, sha256="0720fdf70bdde93d8b8834a0240bc75415fa12de8dcedf596367bf26fe1c037a")
PREFIX = "classweight3471_"
WRAPPED = ("classnll3410_backward", "classnll3410_backward_check", "classnll3410_wire")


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
    need(lock["schema"] == "heptatorch.class-index-weighted.complete-source-lock.v1", "source lock schema")
    expected = {"basis-hia-dsl.py", "basis-call-checker.py", "basis-source-checker.py",
                "basis-ssa-slot-checker.py", "basis-dense-builder.py", "emit.py", "integrate.py",
                "compose.py", "contract.json", "parent3471-source-admission.json"}
    need(set(lock["files"]) == expected, "complete executable and parent-proof closure")
    result = {"source-lock.json": raw}
    for name in sorted(expected):
        content = read(HERE / name)
        need(pin(content) == lock["files"][name], "whole source pin: " + name)
        result[name] = content
    return result


def generate(parent):
    need(pin(parent) == PARENT, "complete immutable qualified3471 parent")
    proof_raw = read(HERE / "parent3471-source-admission.json")
    need(pin(proof_raw) == PARENT_PROOF, "complete original parent source proof")
    parent_proof = json.loads(proof_raw)
    need(parent_proof["source"] == PARENT and parent_proof["functions"] == 3471 and
         parent_proof["all_inputs_unchanged"] is True and
         parent_proof["status"] == "PASS_COMPLETE_JOINT_TRAINING_SOURCE_ONLY", "original parent source identity")
    C = load(HERE / "basis-call-checker.py", "weighted_original_calls")
    S = load(HERE / "basis-source-checker.py", "weighted_original_ssa")
    A = load(HERE / "basis-ssa-slot-checker.py", "weighted_original_slots")
    B = load(HERE / "basis-dense-builder.py", "weighted_original_dense_envelope")
    E = load(HERE / "emit.py", "weighted_emit")
    I = load(HERE / "integrate.py", "weighted_integrate")
    text = parent.decode(); old = C.functions(text)
    need(len(old) == 3471 and PREFIX not in text, "complete3471 census and fresh weighted namespace")
    parent_dense = B.parse_source(parent)
    need(parent_dense["functions"] == 3471, "whole original dense parent envelope")
    core = C.functions("".join(E.generate_core()))
    added, replaced, aliases = I.derive(old)
    need(len(core) == 8 and len(added) == 4 and not (set(core) & set(added)), "eight kernels and four integration helpers")
    need(set(replaced) == set(WRAPPED), "only three CE-specific functions replaced")
    new = dict(core, **added)
    candidate = text
    for name in WRAPPED:
        need(candidate.count(old[name]) == 1, "one complete original body: " + name)
        candidate = candidate.replace(old[name], replaced[name], 1)
    suffix = "".join(new[name] for name in sorted(new))
    candidate += suffix
    current = C.functions(candidate)
    need(len(current) == 3483 and set(current) == set(old) | set(new), "all3483 unique functions")
    dense = B.parse_source(candidate.encode())
    need(dense["functions"] == 3483 and {n: b.decode() for n, b in dense["definitions"].items()} == current,
         "original dense parser consumes every candidate byte")
    for name in sorted(set(old) - set(WRAPPED)):
        need(current[name] == old[name], "complete unchanged original function: " + name)
    highest = 0
    for name, body in sorted(current.items()):
        S.check_function(name, body.encode())
        slot = A.highest_slot(body.encode())
        need(slot <= 2047, "unchanged native SSA capacity: " + name)
        highest = max(highest, slot)
    external = C.check_calls(old, current)
    recovered = candidate[:-len(suffix)]
    need(candidate.endswith(suffix), "whole added suffix")
    for name in reversed(WRAPPED):
        need(recovered.count(replaced[name]) == 1, "complete unique replacement inverse")
        recovered = recovered.replace(replaced[name], old[name], 1)
    need(recovered.encode() == parent, "all original parent bytes recovered")
    for row in aliases:
        alias = current[row["alias"]]
        need(alias.count(row["after"]) == 1 and alias.replace(row["after"], row["before"], 1) == old[row["original"]],
             "whole original CE helper alias inverse")
        row.update(original_pin=pin(old[row["original"]]), alias_pin=pin(alias))
    protected = ("record", "record_body", "saved_create", "so_saved_live", "so_saved_check",
                 "graph_saved_check", "release_backward_saved_body", "incoming_describe", "gadd",
                 "partial_apply_node", "partial_check_node", "gradient_direct", "softmax", "back_softmax_group",
                 "cross_entropy_probs", "command")
    proof = dict(parent=PARENT, parent_source_proof=PARENT_PROOF,
        complete_original_parent_source_proof=parent_proof,
        candidate=pin(candidate), functions=3483, parent_functions=3471,
        whole_parent_inverse=True, complete_dense_source_envelope=True,
        all3483_original_SSA_checks=True, original_SSA_ceiling=2047, highest_SSA_slot=highest,
        original_max_block_arguments=16,
        dense_envelope={k: dense[k] for k in ("functions", "blocks", "instructions")},
        added={n: pin(b) for n, b in sorted(new.items())},
        replacements={n: dict(original=pin(old[n]), candidate=pin(replaced[n])) for n in WRAPPED},
        complete_original_aliases=aliases, unchanged_original_functions=len(old) - len(WRAPPED),
        complete_call_ABI_and_DAG=external,
        unchanged_normal_tensor_and_probability_functions={n: pin(current[n]) for n in protected},
        original203_and12_numerical_qualification_transferred=False,
        original_parent_producer_reexecuted=False)
    return candidate.encode(), proof, current


def verify_candidate(parent, candidate):
    expected, proof, _ = generate(parent)
    need(candidate == expected, "entire declared weighted candidate source")
    return proof


def negative_controls(parent, candidate, current):
    # Replay the same complete-source acceptance rule for each corruption.
    # All original parent bytes are included; no source sample substitutes for it.
    expected, _, _ = generate(parent)
    controls = []
    def reject(name, p, c):
        try:
            need(pin(p) == PARENT, "complete original parent identity")
            need(c == expected, "entire declared weighted candidate source")
        except ValueError as error:
            controls.append(dict(name=name, status="REJECTED", error=str(error)))
        else:
            raise ValueError("malformed complete source accepted: " + name)
    def change(name, function, before, after):
        body = current[function]
        need(before in body and before != after, "actual complete negative-control target")
        reject(name, parent, candidate.replace(body.encode(), body.replace(before, after, 1).encode(), 1))
    reject("whole_parent_corrupted", parent[:-1] + b"X", candidate)
    change("original_probability_path_changed", "cross_entropy_probs", '"function":"classnll3410_probability_rank1"', '"function":"classnll3410_previous_cross_entropy_probs"')
    change("old_version_fallback_removed", "classnll3410_wire", '"function":"classweight3471_previous_classnll3410_wire"', '"function":"classweight3471_wire"')
    change("missing_weight_handle_accepted", PREFIX + "wire", "compare.ne(", "compare.eq(")
    change("weight_shape_mismatch_accepted", PREFIX + "admit", "compare.eq(", "compare.ne(")
    change("ignored_rows_enter_cascade", PREFIX + "cascade", "compare.eq(", "compare.ne(")
    change("weighted_product_removed", PREFIX + "cascade", '"function":"native_softmax_exact_mul"', '"function":"native_softmax_exact_add"')
    change("loss_accumulation_sign_changed", PREFIX + "cascade", '"function":"native_softmax_exact_sub"', '"function":"native_softmax_exact_add"')
    change("weighted_mean_denominator_changed", PREFIX + "forward_reduced", '"function":"native_softmax_exact_div"', '"function":"native_softmax_exact_mul"')
    change("weight_saved_slot_removed", PREFIX + "nll", '{"value":296}', '{"value":288}')
    change("weight_saved_version_check_removed", "classnll3410_backward_check", '"function":"graph_saved_check"', '"function":"so_saved_live"')
    change("weight_stride_bound_reversed", PREFIX + "saved_weight", "compare.le(", "compare.gt(")
    change("weighted_vjp_sign_changed", PREFIX + "backward", '"function":"negf"', '"function":"absf"')
    alias = current[PREFIX + "previous_classnll3410_backward"]
    reject("whole_original_backward_alias_missing", parent, candidate.replace(alias.encode(), b"", 1))
    B = load(HERE / "basis-dense-builder.py", "weighted_dense_negative")
    at = candidate.index(current[PREFIX + "admit"].encode())
    damaged = candidate[:at] + b"\n" + candidate[at:]
    try:
        B.parse_source(damaged)
    except ValueError as error:
        need("unparsed HIA top-level bytes" in str(error), "original dense parser rejects extra bytes")
        controls.append(dict(name="unparsed_top_level_separator", status="REJECTED", error=str(error)))
    else:
        raise ValueError("original dense parser accepted undeclared source bytes")
    need(len(controls) == 15, "all weighted and original-path source controls")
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
    report = dict(schema="heptatorch.class-index-weighted.source.v1",
        status="PASS_COMPLETE_CLASS_INDEX_WEIGHTED_SOURCE_ONLY", source=pin(candidate),
        functions=3483, proof=proof, negative_controls=controls,
        source_inputs={n: pin(b) for n, b in sorted(inputs.items())},
        parent_input=dict(path=str(parent_path), compressed=bool(arguments.parent_gzip), **pin(parent_raw)),
        all_inputs_unchanged=True, native_compilation_executed=False,
        fixed_torch_reference_executed=False, numerical_qualification_transferred=False,
        numerically_qualified=False, full_pytorch_rewrite_complete=False)
    raw = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
    with (arguments.output / "source-admission.json").open("xb") as stream:
        stream.write(raw)
    need(read(arguments.output / "source-admission.json") == raw, "whole source proof readback")
    print(json.dumps(dict(status=report["status"], source=pin(candidate), functions=3483,
                         source_admission=pin(raw), negative_controls=len(controls))), flush=True)


if __name__ == "__main__":
    main()
