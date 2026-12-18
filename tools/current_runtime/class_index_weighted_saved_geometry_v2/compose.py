#!/usr/bin/env python3
"""Preserve weighted arithmetic while using the original Saved geometry API."""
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
PREVIOUS = dict(bytes=11375311, sha256="840e38e25efb715ab56081b0f45453e2dde986892824966713c09eb5da54edb2")
PREFIX = "classweight3471_"
WRAPPED = ("classnll3410_backward", "classnll3410_backward_check", "classnll3410_wire")
CHANGED = ("classweight3471_nll", "classweight3471_saved_weight")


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
         "ordinary complete single-link source: " + str(path))
    raw = path.read_bytes(); z = path.lstat()
    need(len(raw) == a.st_size and all(getattr(a, k) == getattr(z, k) for k in
         ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "whole stable source: " + str(path))
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


def source_inputs():
    raw = read(HERE / "source-lock.json"); lock = json.loads(raw)
    need(lock["schema"] == "heptatorch.class-index-weighted.saved-geometry.source-lock.v2", "complete successor lock schema")
    original = load(HERE / "basis-v1/compose.py", "weighted_geometry_original_inputs")
    basis = original.source_inputs()
    expected = {"basis-v1/" + name for name in basis} | {"emit.py", "emit-inverse.json", "compose.py", "contract.json"}
    need(set(lock["files"]) == expected, "entire original producer and complete successor source closure")
    result = {"source-lock.json": raw}
    for name in sorted(expected):
        content = read(HERE / name)
        need(pin(content) == lock["files"][name], "whole source pin: " + name)
        if name.startswith("basis-v1/"):
            need(content == basis[name[len("basis-v1/"):]], "whole immutable original producer source")
        result[name] = content
    return result


def whole_emit_inverse():
    old = read(HERE / "basis-v1/emit.py"); new = read(HERE / "emit.py")
    rule = json.loads(read(HERE / "emit-inverse.json"))
    need(rule["original"] == pin(old) and rule["derived"] == pin(new) and
         rule["whole_original_inverse"] is True and len(rule["edits"]) == 3,
         "complete original emitter inverse")
    forward = old.decode(); backward = new.decode()
    for edit in rule["edits"]:
        need(edit["count"] == 1 and forward.count(edit["before"]) == 1, "whole emitter forward cardinality")
        forward = forward.replace(edit["before"], edit["after"], 1)
    for edit in reversed(rule["edits"]):
        need(backward.count(edit["after"]) == 1, "whole emitter inverse cardinality")
        backward = backward.replace(edit["after"], edit["before"], 1)
    need(forward.encode() == new and backward.encode() == old, "every original emitter byte recovered")
    return rule


def generate(parent):
    need(pin(parent) == PARENT, "complete immutable qualified3471 parent")
    inputs = source_inputs(); emitter_inverse = whole_emit_inverse()
    original = load(HERE / "basis-v1/compose.py", "weighted_geometry_original_producer")
    old_raw, old_proof, old = original.generate(parent)
    need(pin(old_raw) == PREVIOUS and len(old) == 3483, "whole actual original3483 source reproduced")
    C = load(HERE / "basis-v1/basis-call-checker.py", "weighted_geometry_complete_calls")
    S = load(HERE / "basis-v1/basis-source-checker.py", "weighted_geometry_complete_ssa")
    A = load(HERE / "basis-v1/basis-ssa-slot-checker.py", "weighted_geometry_original_slots")
    B = load(HERE / "basis-v1/basis-dense-builder.py", "weighted_geometry_original_dense")
    E = load(HERE / "emit.py", "weighted_geometry_emitter")
    core = C.functions("".join(E.generate_core()))
    need(len(core) == 8 and set(core) <= set(old), "same eight weighted mathematical functions")
    need({n for n in core if core[n] != old[n]} == set(CHANGED), "only Saved creation and logical weight reading changed")
    text = old_raw.decode()
    for name in CHANGED:
        need(text.count(old[name]) == 1, "one complete original weighted function")
        text = text.replace(old[name], core[name], 1)
    candidate = text.encode(); current = C.functions(text)
    need(len(current) == 3483 and set(current) == set(old), "all complete functions retained")
    for name in set(old) - set(CHANGED):
        need(current[name] == old[name], "whole unrelated mathematical or runtime function unchanged: " + name)
    backward = text
    for name in reversed(CHANGED):
        need(backward.count(current[name]) == 1, "complete actual weighted successor inverse cardinality")
        backward = backward.replace(current[name], old[name], 1)
    need(backward.encode() == old_raw, "complete inverse to the preserved actual3483 source")
    dense = B.parse_source(candidate)
    need(dense["functions"] == 3483 and {n: b.decode() for n, b in dense["definitions"].items()} == current,
         "original dense parser consumes every successor byte")
    highest = 0
    for name, body in sorted(current.items()):
        S.check_function(name, body.encode()); slot = A.highest_slot(body.encode())
        need(slot <= 2047, "original native SSA capacity: " + name); highest = max(highest, slot)
    calls = C.check_calls(C.functions(parent.decode()), current)
    protected = ("save_public", "scalar_previous_save_public", "saved_logical", "dtype_original_saved_logical",
                 "public_saved", "private_hold", "saved_create", "saved_release", "hold_release",
                 "so_saved_live", "so_saved_check", "graph_saved_check", "partial_check_node",
                 "release_backward_saved_body", "gadd", "incoming_describe", "softmax", "back_softmax_group")
    original_parent = C.functions(parent.decode())
    for name in protected:
        need(current[name] == original_parent[name], "whole original normal Saved/geometry/runtime API: " + name)
    for name, raw in inputs.items():
        need(read(HERE / name) == raw, "all original and successor source inputs unchanged")
    proof = dict(old_proof)
    proof.update(candidate=pin(candidate), functions=3483, highest_SSA_slot=highest,
        previous_source=PREVIOUS, complete_previous_producer_proof=old_proof,
        whole_previous_source_inverse=True, whole_parent_inverse=True, whole_emit_inverse=emitter_inverse,
        complete_actual_function_inverses={n: dict(original=pin(old[n]), candidate=pin(current[n])) for n in CHANGED},
        added={n: pin(current[n]) for n in old_proof["added"]},
        complete_call_ABI_and_DAG=calls, original_SSA_ceiling=2047, original_max_block_arguments=16,
        dense_envelope={k: dense[k] for k in ("functions", "blocks", "instructions")},
        original_saved_geometry_apis={n: pin(current[n]) for n in protected},
        arithmetic_and_original96_reference_unchanged=True,
        original_failed_native_qualification_transferred=False,
        original203_and12_numerical_qualification_transferred=False)
    return candidate, proof, current


def verify_candidate(parent, candidate):
    expected, proof, _ = generate(parent)
    need(candidate == expected, "whole declared weighted geometry successor")
    return proof


def negative_controls(parent, candidate, current):
    original = load(HERE / "basis-v1/compose.py", "weighted_geometry_original_controls")
    old_raw, _, old = original.generate(parent)
    controls = [dict(scope="complete_original3483_source", **row)
                for row in original.negative_controls(parent, old_raw, old)]
    need(len(controls) == 15 and all(row["status"] == "REJECTED" for row in controls),
         "all fifteen complete original source controls reexecuted")
    expected, _, _ = generate(parent)
    need(candidate == expected, "actual complete candidate before corruption controls")
    targets = (
        ("weight_geometry_save_removed", CHANGED[0], '"function":"save_public"', '"function":"saved_create"'),
        ("weight_geometry_read_removed", CHANGED[1], '"function":"saved_logical"', '"function":"tget"'),
        ("weight_saved_slot_changed", CHANGED[0], '{"value":296}', '{"value":288}'),
        ("original_saved_release_changed", "saved_release", '"function":"hold_release"', '"function":"terror"'),
    )
    for name, function, before, after in targets:
        body = current[function]; need(body.count(before) >= 1, "actual complete successor corruption target")
        damaged = candidate.replace(body.encode(), body.replace(before, after, 1).encode(), 1)
        try:
            need(damaged == expected, "whole declared candidate including all original APIs")
        except ValueError as error:
            controls.append(dict(name=name, status="REJECTED", scope="complete_current_saved_geometry_source", error=str(error)))
        else:
            raise ValueError("corrupted complete successor accepted")
    need(len(controls) == 19, "all fifteen original and four current whole-source controls")
    return controls


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "invoke Python -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--parent", type=Path); group.add_argument("--parent-gzip", type=Path)
    parser.add_argument("--output", type=Path, required=True); args = parser.parse_args()
    inputs = source_inputs(); parent_path = args.parent or args.parent_gzip; raw_parent = read(parent_path)
    parent = gzip.decompress(raw_parent) if args.parent_gzip else raw_parent
    candidate, proof, current = generate(parent); controls = negative_controls(parent, candidate, current)
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "aggregate.hepta").open("xb") as stream:
        stream.write(candidate)
    need(read(args.output / "aggregate.hepta") == candidate, "whole candidate physical readback")
    need(read(parent_path) == raw_parent, "whole parent unchanged")
    for name, raw in inputs.items():
        need(read(HERE / name) == raw, "all complete source inputs unchanged")
    report = dict(schema="heptatorch.class-index-weighted.saved-geometry.source.v2",
        status="PASS_COMPLETE_CLASS_INDEX_WEIGHTED_SOURCE_ONLY", source=pin(candidate), functions=3483,
        proof=proof, negative_controls=controls, source_inputs={n: pin(b) for n, b in sorted(inputs.items())},
        parent_input=dict(path=str(parent_path), compressed=bool(args.parent_gzip), **pin(raw_parent)),
        all_inputs_unchanged=True, native_compilation_executed=False, fixed_torch_reference_executed=False,
        numerical_qualification_transferred=False, numerically_qualified=False, full_pytorch_rewrite_complete=False)
    raw = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
    with (args.output / "source-admission.json").open("xb") as stream:
        stream.write(raw)
    need(read(args.output / "source-admission.json") == raw, "entire source proof readback")
    print(json.dumps(dict(status=report["status"], source=pin(candidate), functions=3483,
                         source_admission=pin(raw), negative_controls=len(controls))), flush=True)


if __name__ == "__main__":
    main()
