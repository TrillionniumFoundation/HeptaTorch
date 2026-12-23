"""Compose the frozen original35 control successors without numerical credit."""
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("successor control source: " + message)


def load(path, raw, role):
    value = types.ModuleType(role)
    value.__file__ = str(path)
    sys.modules[role] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def derive(rewrite, original, rows, allowed=None):
    current = original
    edits = []
    for label, before, after in rows:
        if before == after:
            continue
        old, new = before.encode(), after.encode()
        need(old and current.count(old) == 1 and new not in current, "one unique declared source anchor: " + label)
        current = current.replace(old, new, 1)
        edits.append(dict(label=label, before=before, after=after, count=1))
    before_defs, after_defs = rewrite.definitions(original), rewrite.definitions(current)
    need(before_defs.keys() == after_defs.keys(), "complete original definition inventory")
    changed = sorted(name for name in before_defs if before_defs[name] != after_defs[name])
    need(allowed is None or changed == sorted(allowed), "only explicitly permitted source admission definitions")
    result, proof = rewrite.derive(original, edits, changed)
    need(result == current, "whole independently reconstructed source stage")
    return result, proof


def append_stage(derived, records, relative, after, proof):
    before = derived[relative]
    need(proof["original_sha256"] == sha(before) and proof["derived_sha256"] == sha(after)
         and proof["whole_file_inverse_exact"] is True, "complete source stage identity")
    entry = records["files"].setdefault(relative, dict(original_sha256=sha(before), stages=[]))
    entry["stages"].append(proof)
    entry["derived_sha256"] = sha(after)
    derived[relative] = after


