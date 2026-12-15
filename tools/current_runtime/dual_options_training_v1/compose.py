#!/usr/bin/env python3
"""Graft the complete options2317 training delta onto corrected dual2182."""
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
BASE = dict(bytes=6837493, sha256="e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d")
TRAINING = dict(bytes=7205603, sha256="1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820")
FUNCTIONS = 2307
PREFIX = "hiadualoptions"
EDITS_SHA = "95c5cfd838ca739beba9268d748413f5be7e3b2af169fdd8359be79bf19a26fd"
CHANGES_SHA = "bdd1baa4aaa45f24a3decace2a90b4349f92745ed3f8f122e7da5c1ef286a6cc"
MODULES = {
    "dual_roll_actual_v1/compose.py": "4404fba19268211f800709cb9fe7c001e452d3d7a808aaf5092a358e92633e3c",
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
}
TRAINING_CHANGED = {
    "command", "u1542_rankn_adview_command", "tb220_grad_valid", "tb221_contiguous",
    "tb220_backward", "tb221_vjp_tensor", "tb221_vjp_admit", "owned_optimizer_command",
    "optimizer_audit_record", "u1542_rankn_adview_base_valid", "tb220_bound_base_layout",
    "rankn_descriptor_valid", "rankn_views_base_private", "rankn_views_admit",
}
CONFLICTS = {"command", "u1542_rankn_adview_base_valid", "rankn_descriptor_valid"}
GLUE = {
    "tsgd229_previous_command": "command",
    "tosgd_previous_base_valid": "u1542_rankn_adview_base_valid",
    "tosgd_previous_descriptor_valid": "rankn_descriptor_valid",
}
LOCAL_BASE_CHANGES = {"rankn_views_base_private", "rankn_views_admit"}
LOCAL_VALIDATORS = {
    "tosgd_parameter_valid", "tosgd_private_tensor", "tosgd_owned_gate", "tosgd_descriptor_extension",
} | LOCAL_BASE_CHANGES
OCCURRENCES = {
    "tosgd_max_previous_occurrence", "tosgd_max_occurrence", "tosgd_wd_occurrence",
    "tosgd_try_plain_occurrence", "tosgd_try_max_occurrence", "tosgd_try_wd_occurrence",
    "tosgd_options_occurrence",
}
LOCAL_CHANGES = LOCAL_VALIDATORS | OCCURRENCES | {"tsgd229_step"}
PROTECTED_TRAINING = {
    "optimizer_defaults", "tosgd_defaults", "tosgd_create", "tosgd_fill_group",
    "tosgd_plan_group", "tosgd_commit_group", "tosgd_try_step_execute", "tosgd_try_command",
    "tosgd_try_emit_response", "tosgd_try_dispose_plan", "tosgd_state_inventory",
    "tosgd_publish", "tosgd_drop", "tosgd_audit_entry", "tosgd_checked_alpha",
    "tosgd_momentum_update", "tosgd_new_momentum", "tsgd229_update",
    "tosgd_options_multiply", "tosgd_options_add_buffer", "tosgd_options_add_out",
    "tosgd_options_momentum_update", "tosgd_options_nesterov_gradient",
    "tosgd_options_dampening_alpha", "tosgd_options_alpha64_valid", "tosgd_options_alpha_cast",
    "tosgd_options_alpha_error", "tosgd_options_update", "tosgd_try_catch_group", "tosgd_try_payload",
    "tosgd_private_tensor_retain", "tosgd_private_tensor_release",
    "tosgd_unbound_layout", "tosgd_bound_layout", "tosgd_momentum_layout", "tosgd_momentum_valid",
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary singly linked whole input")
    raw = path.read_bytes()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    after = path.lstat()
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and len(raw) == before.st_size, "stable complete input")
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def derive_admission(functions, ledger):
    need(ledger["schema"] == "heptatorch.dual-options-training.admission-edits.v1"
         and set(ledger["functions"]) == LOCAL_CHANGES, "exact fourteen local admission edits, including both momentum-view base hooks")
    output, proofs = {}, {}
    for name, row in ledger["functions"].items():
        original = functions[name]
        need(identity(original) == row["before"], "whole frozen training admission body: " + name)
        body = original
        for edit in row["edits"]:
            before, after = edit["before"].encode(), edit["after"].encode()
            need(before != after and edit["count"] == 1 and body.count(before) == 1,
                 "one explicit family-only source edit: " + name)
            body = body.replace(before, after, 1)
        need(identity(body) == row["after"], "whole declared local-admission result: " + name)
        inverse = body
        for edit in reversed(row["edits"]):
            before, after = edit["before"].encode(), edit["after"].encode()
            need(inverse.count(after) == 1, "unique complete local-admission inverse: " + name)
            inverse = inverse.replace(after, before, 1)
        need(inverse == original, "complete original function recovered: " + name)
        need(b'"function":"ua_family"' not in body and b'"function":"tosgd_family"' not in body,
             "no session-family predicate remains in the adapted local function")
        output[name] = body
        proofs[name] = dict(before=identity(original), after=identity(body),
                            edits=row["edits"], complete_literal_inverse=True)
    return output, proofs


