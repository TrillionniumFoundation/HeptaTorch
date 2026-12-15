#!/usr/bin/env python3
"""Add unchanged logical230/231 kernels to the exact nested dual-options2330 source."""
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
FUNCTIONS = 2345
PREFIX = "hianestedlogical"
OPTIONS = dict(bytes=7205603, sha256="1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820")
LOGICAL = dict(sha256="7554b2745005b5187836f1d520dada9ba6e69de9d7a8c041fc954426fed25dac")
AXES = dict(sha256="b9174dba5596fe2fe7bbf0af82a3852fd578f1279ebee159bed307823e5d865a")
MODULES = {
    "nested_dual_options_v1/compose.py": "1af1c36c6b7a7d1ff349c45dda61976f7f7e835cb119a15d6386b3f9320df4be",
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "rankn_logical_reduce230_v1/compose.py": "4d21a72d26cefa4a10b6c75af53e55640fbee28eca6c82b43e2c9ed961514f9e",
    "rankn_logical_reduce230_v1/profile.json": "e544488269c9e5c80bca642311694e2d2f57494ed54d866f6fb54aba2ccd5444",
    "rankn_logical_reduce230_v1/kernels.hepta": "f2d9f9ca8db3d12592fe9170426545b84baead205254b792827cc41402fd30f7",
    "rankn_logical_reduce230_v1/command.hepta": "02492d1bbfc3477b9d895bcc4f5c30945a081f3528117d45320ef49aa045ba3e",
    "rankn_logical_axes231_v1/compose.py": "0e199070ac61a47ec3143d57f2cc3dbae8af844393861d067eafb7f6c3030496",
    "rankn_logical_axes231_v1/profile.json": "eade695d9521d6484ead8ff50d4cdcec1936a35730007213ccea3d9a99137410",
    "rankn_logical_axes231_v1/kernels.hepta": "0fa9a1af0f68e9e8f69f9268e3e15a1fdb62df8ac04bfe8b12258a0f2f26b2f8",
    "rankn_logical_axes231_v1/command.hepta": "cb4b39a4944d25f87dd4a7a5658c6c57489718a8ac30ce896099a9238f44d67c",
}
DIRECT_HELPERS = {
    "alloc", "dptr", "dtype_width", "getr", "getw", "logical_truth", "putw",
    "rankn_checked_linear_offset", "rankn_clone_common_available", "rankn_created_result",
    "rankn_descriptor_valid", "rankn_i64_binary_count", "rankn_i64_binary_strides",
    "rankn_i64_multi_mask", "rankn_i64_multi_output_index", "rankn_i64_multi_rank",
    "rankn_i64_multi_shape", "rankn_make_descriptor", "rankn_previous_public_node",
    "rankn_shape_base", "rankn_stride_base", "rankn_wire_range", "so_storage_live",
    "so_uget", "tensor_dtype", "terror", "typed_load", "typed_store", "view_ro211_lookup",
}
POLICY_ROOTS = (
    "rankn_descriptor_valid", "tosgd_previous_descriptor_valid", "tosgd_descriptor_extension",
    "u1542_rankn_adview_base_valid", "u1542_rankn_adview_descriptor_valid",
    "u1542_rankn_adview_public_state_valid", "view_ro211_lookup",
)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete single-link input")
    raw = path.read_bytes()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    after = path.lstat()
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and len(raw) == before.st_size, "whole unchanged source input")
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def layer(parent, kernels, router, opcode, expected_names, primitives):
    before = primitives.functions(parent)
    added = primitives.functions(kernels)
    alias_name = "rankn_logical" + str(opcode) + "_previous_command"
    need(tuple(added) == expected_names and tuple(primitives.functions(router)) == ("command",),
         "entire fixed logical function and router population")
    need(not set(added) & set(before) and alias_name not in before, "no existing function overwritten")
    dispatch = {name: body for name, body in before.items() if "command" in name or name == "entry"}
    expression = rb'\{\s*"value"\s*:\s*' + str(opcode).encode() + rb'\s*\}'
    collisions = [name for name, body in dispatch.items() if re.search(expression, body)]
    need(not collisions, "explicit logical opcode is vacant in the entire receiving dispatch")
    alias = primitives.rename(before["command"], "command", alias_name)
    tail = alias + kernels
    need(parent.count(before["command"]) == 1, "one complete current outer command")
    candidate = parent.replace(before["command"], router, 1) + tail
    after = primitives.functions(candidate)
    need(len(after) == len(before) + len(added) + 1
         and [n for n in before if before[n] != after[n]] == ["command"],
         "all receiving non-router function bodies preserved in order")
    recovered_command = primitives.rename(after[alias_name], alias_name, "command")
    need(candidate.endswith(tail) and candidate[:-len(tail)].count(router) == 1,
         "complete ordered logical append region and one router")
    inverse = candidate[:-len(tail)].replace(router, recovered_command, 1)
    need(inverse == parent, "whole receiving parent recovered without a source wildcard")
    need(primitives.external(before) == primitives.external(after), "no new external runtime imports")
    return candidate, dict(opcode=opcode, wire_version=1, before=identity(parent),
        after=identity(candidate), parent_functions=len(before), functions=len(after),
        alias=alias_name, alias_body=identity(alias), kernels=identity(kernels), router=identity(router),
        added_functions=[alias_name, *added], changed_functions=["command"],
        whole_parent_inverse=True, inherited_opcode_collisions=collisions,
        inherited_dispatch_bodies_scanned=len(dispatch))