def apply(derived, records, preparer, rewrite, repository, inputs, observer_pins, profile):
    repository = Path(repository)
    need(HERE == repository / "tools/current_runtime/successor_admission", "actual source adapter repository")
    inputs.bind(Path(__file__).resolve())
    for relative, expected in observer_pins.items():
        inputs.bind(repository / relative, expected)

    def frozen(relative, role):
        return load(repository / relative, inputs.bind(repository / relative, observer_pins[relative]), role)

    prefix = "tools/current_runtime/"
    semantic = frozen(prefix + "canonical927_integration/semantic_adapter.py", "successor_frozen_semantic_adapter")
    manifest = json.loads(inputs.bind(repository / (prefix + "canonical927_integration/semantic-api.json"),
                                      observer_pins[prefix + "canonical927_integration/semantic-api.json"]))
    derived, records = preparer.semantic_plan(derived, records, semantic, manifest)
    half = frozen(prefix + "canonical933_admission/recipes_f64_controls.py", "successor_frozen_Half_controls")
    derived, records = preparer.f64_control_plan(derived, records, half)
    typed = frozen(prefix + "canonical933_admission/recipes_typed_controls.py", "successor_frozen_typed_controls")
    derived, records = preparer.typed_control_plan(derived, records, typed)
    sqrt = frozen(prefix + "canonical972_admission/recipes_f64_sqrt_controls.py", "successor_frozen_F64_sqrt_controls")
    sqrt_proofs = {}
    for relative in sqrt.TARGETS:
        before = derived[relative]
        after, proof = sqrt.apply(relative, before)
        restored, inverse = sqrt.restore(relative, after)
        need(restored == before and proof == inverse and proof["whole_file_inverse_exact"]
             and len(proof["unique_replacement_sites"]) == 7, "all seven original F64 sqrt control sites")
        rows = [("F64sqrt:" + site["function"], site["before"], site["after"])
                for site in proof["unique_replacement_sites"]]
        planned, stage = derive(rewrite, before, rows)
        need(planned == after, "independent full F64 sqrt source stage")
        stage["original_successor_proof"] = proof
        append_stage(derived, records, relative, after, stage)
        sqrt_proofs[relative] = proof
    need(records["semantic_files"] == 18 and records["semantic_replacements"] == 50
         and records["f64_control_files"] == 2 and records["f64_control_replacements"] == 10
         and records["typed_control_files"] == 1 and records["typed_control_replacements"] == 6
         and len(sqrt_proofs) == 2, "all original source successor denominators")
    records.update(f64_sqrt_control_files=2, f64_sqrt_control_replacements=14,
                   strict_F64_sqrt_reference_rows_required=2, f64_sqrt_source_proofs=sqrt_proofs)

    extras = {}
    audit_relative = "tools/current_runtime/half_view_owner_audit/geometry_v2/audit.hepta"
    extras[audit_relative] = inputs.bind(repository / audit_relative,
        "3e1e9874407af28920fce076660aa1159f0702fd66959d72e0fa717a3e0f070f")
    original_half = inputs.bind(repository / "tests/f64_half_controls/native.py",
                                observer_pins["tests/f64_half_controls/native.py"])
    half_native, half_policy_proof = derive(rewrite, original_half, [
        ("actual parameter-policy entry", "policy_path=ROOT/'tools/current_runtime/canonical927_integration/native_policy.py'",
         "policy_path=ROOT/'tools/current_runtime/successor_admission/source_policy.py'"),
        ("unchanged original parameter-policy data", "inputs.bind(policy_path.with_name('native-policy.json'))",
         "inputs.bind(ROOT/'tools/current_runtime/canonical927_integration/native-policy.json')"),
        ("complete source and physical binding", "parameters=policy.verify_policy(source)",
         "parameters=policy.verify_policy(source,ROOT,inputs.bind)")], ["admit"])
    extras["tests/f64_half_controls/successor_native.py"] = half_native
    relative = "tests/f64_view/run.py"
    after, stage = derive(rewrite, derived[relative], [
        ("explicit physical successor source admission helper", "ROOT / 'tests/f64_half_controls/native.py'",
         "ROOT / 'tests/f64_half_controls/successor_native.py'")], ["references"])
    append_stage(derived, records, relative, after, stage)

    old_runtime_relative = prefix + "canonical933_admission/runtime.py"
    old_runtime = inputs.bind(repository / old_runtime_relative, observer_pins[old_runtime_relative])
    entry = inputs.bind(HERE / "compatibility_entry.py")
    extras[old_runtime_relative] = entry
    retained_relative = prefix + "successor_admission/compatibility_original_runtime.py"
    extras[retained_relative] = old_runtime
    # This is an explicitly different compatibility module, not a claim that
    # the historical runtime definitions or its historical build profile remain.
    compatibility = dict(schema="heptatorch.successor.explicit-runtime-entry-replacement.v1",
        actual_entry_relative=old_runtime_relative, actual_entry_sha256=sha(entry),
        actual_entry_bytes=len(entry), retained_original_relative=retained_relative,
        original_source_sha256=sha(old_runtime), original_source_bytes=len(old_runtime),
        complete_forward_input_sha256=sha(old_runtime), complete_forward_output_sha256=sha(entry),
        complete_inverse_input_sha256=sha(entry), complete_inverse_output_sha256=sha(old_runtime),
        entire_module_replacement_explicit=True, original_runtime_functions_claimed_unchanged=False,
        historical_profile_or_native_identity_reused=False, numerical_qualification_transferred=False)
    need(old_runtime == inputs.bind(repository / old_runtime_relative, observer_pins[old_runtime_relative])
         and entry == inputs.bind(HERE / "compatibility_entry.py"),
         "whole original and compatibility source bytes remain independently bound")

    for name in ("source_policy.py", "compatibility_entry.py", "control_sources.py"):
        extras[prefix + "successor_admission/" + name] = inputs.bind(HERE / name)
    for name in ("recipes_f64_controls.py", "recipes_typed_controls.py"):
        relative = prefix + "canonical933_admission/" + name
        extras[prefix + "successor_admission/" + name] = inputs.bind(repository / relative, observer_pins[relative])

    original_preflight_relative = prefix + "canonical972_admission/preflight972.py"
    original_preflight = inputs.bind(repository / original_preflight_relative, observer_pins[original_preflight_relative])
    preflight, preflight_proof = derive(rewrite, original_preflight, [
        ("actual complete parameter policy", "ROOT / 'tools/current_runtime/canonical972_admission/source_policy972.py'",
         "ROOT / 'tools/current_runtime/successor_admission/source_policy.py'"),
        ("explicit successor gate subject", "'actual972-original125-127-parameter-policy'",
         "'actual-successor-original125-127-parameter-policy'"),
        ("exact source-derived function denominator",
         "assert proof['actual_build_sha256'] == digest and proof['actual_functions'] == 972",
         "assert proof['actual_build_sha256'] == digest and proof['actual_functions'] == " + str(profile["functions"])),
        ("exact source-derived unit denominator",
         "assert proof['actual_units'] == 21 and proof['selected_whole_bodies'] == 27",
         "assert proof['actual_units'] == " + str(profile["units"]) + " and proof['selected_whole_bodies'] == 27")],
        ["main", "main.actual_parameter_policy"]
        + ([] if (profile["functions"], profile["units"]) == (972, 21) else ["main.original35_constructor"]))
    extras[prefix + "successor_admission/preflight_original.py"] = preflight
    record = dict(schema="heptatorch.successor.original35-control-source-composition.v1",
        semantic_files=18, semantic_sites=50, semantic_strict_reference_rows=16,
        F64_Half_files=2, F64_Half_sites=10, F64_Half_strict_reference_rows=2,
        typed_files=1, typed_sites=6, typed_strict_reference_rows=10,
        F64_sqrt_files=2, F64_sqrt_sites=14, F64_sqrt_strict_reference_rows=2,
        original_case_denominator=16365, original_group_denominator=35,
        F64_view_cases=1124, F64_view_sessions=1175, half_policy_derivation=half_policy_proof,
        compatibility_entry=compatibility, original_preflight_derivation=preflight_proof,
        original_case_matrices_trimmed=False, numerical_expected_values_computed=False,
        native_execution_performed=False, numerical_qualification_transferred=False,
        strict_reference_and_complete_native_replay_still_required=True)
    return derived, records, extras, record