def compose(parent, parent_admission, base, training):
    paths = {name: Path(path).resolve(strict=True) for name, path in (
        ("parent", parent), ("parent_admission", parent_admission), ("base", base), ("training", training))}
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        actual = identity(raw)
        need(expected is None or all(actual[key] == value for key, value in expected.items()),
             "whole fixed source input: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == actual, "consistent complete input")
        inputs[str(path)] = actual
        return raw

    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "dual_options_complete_source")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "dual_options_training_source")
    actual_roll = load(CURRENT / "rankn_roll_actual_v1/compose.py", "dual_options_whole_call_audit")
    dual = load(CURRENT / "dual_roll_actual_v1/compose.py", "dual_options_exact_parent")
    parent_raw = capture(paths["parent"])
    parent_proof = json.loads(capture(paths["parent_admission"]))
    arguments = parent_proof["arguments"]
    regenerated, regenerated_proof = dual.compose(
        *(Path(arguments[key]) for key in ("parent", "dual", "common", "roll")))
    need(regenerated == parent_raw and regenerated_proof == parent_proof,
         "complete corrected dual parent and every source inverse reproduced")
    for path, fact in parent_proof["inputs"].items():
        capture(path, fact)
    base_raw, training_raw = capture(paths["base"], BASE), capture(paths["training"], TRAINING)
    d, b, t = (primitives.functions(raw) for raw in (parent_raw, base_raw, training_raw))
    need((len(d), len(b), len(t)) == (2182, 2191, 2317), "three complete exact input populations")
    need(list(t)[:len(b)] == list(b), "the entire original training base remains in order")
    changes = {name for name in b if t[name] != b[name]}
    additions = {name: body for name, body in t.items() if name not in b}
    need(changes == TRAINING_CHANGED and len(additions) == 126,
         "exact complete 14-function/126-addition training delta")
    need(not set(additions) & set(d) and changes <= set(d), "training additions are disjoint from dual/layout")
    need({name for name in changes if d[name] != b[name]} == CONFLICTS,
         "exact three shared-function integration conflicts")
    absent = set(b) - set(d)
    need(len(absent) == 37 and all(name.startswith(("ua2019_", "ua2071_", "ua2077_", "ua_"))
                                  for name in absent),
         "only the complete isolated-family support population is absent from the receiving parent")
    training_base_inverse = HEADER + b"".join(b[name] if name in changes else t[name] for name in b)
    need(training_base_inverse == base_raw, "complete options2317-to-guarded2191 training delta inverse")

    merged = dict(d)
    merged.update({name: t[name] for name in b if name in changes})
    merged.update(additions)
    glue_proofs = {}
    for alias, source in GLUE.items():
        expected = primitives.rename(b[source], source, alias)
        need(t[alias] == expected, "whole isolated previous-body alias: " + alias)
        replacement = primitives.rename(d[source], source, alias)
        need(primitives.rename(replacement, alias, source) == d[source],
             "whole dual previous-body alias inverse: " + alias)
        merged[alias] = replacement
        glue_proofs[alias] = dict(original_source=source, training=identity(expected),
                                  dual=identity(replacement), whole_dual_body_preserved=True)
    need(t["tosgd_previous_bound_layout"] ==
         primitives.rename(d["tb220_bound_base_layout"], "tb220_bound_base_layout",
                           "tosgd_previous_bound_layout"),
         "the entire original unowned bound-layout validator is common")
    for alias, source in (("tmv_previous_views_base_private", "rankn_views_base_private"),
                          ("tmv_previous_views_admit", "rankn_views_admit")):
        need(t[alias] == primitives.rename(d[source], source, alias),
             "whole common view body under the momentum-view extension")

    family_callers = {name for name, body in merged.items() if b'"function":"ua_family"' in body}
    need(family_callers == OCCURRENCES | {"tsgd229_step", "tosgd_family"},
         "entire nine-function dependency on the former session-family word")
    indirect = {name for name, body in merged.items() if b'"function":"tosgd_family"' in body}
    need(indirect == LOCAL_VALIDATORS,
         "all six indirect session-family checks accounted for: " + repr(sorted(indirect)))
    ledger_raw = capture(HERE / "admission-edits.json", dict(sha256=EDITS_SHA))
    local, admission_proofs = derive_admission(t, json.loads(ledger_raw))
    authored = capture(HERE / "changes.hepta", dict(sha256=CHANGES_SHA))
    need(parser.functions(authored) == local and b"".join(local.values()) == authored,
         "every complete authored local-admission body matches its frozen literal derivation")
    merged.update(local)
    removed = merged.pop("tosgd_family")
    need(removed == t["tosgd_family"], "only the now-unused isolated-family admission helper removed")
    need(len(merged) == FUNCTIONS and list(merged) ==
         list(d) + [name for name in additions if name != "tosgd_family"],
         "complete dual order plus the full ordered training extension")
    need(not any(name.startswith(("ua2019_", "ua2071_", "ua2077_", "ua_")) for name in merged),
         "no isolated-family runtime functions copied into the candidate")
    remaining_family_callees = {
        name: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
        for name, body in merged.items()
        if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    remaining_selector_offset_functions = sorted(
        name for name, body in merged.items() if re.search(rb'const\(\) \{"value":4088\}', body))
    need(not remaining_family_callees and not remaining_selector_offset_functions,
         "no session selector reads, writes or undeclared compatibility shim: "
         + repr((remaining_family_callees, remaining_selector_offset_functions)))
    need({name for name in d if merged[name] != d[name]} == TRAINING_CHANGED,
         "all other complete dual and corrected-layout bodies unchanged")
    need(all(merged[name] == t[name] for name in TRAINING_CHANGED - LOCAL_BASE_CHANGES),
         "all twelve non-admission training hooks preserved as whole bodies")
    need(LOCAL_BASE_CHANGES <= set(admission_proofs),
         "both complete momentum-view base hooks have explicit full-body admission inverses")
    modified_added = {name for name in additions if name in merged and merged[name] != t[name]}
    need(modified_added == (LOCAL_CHANGES - LOCAL_BASE_CHANGES) | set(GLUE),
         "only twelve added-function admissions and three explicit prior-body aliases differ")
    for name in PROTECTED_TRAINING:
        need(merged[name] == t[name], "protected entire training numeric/state/Owner body: " + name)
    for name in ("entry", "state_header", "gradient_binding", "gradient_reference_retain",
                 "gradient_reference_release", "gradient_unbind", "dtype_original_gradient_audit",
                 "dtype_original_graph_node_release", "tensor_row_release", "private_tensor"):
        need(merged[name] == d[name], "protected complete dual shared policy: " + name)

    candidate = HEADER + b"".join(merged.values())
    need(primitives.functions(candidate) == merged, "complete candidate HIA extent and declarations")
    dual_inverse = HEADER + b"".join(d[name] if name in changes else merged[name] for name in d)
    need(dual_inverse == parent_raw, "entire corrected dual2182 parent recovered byte for byte")
    # Recover every training extension from the emitted candidate. Only the
    # three declared previous-body grafts, fourteen reversible admission bodies
    # and removed redundant helper need an explicit inverse. Unmodified
    # isolated-base policies come from the separately pinned common base.
    recovered = {}
    for name in t:
        if name in admission_proofs:
            body = merged[name]
            for edit in reversed(admission_proofs[name]["edits"]):
                before, after = edit["before"].encode(), edit["after"].encode()
                need(body.count(after) == 1, "whole candidate training-admission inverse")
                body = body.replace(after, before, 1)
            recovered[name] = body
        elif name in b:
            recovered[name] = merged[name] if name in changes else b[name]
        elif name == "tosgd_family":
            recovered[name] = removed
        elif name in GLUE:
            recovered[name] = primitives.rename(b[GLUE[name]], GLUE[name], name)
        else:
            recovered[name] = merged[name]
    training_inverse = HEADER + b"".join(recovered.values())
    need(training_inverse == training_raw, "entire options2317 donor recovered byte for byte")
    need(primitives.external(merged) == primitives.external(d), "no additional external runtime dependency")
    for name, body in merged.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "whole-function callable ABI bound")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta",
                  dict(sha256="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"))
    call_audit = actual_roll.audit(merged, actual_roll.functions(rng))
    capture(HERE / "compose.py")
    for path, expected in inputs.items():
        need(identity(read(Path(path))) == expected, "entire source integration input unchanged")

    proof = dict(schema="heptatorch.dual-options-training.source.v1",
        status="PASS_COMPLETE_DUAL_AND_TRAINING_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"], arguments={key: str(path) for key, path in paths.items()},
        dual_parent=identity(parent_raw), isolated_training_base=identity(base_raw),
        training_donor=identity(training_raw), changed_dual_functions=sorted(changes),
        training_additions=126, retained_training_additions=125, removed_functions=["tosgd_family"],
        complete_dual_parent_inverse=True, complete_training_donor_inverse=True,
        complete_training_base_inverse=True, complete_dual_parent_admission_reexecuted=True,
        shared_function_conflicts=sorted(CONFLICTS), complete_previous_body_grafts=glue_proofs,
        local_admission_inverses=admission_proofs,
        local_base_admission_functions=sorted(LOCAL_BASE_CHANGES),
        original_training_hooks_unchanged=sorted(TRAINING_CHANGED - LOCAL_BASE_CHANGES),
        session_family_callee_census=dict(original_direct_callers=sorted(family_callers),
            original_indirect_callers=sorted(indirect), remaining_family_callees=remaining_family_callees,
            remaining_selector_offset_functions=remaining_selector_offset_functions,
            removed_family_accessors=["tosgd_family"], complete_functions_examined=len(merged)),
        unchanged_training_numeric_state_and_Owner_functions={
            name: identity(merged[name]) for name in sorted(PROTECTED_TRAINING)},
        no_session_family_selector=True, no_constant_family_compatibility_shim=True,
        training_scope="Existing typed leaf/layout/gradient validity predicates replace global session-family admission.",
        new_opcodes=[], new_optimizer_kinds=[], new_request_modes=[],
        complete_call_audit=call_audit, inputs=inputs,
        source_only=True, native_built=False, native_executed=False,
        fresh_mixed_training_reference_executed=False, mixed_training_coupling_qualified=False,
        parent_native_qualification_transferred=False, runtime_qualified=False,
        general_autograd_qualified=False, full_pytorch_rewrite_complete=False)
    return candidate, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "parent-admission", "base", "training", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "complete source assertions enabled")
    candidate, proof = compose(args.parent, args.parent_admission, args.base, args.training)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(candidate)
    (args.output / "source-admission.json").write_text(
        json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == candidate, "whole emitted HIA readback")
    print(json.dumps({key: proof[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
