#!/usr/bin/env python3
"""Compose complete Int32 factory, dataflow and scoped fill layers onto nested logical2345."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = ROOT / "tools/current_runtime"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTIONS = 2360
INTERMEDIATE_FUNCTIONS = 2357
PARENT_SOURCE_SHA = "f68cb81800bde1054ef55720ff374e2f8def42c2c3ec6873570325fb924a1923"
PREFIX = "hianestedint32"
OPCODE = 60015
LEDGER_SHA = "ceb39b92e27d1df40bcfd1188022229373d5d5963a56acc073896dbde2f268da"
MODULES = {
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "rankn_triangle_indices_v1/compose.py": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7",
    "triangle_integrated_v1/compose.py": "4e4ab498b5854ea51460e286e755be688d085c29e0658e96874dd741382cab64",
    "rankn_triangle_autograd_v1/compose.py": "8bd814701321017246e6c0d220c694d74b88ad4534bc3069ebf5ff91af466dde",
    "rankn_adview_common_v1/compose.py": "058fc3ad248776f3e1ff44a72898d6e37022949ac6c8fd2ea57568af7542390f",
    "typed_autograd217_v1/generate217.py": "1a6b9865135ff41c526df07b914cc25c14c67dfe004ac50e458213bd4d0a4c07",
    "rankn_adview_common_v1/original1542/scalar_previous_dtype_audit.after.hepta": "cedf486c3dca7391691de75250b321af22469fe33ef473967a19f1b99196f77d",
    "rankn_triidx32_v1/compose.py": "acb92e80f6bee6bb12fc43eece9b100d2c6e3bb5e6eeab16c2063edaacb0a8aa",
    "rankn_triidx32_v1/kernels.hepta": "d4fc2d931ba14ec1c6e9ed33a6479ff06ce48822c24468a6878e1543260681bc",
    "rankn_triidx32_v1/scoped.hepta": "d740a907524b6e501834d21850ff335bb20b73fb1a8c91b56d2ec3103efa65c2",
    "rankn_triidx32_v1/command.hepta": "2da8299cc6a33b31791b8ed39ac56035e05695b398619bbf28902f6214cb09e9",
    "rankn_triidx32_v1/source-edits.json": "3dc5fd1bba55ce991e30e72f444168914738a0af2fddd18e9d8515aeb0112048",
    "nested_options_logical_v1/compose.py": "3a3205a4b6c2d7d4ee372878aaaa0c39e88eb5ad2842eb37c7668310c77116d9",
    "rankn_triangle_indices_v1/kernels.hepta": "1cc5aa9c0b2cd106327d39f48ce406707a35e75b4e7d414525625d15eb5ce172",
    "triangle_captured_training_v1/compose.py": "b448bd47c74490be4867fb9e25eebbabe0a60fa8b8f21136dbb08e41823ed89e",
    "typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
    "rankn_int32_dataflow_v1/patch.py": "f1fcf96e750e1915ff3b8798993b3b0d200fd4fb850bdbf6ae1d41ddf67e0f41",
    "rankn_int32_dataflow_v1/kernels.hepta": "5c56680f4b297cbcdd004bf5cc000efc5ec93b9cf0751cecdf027b31635ee7de",
    "rankn_int32_dataflow_v1/source-edits.json": "d3ccc8bbc06a0d9ac4bb3c78d9c4566f9894080be9717d69634a0302f917198d",
    "rankn_int32_fill_v1/patch.py": "3b86779f15add46a00bce29b17c266de6e630c3c01aabbdf070d6e62dbe22860",
    "rankn_int32_fill_v1/source-edits.json": "59ab198617f407a6dddd16c0c5514de62ccf76f7eb794951683b9a79b06dcf5b",
    "rankn_int32_fill_v1/index-admit.hepta": "95e5145b7579309cfe8d0d3c1a0004f5c49ca061a4d35c2e705aba55d1eccd5e",
    "rankn_int32_fill_v1/legacy-views-admit.hepta": "dd450b5b3d3d033d9b2c9d79d2ec2dc2d65a92b446cf2957593209a60064e175"
}
FIXED = {
    "captured": dict(bytes=7169806, sha256="ed8272fe5c1fd35f5cf494f69305d04eb237660f96dacd5d56c865bb52d3c0b3"),
    "owned": dict(bytes=7087677, sha256="184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839"),
    "triangle_base": dict(bytes=7184627, sha256="9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572"),
    "indices": dict(sha256="42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450"),
    "donor": dict(bytes=7241163, sha256="37ec47312e22ef5880610862f0b0aba56877cdf8d171f1883dcfe27157bfeced"),
    "triangle": dict(sha256="c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e"),
}
ARGUMENTS = ("parent", "parent_admission", "captured", "owned", "triangle_base",
             "triangle_base_admission", "indices", "indices_admission",
             "donor", "donor_admission", "triangle", "triangle_admission")
NAMES = ("rankn_triidx32_fill", "rankn_triidx32_tensor",
         "rankn_triidx32_command", "rankn_triidx32_emit_response")
SCOPED = ("rankn_triidx32_typed_descriptor", "rankn_triidx32_make_descriptor",
          "rankn_triidx32_valid", "rankn_triidx32_retained_publish", "rankn_triidx32_publish")
SCOPED_ORIGINALS = dict(zip(SCOPED, ("typed_descriptor", "rankn_make_descriptor",
                                   "valid", "retained_publish_original", "publish_tensor")))
COUNTS = ("rankn_triidx60012_lower_count", "rankn_triidx60012_count")
FALLBACK = "rankn_triidx32_previous_command"
DIRECT_HELPERS = set(["alloc","bind_alias","dptr","dtype_width","getr","getw","hold_release","memory_fill","native_softmin_protocol_public_count","putw","rankn_created_result","rankn_descriptor_valid","rankn_flip_rawbool_store","rankn_i64_binary_strides","rankn_previous_valid","rankn_register_geometry_hold","retained_row","scalar_previous_typed_descriptor","so_slot_drop","so_slot_lookup","so_slot_new","so_storage_live","so_uget","so_uput","storage_capacity","terror"])
PRESERVED_DATAFLOW = {
    "rankn_create_from_wire": "b0bf636f3d78e955f62bf972b5c9c60e0a5e6525ec59130b7c8c8782ec46077a",
    "rankn_copy_contiguous": "41ff40b227fefc70efa20602767e9bc8be0334c0d07bfc22a34d8d22d8ea7ec4",
}


def need(ok, reason):
    if not ok:
        raise ValueError("nested Int32 complete source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary complete single-link source input")
    raw = path.read_bytes()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    after = path.lstat()
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and len(raw) == before.st_size, "complete input stable during read")
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def apply(raw, edits):
    derived = raw
    for edit in edits:
        before, after = edit["before"].encode(), edit["after"].encode()
        need(edit["count"] == 1 and before != after and derived.count(before) == 1
             and after not in derived, "one exact original literal hook context")
        derived = derived.replace(before, after, 1)
    inverse = derived
    for edit in reversed(edits):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(inverse.count(after) == 1, "one exact inverse literal hook context")
        inverse = inverse.replace(after, before, 1)
    need(inverse == raw, "complete original hook byte inverse")
    return derived


def static_sources(capture, primitives):
    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    ledger = json.loads(capture(HERE / "source-hooks.json", dict(sha256=LEDGER_SHA)))
    original = json.loads(capture(CURRENT / "rankn_triidx32_v1/source-edits.json"))
    need(ledger["schema"] == "heptatorch.nested-options-int32.exact-type-hooks.v1"
         and ledger["original_donor_source_sha256"] == FIXED["indices"]["sha256"]
         and len(ledger["hooks"]) == 8 and len(original["files"]) == 9,
         "eight exact receiving hooks map explicitly to the original nine donor hooks")
    need(ledger["original_donor_ledger"] ==
         identity(capture(CURRENT / "rankn_triidx32_v1/source-edits.json")),
         "complete original standalone hook ledger identity")
    receiving_names = set(original["files"]) - {
        "ua2019_scalar_previous_dtype_audit", "ua2077_scalar_previous_dtype_audit"}
    need(set(ledger["hooks"]) == receiving_names | {"scalar_previous_dtype_audit"},
         "only the exact seven ordinary hooks and one receiving audit")
    for name, row in ledger["hooks"].items():
        donor_name = row["donor_function"]
        need(donor_name in original["files"] and row["edits"] == original["files"][donor_name]["edits"],
             "all literal hook edits unchanged from the original donor")
        if name != "scalar_previous_dtype_audit":
            need(name == donor_name and all(row[key] == original["files"][name][key]
                                          for key in ("original", "derived")),
                 "all seven complete original and derived hook identities retained")

    equivalent = ledger["audit_equivalence"]
    origin = equivalent["common_source"]
    common_raw = capture(ROOT / origin["path"],
                         {key: origin[key] for key in ("bytes", "sha256")})
    for row in equivalent["pinned_producers"]:
        capture(ROOT / row["path"], {key: row[key] for key in ("bytes", "sha256")})
    common = apply(common_raw, [equivalent["common_callee_edit"]])
    receiving = apply(common, [equivalent["typed217_edit"]])
    derived = apply(receiving, ledger["hooks"]["scalar_previous_dtype_audit"]["edits"])
    need(identity(common) == equivalent["common_body"]
         and identity(receiving) == equivalent["receiving_body"]
         and identity(derived) == equivalent["receiving_after_hook"],
         "entire receiving audit reproduced from both unchanged original producer contexts")
    old2019 = primitives.rename(common, equivalent["receiving_name"], equivalent["donor2019_name"])
    old2077 = primitives.rename(receiving, equivalent["receiving_name"], equivalent["donor2077_name"])
    new2077 = primitives.rename(derived, equivalent["receiving_name"], equivalent["donor2077_name"])
    need(identity(old2019) == equivalent["donor2019_original"] ==
         original["files"][equivalent["donor2019_name"]]["original"]
         and identity(old2077) == equivalent["donor2077_original"] ==
         original["files"][equivalent["donor2077_name"]]["original"]
         and identity(new2077) == original["files"][equivalent["donor2077_name"]]["derived"],
         "whole original2019 and2077 audit bodies differ only by explicitly recorded declarations")
    kernels = capture(CURRENT / "rankn_triidx32_v1/kernels.hepta")
    scoped = capture(CURRENT / "rankn_triidx32_v1/scoped.hepta")
    router = capture(CURRENT / "rankn_triidx32_v1/command.hepta")
    index_kernels = primitives.functions(capture(CURRENT / "rankn_triangle_indices_v1/kernels.hepta"))
    authored = primitives.functions(kernels)
    private = primitives.functions(scoped)
    need(tuple(authored) == NAMES and b"".join(authored.values()) == kernels
         and tuple(private) == SCOPED and b"".join(private.values()) == scoped
         and tuple(primitives.functions(router)) == ("command",),
         "entire original four kernels, five scoped constructor/publication functions and router")
    count_bodies = {name: index_kernels[name] for name in COUNTS}
    all_new = {**count_bodies, **authored, **private}
    direct = {callee for body in all_new.values() for callee in primitives.direct(body)} - set(all_new)
    need(direct == DIRECT_HELPERS and len(direct) == 26,
         "entire explicit unchanged native direct-helper inventory")
    return ledger, original, dict(common=common, receiving=receiving, derived=derived,
        old2019=old2019, old2077=old2077, new2077=new2077), all_new, kernels, scoped, router


def compose(parent, parent_admission, captured, owned, triangle_base,
            triangle_base_admission, indices, indices_admission,
            donor, donor_admission, triangle, triangle_admission):
    paths = {name: Path(path).resolve(strict=True) for name, path in zip(ARGUMENTS, (
        parent, parent_admission, captured, owned, triangle_base,
        triangle_base_admission, indices, indices_admission,
        donor, donor_admission, triangle, triangle_admission))}
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "explicit complete pinned input: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact, "unchanged repeated source input")
        inputs[str(path)] = fact
        return raw

    def capture_proof(proof):
        for field in ("inputs", "input_files"):
            for path, fact in proof.get(field, {}).items():
                capture(path, fact)

    primitives_path = CURRENT / "dual_autograd_v1/compose.py"
    capture(primitives_path, dict(sha256=MODULES["dual_autograd_v1/compose.py"]))
    primitives = load(primitives_path, "nested_int32_complete_hia_primitives")
    ledger, old_ledger, audit, added, kernels, scoped, router = static_sources(capture, primitives)
    original_composer = load(CURRENT / "rankn_triidx32_v1/compose.py", "nested_int32_original_donor")
    recipient = load(CURRENT / "nested_options_logical_v1/compose.py", "nested_int32_exact2345")
    triangle_base_composer = load(CURRENT / "triangle_captured_training_v1/compose.py",
                                 "nested_int32_triangle_captured_source")
    index_composer = load(CURRENT / "rankn_triangle_indices_v1/compose.py",
                          "nested_int32_complete_original_indices")
    triangle_composer = load(CURRENT / "triangle_integrated_v1/compose.py",
                             "nested_int32_complete_independent_triangle")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "nested_int32_full_ssa")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "nested_int32_full_call_audit")

    parent_raw = capture(paths["parent"], dict(sha256=PARENT_SOURCE_SHA))
    parent_proof = json.loads(capture(paths["parent_admission"]))
    need(parent_proof["schema"] == "heptatorch.nested-options-logical.source.v1"
         and parent_proof["functions"] == 2345 and parent_proof["prefix"] == "hianestedlogical",
         "one explicit complete nested logical2345 receiving profile")
    parent_names = ("parent", "parent_admission", "options", "logical", "logical_admission",
                    "axes", "axes_admission")
    rebuilt_parent, rebuilt_parent_proof = recipient.compose(
        *(Path(parent_proof["arguments"][name]) for name in parent_names))
    need(parent_raw == rebuilt_parent and parent_proof == rebuilt_parent_proof
         and parent_proof["source"] == identity(parent_raw),
         "complete receiver and every exact nested, training, dual and logical ancestor inverse")
    capture_proof(parent_proof)
    raw = {name: capture(paths[name], fact) for name, fact in FIXED.items()}

    base_proof = json.loads(capture(paths["triangle_base_admission"]))
    rebuilt_base, rebuilt_base_proof = triangle_base_composer.compose(paths["captured"], paths["owned"])
    need(rebuilt_base == raw["triangle_base"] and rebuilt_base_proof == base_proof
         and base_proof["functions"] == 2305 and base_proof["complete_parent_inverse"]
         and base_proof["complete_original_triangle_inverse"],
         "whole captured2299/owned2269/triangle2305 source and both original inverses")
    index_proof = json.loads(capture(paths["indices_admission"]))
    rebuilt_indices, rebuilt_index_proof = index_composer.compose(paths["triangle_base"])
    need(rebuilt_indices == raw["indices"] and rebuilt_index_proof == index_proof
         and index_proof["functions"] == 2313 and index_proof["complete_parent_inverse"],
         "complete original2313 source and whole2305 inverse")
    donor_proof = json.loads(capture(paths["donor_admission"]))
    rebuilt_donor, rebuilt_donor_proof = original_composer.compose(paths["indices"])
    need(rebuilt_donor == raw["donor"] and rebuilt_donor_proof == donor_proof
         and donor_proof["functions"] == 2323 and donor_proof["complete_parent_inverse"],
         "entire original Int32 source and exact nine-hook2313 inverse")
    triangle_proof = json.loads(capture(paths["triangle_admission"]))
    rebuilt_triangle, rebuilt_triangle_proof = triangle_composer.compose(paths["triangle_base"])
    need(rebuilt_triangle == raw["triangle"] and rebuilt_triangle_proof == triangle_proof
         and triangle_proof["functions"] == 2322 and triangle_proof["complete_parent_inverse"]
         and triangle_proof["complete_autograd_source_inverse"],
         "entire independent triangle2322 source with all original AD/index/common inverses")
    for proof in (base_proof, index_proof, donor_proof, triangle_proof):
        capture_proof(proof)

    before, original_indices, isolated, triangle_functions = [
        primitives.functions(source) for source in (parent_raw, raw["indices"], raw["donor"], raw["triangle"])]
    need((len(before), len(original_indices), len(isolated), len(triangle_functions)) == (2345, 2313, 2323, 2322)
         and HEADER + b"".join(before.values()) == parent_raw,
         "all complete source extents and disambiguated function populations")
    need(not (set(added) | {FALLBACK}) & set(before),
         "all twelve native names are absent in the entire exact receiver")
    dispatch = {name: body for name, body in before.items()
                if "command" in name or "dispatch" in name or name == "entry"}
    collisions = [name for name, body in dispatch.items() if re.search(rb'"value"\s*:\s*60015\b', body)]
    need(not collisions, "Int32 wire opcode vacant throughout complete receiving dispatch")

    equivalent = ledger["audit_equivalence"]
    need(before[equivalent["receiving_name"]] == audit["receiving"]
         and original_indices[equivalent["donor2019_name"]] == audit["old2019"]
         and original_indices[equivalent["donor2077_name"]] == audit["old2077"]
         and isolated[equivalent["donor2077_name"]] == audit["new2077"],
         "actual entire receiver audit equals the original2077 donor body under declaration-only rename")
    hook_proofs, changed = {}, parent_raw
    for name, row in ledger["hooks"].items():
        body = before[name]
        need(identity(body) == row["original"], "exact entire receiving hook: " + name)
        derived = apply(body, row["edits"])
        need(identity(derived) == row["derived"], "exact entire derived receiving hook: " + name)
        donor_body = derived if row["donor_function"] == name else primitives.rename(
            derived, name, row["donor_function"])
        need(donor_body == isolated[row["donor_function"]],
             "complete donor hook reproduced by exact receiving body and explicit declaration map")
        changed = primitives.once(changed, body, derived)
        hook_proofs[name] = dict(**row, whole_original_function_inverse=True,
            original_donor_body_equivalent_under_declared_name_only=True)

    scoped_proofs = {}
    need(set(donor_proof["scoped_function_inverses"]) == set(SCOPED),
         "all five original private-function inverses recomputed by the exact standalone composer")
    for new_name, old_name in SCOPED_ORIGINALS.items():
        proof = donor_proof["scoped_function_inverses"][new_name]
        need(proof["original_name"] == old_name and proof["complete_original_function_inverse"]
             and before[old_name] == original_indices[old_name]
             and identity(before[old_name]) == proof["original"],
             "whole original receiving constructor/publication function equals actual2313: " + old_name)
        derived = apply(before[old_name], proof["edits"])
        need(derived == added[new_name] == isolated[new_name]
             and identity(derived) == proof["derived"],
             "complete original private function preserved except exact declarations and scoped calls")
        scoped_proofs[new_name] = dict(**proof,
            receiving_original_equals_complete_standalone_original=True)
    need(scoped == b"".join(added[name] for name in SCOPED)
         and all(added[name] == isolated[name] for name in NAMES),
         "five entire original private functions and all four Int32 kernels remain byte-identical")
    for name in COUNTS:
        need(added[name] == original_indices[name] == isolated[name] == triangle_functions[name],
             "whole unchanged count kernel shared by independent complete source donors")
    count_source = b"".join(added[name] for name in COUNTS)
    alias = primitives.rename(before["command"], "command", FALLBACK)
    tail = count_source + kernels + scoped + alias
    candidate = primitives.once(changed, before["command"], router) + tail
    after = primitives.functions(candidate)
    expected_added = set(added) | {FALLBACK}
    changed_names = {name for name in before if before[name] != after[name]}
    need(len(after) == INTERMEDIATE_FUNCTIONS and set(after) == set(before) | expected_added
         and changed_names == set(ledger["hooks"]) | {"command"},
         "exact2357 source contains only twelve additions and eight declared hooks plus router")
    need(all(after[name] == body for name, body in added.items()),
         "entire imported native kernels and constructors unchanged in final image")
    need(HEADER + b"".join(after.values()) == candidate, "entire ordered final HIA source extent")
    recovered = candidate[:-len(tail)]
    need(candidate.endswith(tail), "complete final appended source region")
    recovered = primitives.once(recovered, router, primitives.rename(after[FALLBACK], FALLBACK, "command"))
    for name in reversed(ledger["hooks"]):
        recovered = primitives.once(recovered, after[name], before[name])
    need(recovered == parent_raw, "whole intermediate2357 factory source inverts byte for byte to complete2345")

    # Reconstruct the independent full2323 donor from actual final-image kernels
    # and hook bodies. Its isolated2019 audit and old2313 router remain explicit
    # donor-only inputs; neither session-family body enters the receiving image.
    recovered_donor = raw["indices"]
    donor_hook_origins = {}
    for name, row in old_ledger["files"].items():
        need(identity(original_indices[name]) == row["original"], "complete original isolated donor hook")
        if name == equivalent["donor2019_name"]:
            body = apply(original_indices[name], row["edits"])
            origin = "exact isolated2019 donor only; not imported"
        elif name == equivalent["donor2077_name"]:
            body = primitives.rename(after[equivalent["receiving_name"]], equivalent["receiving_name"], name)
            origin = "complete final receiving audit; declaration-only rename"
        else:
            body, origin = after[name], "complete final receiving hook"
        need(identity(body) == row["derived"] and body == isolated[name],
             "whole original derived donor hook recovered")
        recovered_donor = primitives.once(recovered_donor, original_indices[name], body)
        donor_hook_origins[name] = dict(body=identity(body), origin=origin)
    old_alias = primitives.rename(original_indices["command"], "command", FALLBACK)
    original_tail = b"".join(after[name] for name in (*NAMES, *SCOPED)) + old_alias
    recovered_donor = primitives.once(recovered_donor, original_indices["command"], after["command"]) + original_tail
    need(recovered_donor == raw["donor"], "whole original2323 donor reconstructed from explicit final-image contribution")
    inverse_donor = recovered_donor[:-len(original_tail)]
    inverse_donor = primitives.once(inverse_donor, router, original_indices["command"])
    for name in reversed(old_ledger["files"]):
        inverse_donor = primitives.once(inverse_donor, isolated[name], original_indices[name])
    need(inverse_donor == raw["indices"], "whole recovered standalone donor inverses exactly to original2313")

    direct_proofs = {}
    for name in sorted(DIRECT_HELPERS):
        need(name in before and name in isolated and after[name] == isolated[name],
             "entire original direct native dependency matches the receiving implementation: " + name)
        direct_proofs[name] = dict(donor=identity(isolated[name]), receiving_before=identity(before[name]),
            receiving_after=identity(after[name]), abi=primitives.abi(after[name]),
            changed_only_by_explicit_hook=name in ledger["hooks"])
    closures, differences, shared = {}, {}, set()
    for name in added:
        closure = primitives.closure(after, name)
        receiving = [n for n in closure["functions"] if n in before]
        shared.update(receiving)
        closures[name] = dict(functions=closure["functions"], external=closure["external"],
            receiving_bodies={n: identity(after[n]) for n in receiving})
    for name in sorted(shared & set(isolated)):
        need(primitives.abi(after[name]) == primitives.abi(isolated[name]),
             "complete transitive same-name ABI unchanged: " + name)
        if after[name] != isolated[name]:
            differences[name] = dict(donor=identity(isolated[name]), receiving=identity(after[name]),
                exact_receiver_and_ancestor_source_inverses_reexecuted=True,
                receiving_body_unchanged_except_explicit_hook=(
                    after[name] == before[name] or name in ledger["hooks"]))
    count_closures = {}
    for root in COUNTS:
        closure = primitives.closure(after, root)
        need(not closure["external"], "entire count dependency chain has no external dependency")
        for name in closure["functions"]:
            need(name in isolated and after[name] == isolated[name] == triangle_functions[name],
                 "entire count dependency closure byte-identical in both original donors and receiver")
        count_closures[root] = dict(functions=closure["functions"], external=closure["external"],
            whole_bodies={name: identity(after[name]) for name in closure["functions"]})
    need({name for name in after if name.startswith("rankn_triidx60012_")} == set(COUNTS),
         "only two internal I64 count helpers are imported; no public I64 triangle entry")
    need(all(after[name] == before[name] for name in before if name.startswith("rankn_logical")),
         "entire original six-dtype logical numerical and admission functions retained")
    preserved_dataflow = {}
    for name, pin in PRESERVED_DATAFLOW.items():
        need(after[name] == before[name] and identity(before[name])["sha256"] == pin,
             "explicit entire original general-construction/dataflow body retained")
        preserved_dataflow[name] = identity(after[name])
    families = {name: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
                for name, body in after.items()
                if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    offsets = [name for name, body in after.items() if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not families and not offsets
         and not any(name.startswith(("ua_", "ua2019_", "ua2071_", "ua2077_")) for name in after),
         "complete receiver retains per-node ownership and has no isolated session-family selector")
    need(primitives.external(after) == primitives.external(before), "no new external runtime dependency")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "complete native function argument bound")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta")
    factory_call_audit = calls.audit(after, calls.functions(rng))

    # The factory image above has its own complete2345 and independent2323
    # inverses. Apply the separate exact four-function layer only after every
    # original source, helper, publication and dependency predicate has passed.
    factory_source, factory_functions = candidate, after
    dataflow = load(CURRENT / "rankn_int32_dataflow_v1/patch.py",
                    "nested_int32_exact_four_function_dataflow")
    candidate, dataflow_proof = dataflow.apply(factory_source)
    capture_proof(dataflow_proof)
    after = primitives.functions(candidate)
    dataflow_names = ("rankn_create_from_wire", "rankn_copy_contiguous",
                      "rankn_logical230_tensor", "rankn_logical231_tensor")
    need(tuple(dataflow.NAMES) == dataflow_names
         and tuple(after) == tuple(factory_functions) and len(after) == INTERMEDIATE_FUNCTIONS
         and dataflow_proof["parent"] == identity(factory_source)
         and dataflow_proof["source"] == identity(candidate)
         and dataflow_proof["complete_parent_inverse"]
         and dataflow_proof["changed_functions"] == list(dataflow_names)
         and dataflow_proof["new_functions"] == dataflow_proof["new_opcodes"] == [],
         "explicit four-function dataflow proof bound to the entire exact factory image")
    need({name for name in after if after[name] != factory_functions[name]} == set(dataflow_names)
         and sum(row["edits"] for row in dataflow_proof["changed_bodies"].values()) == 5,
         "exact final four function and five literal changes")
    unpatched = candidate
    for name in reversed(dataflow_names):
        need(after[name] != factory_functions[name]
             and primitives.abi(after[name]) == primitives.abi(factory_functions[name]),
             "only four exact dataflow bodies and their full signatures are changed")
        unpatched = primitives.once(unpatched, after[name], factory_functions[name])
    need(unpatched == factory_source, "entire final dataflow inverse recovers the factory image")
    recovered_final = unpatched[:-len(tail)]
    need(unpatched.endswith(tail), "the complete original appended factory source is retained")
    recovered_final = primitives.once(recovered_final, router,
        primitives.rename(after[FALLBACK], FALLBACK, "command"))
    for name in reversed(ledger["hooks"]):
        recovered_final = primitives.once(recovered_final, after[name], before[name])
    need(recovered_final == parent_raw,
         "both explicit final-image inverses recover every original2345 source byte")
    need(all(after[name] == factory_functions[name] for name in
             (*added, *ledger["hooks"], "command", FALLBACK)),
         "every original2323 donor reconstruction contribution remains identical in the final image")
    need(all(after[name] == factory_functions[name] for name in shared),
         "all imported factory dependency bodies remain unchanged by the separate dataflow layer")
    final_changed_names = {name for name in before if before[name] != after[name]}
    need(final_changed_names == changed_names | set(dataflow_names)
         and len(final_changed_names) == 13
         and HEADER + b"".join(after.values()) == candidate,
         "exact intermediate2357 extent with twelve additions and thirteen explicit parent body changes")
    need(primitives.external(after) == primitives.external(before),
         "final dataflow image has no new external runtime dependency")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "final full native function argument bound")
    dataflow_call_audit = calls.audit(after, calls.functions(rng))

    # Preserve the complete2357 factory/dataflow inverses above before adding
    # the separate private fill policies. The original2323 donor is unchanged.
    dataflow_source, dataflow_functions = candidate, after
    dataflow_changed_names = set(final_changed_names)
    fill = load(CURRENT / "rankn_int32_fill_v1/patch.py",
                "nested_int32_complete_private_fill_policy")
    candidate, fill_proof = fill.apply(dataflow_source, INTERMEDIATE_FUNCTIONS)
    capture_proof(fill_proof)
    after = primitives.functions(candidate)
    fill_names = ("rankn_int32_fill_index_admit", "rankn_int32_fill_legacy_views_admit",
                  "rankn_int32_fill_views_admit")
    need(tuple(fill.ADDED) == fill_names and tuple(fill.CHANGED) == ("rankn_fill_tensor",)
         and fill_proof["status"] == "PASS_COMPLETE_INT32_FILL_SOURCE_AND_POLICY_INVERSES"
         and fill_proof["parent"] == identity(dataflow_source)
         and fill_proof["source"] == identity(candidate)
         and fill_proof["parent_functions"] == INTERMEDIATE_FUNCTIONS
         and fill_proof["functions"] == FUNCTIONS
         and fill_proof["complete_parent_inverse"]
         and fill_proof["added_functions"] == list(fill_names)
         and fill_proof["changed_functions"] == ["rankn_fill_tensor"]
         and fill_proof["new_opcodes"] == []
         and fill_proof["global_index_and_view_admission_unchanged"]
         and fill_proof["existing_Int32_scalar_word_policy_unchanged"]
         and fill_proof["original_allocation_and_write_preflight_and_version_predicates_preserved"],
         "complete scoped fill source and original policy inverses on the exact2357 intermediate")
    need(tuple(after) == (*dataflow_functions, *fill_names)
         and len(after) == FUNCTIONS
         and set(after) == set(dataflow_functions) | set(fill_names)
         and {name for name in dataflow_functions if after[name] != dataflow_functions[name]}
             == {"rankn_fill_tensor"},
         "only three private policies and the original fill admission callee change")

    # Independently reverse the actual final bytes through all three layers.
    fill_tail = b"".join(after[name] for name in fill_names)
    need(candidate.endswith(fill_tail), "entire final private fill append region")
    restored_dataflow = candidate[:-len(fill_tail)]
    restored_dataflow = primitives.once(restored_dataflow, after["rankn_fill_tensor"],
                                       dataflow_functions["rankn_fill_tensor"])
    need(restored_dataflow == dataflow_source,
         "entire2360 source recovers every original2357 dataflow byte")
    restored_factory = restored_dataflow
    for name in reversed(dataflow_names):
        restored_factory = primitives.once(restored_factory, dataflow_functions[name],
                                           factory_functions[name])
    need(restored_factory == factory_source and restored_factory.endswith(tail),
         "complete final source recovers the original factory image and appended region")
    restored_parent = restored_factory[:-len(tail)]
    restored_parent = primitives.once(restored_parent, router,
        primitives.rename(after[FALLBACK], FALLBACK, "command"))
    for name in reversed(ledger["hooks"]):
        restored_parent = primitives.once(restored_parent, after[name], before[name])
    need(restored_parent == parent_raw,
         "complete final fill, dataflow and factory inverses recover every original2345 byte")
    need(all(after[name] == dataflow_functions[name] for name in
             (*added, *ledger["hooks"], "command", FALLBACK, *dataflow_names)),
         "every original2323 donor contribution and all four admitted dataflow bodies remain unchanged")
    need(all(after[name] == dataflow_functions[name] for name in shared),
         "all imported factory dependency bodies remain unchanged by the scoped fill layer")
    final_changed_names = {name for name in before if before[name] != after[name]}
    need(final_changed_names == dataflow_changed_names | {"rankn_fill_tensor"}
         and len(final_changed_names) == 14
         and len(expected_added | set(fill_names)) == 15
         and HEADER + b"".join(after.values()) == candidate,
         "exact final2360 extent with fifteen additions and fourteen original2345 body changes")
    need(primitives.external(after) == primitives.external(before),
         "final scoped fill image has no new external runtime dependency")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "final fill native function argument bound")
        need(not set(primitives.direct(body)) & {"ua_family", "tosgd_family"}
             and not re.search(rb'const\(\) \{"value":4088\}', body),
             "complete final image has no isolated session-family selector")
    call_audit = calls.audit(after, calls.functions(rng))
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every entire source and producer unchanged")
    report = dict(schema="heptatorch.nested-options-int32.source.v1",
        status="PASS_COMPLETE_NESTED_OPTIONS_INT32_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"], arguments={k: str(v) for k, v in paths.items()},
        parent=identity(parent_raw), parent_functions=2345,
        captured=identity(raw["captured"]), owned=identity(raw["owned"]),
        triangle_base=identity(raw["triangle_base"]), indices=identity(raw["indices"]),
        isolated_int32_donor=identity(raw["donor"]), independent_triangle_donor=identity(raw["triangle"]),
        complete_parent_inverse=True, complete_original_int32_donor_inverse=True,
        complete_original_indices2313_inverse=True, complete_independent_triangle_source_inverse=True,
        all_complete_receiving_and_donor_admissions_reexecuted=True,
        added_functions=sorted(expected_added | set(fill_names)), changed_parent_functions=sorted(final_changed_names),
        unchanged_parent_functions=len(before)-len(final_changed_names),
        factory_source=identity(factory_source), factory_functions=INTERMEDIATE_FUNCTIONS,
        factory_added_functions=sorted(expected_added),
        dataflow_source=identity(dataflow_source), dataflow_functions=INTERMEDIATE_FUNCTIONS,
        dataflow_changed_parent_functions=sorted(dataflow_changed_names),
        dataflow_unchanged_parent_functions=len(before)-len(dataflow_changed_names),
        factory_changed_parent_functions=sorted(changed_names),
        factory_unchanged_parent_functions=len(before)-len(changed_names),
        factory_complete_parent_inverse=True, complete_final_dataflow_parent_inverse=True,
        complete_final_to_original2345_source_inverse=True,
        complete_final_int32_dataflow_proof=dataflow_proof,
        complete_dataflow_to_factory_source_inverse=True, complete_final_fill_parent_inverse=True,
        complete_final_fill_to_original2345_source_inverse=True,
        complete_final_int32_fill_proof=fill_proof,
        exact_receiving_hook_inverses=hook_proofs,
        complete_audit_equivalence=equivalent, complete_audit_provenance_replayed=True,
        original_donor_hook_reconstruction_origins=donor_hook_origins,
        complete_unchanged_int32_kernels=list(NAMES),
        complete_unchanged_scoped_constructors=list(SCOPED[:2]),
        complete_unchanged_scoped_publication_functions=list(SCOPED[2:]),
        complete_scoped_function_original_inverses=scoped_proofs,
        exact_internal_count_functions=list(COUNTS), complete_count_dependency_closures=count_closures,
        complete_direct_helper_identities=direct_proofs, complete_transitive_helper_closures=closures,
        exact_transitive_receiving_policy_differences=differences,
        no_session_family_selector=True,
        no_public_I64_triangle_entry_imported=True, no_triangle_autograd_entry_imported=True,
        complete_original_logical_bodies_before_explicit_dataflow_layer_unchanged=True,
        complete_original_general_dataflow_bodies_before_explicit_patch=preserved_dataflow,
        all_final_logical_admission_changes_have_complete_original_body_inverses=True,
        opcode=OPCODE, protocol_version=1, dtype_id=7, dtype_width=4,
        output_rank=2, output_pair_limit=8388608,
        explicit_counter_semantics="unchanged original32-bit wrap and signed64 comparisons",
        inherited_dispatch_bodies_scanned=len(dispatch), inherited_opcode_collisions=collisions,
        complete_factory_call_audit=factory_call_audit,
        complete_dataflow_call_audit=dataflow_call_audit, complete_call_audit=call_audit, inputs=inputs,
        inherited_factory_paths_extended=True, original_six_dtype_full_same_image_regressions_required=True,
        general_Int32_constructor_source_admitted=True, Int32_logical_source_admitted=True,
        private_Int32_fill_source_admitted=True, native_fill_changed_functions=1,
        native_fill_private_functions=3, fill_mutation_opcode=163,
        Int32_arithmetic_admitted=False, private_dtype3_admitted=False,
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        original_receiving_populations_executed_on_this_image=False,
        original_Int32_populations_executed_on_this_image=False,
        old_image_evidence_transferred=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return candidate, report


def main():
    need(__debug__, "complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (*ARGUMENTS, "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(*(getattr(args, name) for name in ARGUMENTS))
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(
        json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "entire emitted HIA source readback")
    print(json.dumps({key: report[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