def compose(parent, parent_admission, options, logical, logical_admission, axes, axes_admission):
    paths = {name: Path(path).resolve(strict=True) for name, path in (
        ("parent", parent), ("parent_admission", parent_admission), ("options", options),
        ("logical", logical), ("logical_admission", logical_admission),
        ("axes", axes), ("axes_admission", axes_admission))}
    captured = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "whole explicitly pinned source input: " + str(path))
        need(str(path) not in captured or captured[str(path)] == fact, "unchanged repeated input")
        captured[str(path)] = fact
        return raw

    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "nested_logical_complete_source")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "nested_logical_complete_ssa")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "nested_logical_complete_calls")
    recipient = load(CURRENT / "nested_dual_options_v1/compose.py", "nested_logical_exact_recipient")
    logical_composer = load(CURRENT / "rankn_logical_reduce230_v1/compose.py", "nested_logical_exact230")
    axes_composer = load(CURRENT / "rankn_logical_axes231_v1/compose.py", "nested_logical_exact231")

    parent_raw = capture(paths["parent"])
    parent_proof = json.loads(capture(paths["parent_admission"]))
    need(parent_proof["schema"] == "heptatorch.nested-dual-options.source.v1"
         and parent_proof["functions"] == 2330 and parent_proof["prefix"] == "hianesteddual",
         "one explicit complete nested dual-options2330 source profile")
    names = ("parent", "parent_admission", "base", "donor", "donor_admission")
    reproduced_parent, reproduced_parent_proof = recipient.compose(
        *(Path(parent_proof["arguments"][name]) for name in names))
    need(parent_raw == reproduced_parent and parent_proof == reproduced_parent_proof
         and parent_proof["source"] == identity(parent_raw),
         "complete exact receiving source and every nested/training/dual ancestor inverse reproduced")
    for path, fact in parent_proof["inputs"].items():
        capture(path, fact)

    options_raw = capture(paths["options"], OPTIONS)
    logical_raw = capture(paths["logical"], LOGICAL)
    logical_proof = json.loads(capture(paths["logical_admission"]))
    logical_rebuilt, logical_proof_rebuilt = logical_composer.compose(paths["options"])
    need(logical_rebuilt == logical_raw and logical_proof_rebuilt == logical_proof
         and logical_proof["functions"] == 2322 and logical_proof["parent"] == OPTIONS,
         "entire corrected logical2322 source and original options2317 inverse reproduced")
    axes_raw = capture(paths["axes"], AXES)
    axes_proof = json.loads(capture(paths["axes_admission"]))
    axes_rebuilt, axes_proof_rebuilt = axes_composer.compose(paths["logical"])
    need(axes_rebuilt == axes_raw and axes_proof_rebuilt == axes_proof
         and axes_proof["functions"] == 2332 and axes_proof["ancestor_options2317"] == OPTIONS,
         "entire corrected axes2332 source and both original donor inverses reproduced")
    for proof in (logical_proof, axes_proof):
        for path, fact in proof["input_files"].items():
            capture(path, fact)

    receiving = primitives.functions(parent_raw)
    donor = primitives.functions(axes_raw)
    need(len(receiving) == 2330 and len(donor) == 2332
         and len(primitives.functions(options_raw)) == 2317, "three exact complete source populations")
    candidate, layer_proofs = parent_raw, []
    kernels_by_name = {}
    for opcode, package, expected in (
        (230, "rankn_logical_reduce230_v1", logical_composer.ADDED),
        (231, "rankn_logical_axes231_v1", axes_composer.ADDED),
    ):
        kernels = capture(CURRENT / package / "kernels.hepta")
        router = capture(CURRENT / package / "command.hepta")
        local = primitives.functions(kernels)
        need(all(donor[name] == body for name, body in local.items()),
             "every entire corrected donor kernel retained without an implementation edit")
        kernels_by_name.update(local)
        candidate, proof = layer(candidate, kernels, router, opcode, expected, primitives)
        layer_proofs.append(proof)
    merged = primitives.functions(candidate)
    expected_added = set(kernels_by_name) | {"rankn_logical230_previous_command", "rankn_logical231_previous_command"}
    need(len(kernels_by_name) == 13 and len(merged) == FUNCTIONS and set(merged)-set(receiving) == expected_added,
         "exact13 unchanged kernels and two complete dispatcher aliases")
    need({n for n in receiving if merged[n] != receiving[n]} == {"command"},
         "every existing nested, numeric, VJP, optimizer, ownership and lifetime function unchanged")
    need(all(merged[name] == body for name, body in kernels_by_name.items()),
         "both complete donor numerical and refusal implementations unchanged")
    need(merged["rankn_logical230_previous_command"] ==
         primitives.rename(receiving["command"], "command", "rankn_logical230_previous_command"),
         "entire original nested public dispatch remains the unchanged logical fallthrough")
    need(merged["rankn_logical231_previous_command"] ==
         primitives.rename(capture(CURRENT / "rankn_logical_reduce230_v1/command.hepta"),
                           "command", "rankn_logical231_previous_command"),
         "entire original logical230 dispatcher preserved under axis dispatch")

    direct = {callee for body in kernels_by_name.values() for callee in primitives.direct(body)} - set(kernels_by_name)
    need(direct == DIRECT_HELPERS and len(direct) == 29, "exact complete logical direct helper population")
    direct_proofs = {}
    for name in sorted(direct):
        need(name in receiving and name in donor
             and receiving[name] == donor[name] == merged[name],
             "whole original direct helper body unchanged in the exact recipient: " + name)
        direct_proofs[name] = dict(body=identity(receiving[name]), abi=primitives.abi(receiving[name]),
                                  whole_donor_and_receiving_body_identical=True)

    # The donor's session-family wrappers are not imported. Record every
    # receiving dependency and every same-name policy difference, and prove
    # those exact bodies through the full pinned receiving composer above.
    closures, policy_differences, shared = {}, {}, set()
    for root in sorted(kernels_by_name):
        closure = primitives.closure(merged, root)
        inherited = [name for name in closure["functions"] if name in receiving]
        shared.update(inherited)
        closures[root] = dict(complete_transitive_functions=closure["functions"],
                              complete_external_dependencies=closure["external"],
                              receiving_bodies={name: identity(receiving[name]) for name in inherited})
    for name in sorted(shared & set(donor)):
        need(primitives.abi(receiving[name]) == primitives.abi(donor[name]),
             "full shared transitive callable ABI remains identical: " + name)
        if receiving[name] != donor[name]:
            policy_differences[name] = dict(donor=identity(donor[name]), receiving=identity(receiving[name]),
                receiving_body_unchanged=merged[name] == receiving[name],
                exact_receiving_source_and_all_ancestor_inverses_reexecuted=True)
    for name in POLICY_ROOTS:
        need(name in receiving and name in donor and merged[name] == receiving[name],
             "whole typed read-only/admission policy retained: " + name)
    need("tosgd_previous_descriptor_valid" in policy_differences
         and "u1542_rankn_adview_public_state_valid" in policy_differences,
         "both explicit receiving per-node policies replace isolated donor session dispatch")
    policy_roots = {name: dict(donor=identity(donor[name]), receiving=identity(receiving[name]),
        donor_callees=primitives.direct(donor[name]), receiving_callees=primitives.direct(receiving[name]),
        body_identical=donor[name] == receiving[name]) for name in POLICY_ROOTS}
    families = {name: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
                for name, body in merged.items()
                if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    offsets = [name for name, body in merged.items() if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not families and not offsets and not any(name.startswith(("ua_", "ua2019_", "ua2071_", "ua2077_")) for name in merged),
         "the full successor has no session-family selector or imported isolated wrappers")
    need(primitives.external(merged) == primitives.external(receiving),
         "entire successor external dependency set unchanged")
    for name, body in merged.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "whole native callable ABI argument bound")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta",
                  dict(sha256="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"))
    call_audit = calls.audit(merged, calls.functions(rng))

    # Replay the inverse from the final emitted image, including both
    # ordered tails, rather than relying only on intermediate booleans.
    recovered = candidate
    for proof in reversed(layer_proofs):
        opcode = proof["opcode"]
        package = "rankn_logical_reduce230_v1" if opcode == 230 else "rankn_logical_axes231_v1"
        functions = primitives.functions(recovered)
        alias = functions[proof["alias"]]
        router = capture(CURRENT / package / "command.hepta")
        tail = alias + capture(CURRENT / package / "kernels.hepta")
        need(recovered.endswith(tail) and recovered[:-len(tail)].count(router) == 1,
             "complete final-image layer extent")
        recovered = recovered[:-len(tail)].replace(
            router, primitives.rename(alias, proof["alias"], "command"), 1)
        need(identity(recovered) == proof["before"], "whole intermediate receiving inverse")
    need(recovered == parent_raw, "the entire final2345 image inverts to exact nested2330")
    capture(HERE / "compose.py")
    for path, fact in captured.items():
        need(identity(read(path)) == fact, "complete source input/producer rechecked")
    report = dict(schema="heptatorch.nested-options-logical.source.v1",
        status="PASS_COMPLETE_NESTED_OPTIONS_LOGICAL_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"], arguments={k: str(v) for k, v in paths.items()},
        parent=identity(parent_raw), parent_functions=2330, options=OPTIONS,
        logical_donor=identity(logical_raw), axes_donor=identity(axes_raw),
        complete_parent_inverse=True, complete_both_donor_inverses=True,
        complete_receiving_and_donor_admissions_reexecuted=True, layers=layer_proofs,
        added_functions=sorted(expected_added), changed_parent_functions=["command"],
        unchanged_parent_functions=2329, unchanged_complete_donor_kernels=sorted(kernels_by_name),
        original_nested_training_numeric_vjp_owner_release_bodies_unchanged=True,
        inherited_opcode230_collisions=layer_proofs[0]["inherited_opcode_collisions"],
        inherited_opcode231_collisions=layer_proofs[1]["inherited_opcode_collisions"],
        complete_direct_helper_identities=direct_proofs,
        complete_transitive_helper_closures=closures,
        explicit_transitive_receiver_policy_differences=policy_differences,
        explicit_typed_readonly_policy_roots=policy_roots,
        receiver_policy_differences_admitted_only_by_exact_complete_parent_recomposition=True,
        no_session_family_selector=True, selector_census=dict(functions=FUNCTIONS,
            family_callees=families, selector_offset_functions=offsets),
        new_opcodes=[230, 231], new_request_modes=[], new_optimizer_kinds=[],
        complete_call_audit=call_audit, inputs=captured,
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        finite_logical_populations_executed_on_this_image=False,
        old_image_evidence_transferred=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return candidate, report


def main():
    need(__debug__, "complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "parent-admission", "options", "logical", "logical-admission",
                 "axes", "axes-admission", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.parent_admission, args.options, args.logical,
                             args.logical_admission, args.axes, args.axes_admission)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "complete emitted source readback")
    print(json.dumps({key: report[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
