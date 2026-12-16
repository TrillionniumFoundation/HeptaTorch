#!/usr/bin/env python3
"""Reexecute all of acquire2440 and add real direct raw16 leaf layouts without changing old public view scope."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTIONS = 2461
PARENT_FUNCTIONS = 2440
PARENT_SHA = "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
PREFIX = "hianestedint32publicaddirectlayout"
PARENT_PREFIX = "hianestedint32publicadacquire"
ARGUMENTS = ("parent", "parent_admission")
CHANGED = tuple([
    "tt60011_legacy_leaf",
    "tt60011_identity",
    "tt60011_direct_leaf",
    "tt60011_backward",
    "tt60011_command217",
    "tt60011_command221",
    "tb220_private_gradient",
    "u1542_rankn_adview_admit",
    "u1542_rankn_adview_or_original_descriptor_valid"
])
ADDED = tuple([
    "tdl60011_layout_bounds",
    "tdl60011_dense",
    "tdl60011_same_layout",
    "tdl60011_layout_obeys",
    "tdl60011_contains",
    "tdl60011_descriptor_valid",
    "tdl60011_copy_dense",
    "tdl60011_prepare_direct",
    "tdl60011_first_valid",
    "tdl60011_leaf_valid",
    "tdl60011_chain_leaf",
    "tdl60011_source_leaf",
    "tdl60011_leaf_lookup",
    "tdl60011_grad_valid",
    "tdl60011_gradient_valid",
    "tdl60011_gradient_lookup",
    "tdl60011_drop_gradient",
    "tdl60011_retained_publish",
    "tdl60011_publish_gradient",
    "tdl60011_get_grad",
    "tdl60011_output_like"
])
MODULES = {
    "nested_options_int32_public_ad_acquire_v1/compose.py": {
        "bytes": 20844,
        "sha256": "e91b5cdd3e4915b5bdfd246296977c72c4b664c81dda9ef672914c1b5b38c303"
    },
    "typed_triangle60011_direct_layout_v1/kernels.hepta": {
        "bytes": 44353,
        "sha256": "b34c4a6ba5fe8ccfbe38506bac2783f24ab71fcbcc25e3652e0975c145868f95"
    },
    "typed_triangle60011_direct_layout_v1/changes.hepta": {
        "bytes": 43686,
        "sha256": "36169e793b51de035f2589c15d5a144b0333d9f15070ec42e313eae0838e6e57"
    },
    "typed_triangle60011_direct_layout_v1/source-edits.json": {
        "bytes": 57886,
        "sha256": "afd5a463b75798e362d9bdec69e62b2dc9bdf02c807e1a80433194a82df01c7e"
    },
    "typed_triangle60011_direct_layout_v1/patch.py": {
        "bytes": 38249,
        "sha256": "0176571bd3d81c2fc9ac74348387e849b2a343994356c9dc663112637c385853"
    },
    "typed_triangle60011_direct_layout_v1/README.md": {
        "bytes": 6537,
        "sha256": "494579096e7e1fbffba7fb413cc0007ec041515e3fdd0fa98ef65d99d0b2350b"
    }
}

def need(ok, reason):
    if not ok:
        raise ValueError("complete2461 direct layout successor: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary complete single-link input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, name) == getattr(after, name) for name in fields),
         "every complete input stable throughout reading")
    return raw


def load(path, label):
    path = Path(path).resolve(strict=True)
    raw = read(path)
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "entire imported source producer unchanged")
    return module


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete fixed source input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "unchanged repeated complete input")
        return raw
    return inputs, capture


def layers(capture):
    for relative, pin in MODULES.items():
        capture(CURRENT / relative, pin)
    parent = load(CURRENT / "nested_options_int32_public_ad_acquire_v1/compose.py",
                  "direct_layout2461_complete_original_acquire2440")
    patch = load(CURRENT / "typed_triangle60011_direct_layout_v1/patch.py",
                 "direct_layout2461_nine_functions_and_twenty_one_private_helpers")
    need(parent.FUNCTIONS == PARENT_FUNCTIONS and parent.PREFIX == PARENT_PREFIX
         and parent.ARGUMENTS == ARGUMENTS and parent.HEADER == HEADER
         and patch.FUNCTIONS == FUNCTIONS and patch.PARENT_FUNCTIONS == PARENT_FUNCTIONS
         and patch.PARENT_SHA == PARENT_SHA and tuple(patch.CHANGED) == CHANGED
         and tuple(patch.ADDED) == ADDED and patch.HEADER == HEADER
         and patch.MODULES["tools/current_runtime/nested_options_int32_public_ad_acquire_v1/compose.py"] ==
             MODULES["nested_options_int32_public_ad_acquire_v1/compose.py"],
         "exact complete acquire2440 parent and the explicitly bounded direct-layout patch")
    return parent, patch


def modules(capture):
    parent, patch = layers(capture)
    return parent.modules(capture)


def check_sources():
    inputs, capture = capturing()
    parent, patch = layers(capture)
    previous, extension = parent.check_sources(), patch.check_sources()
    need(previous["schema"] == "heptatorch.nested-options-int32-public-ad-acquire.source-controls.v1"
         and previous["status"] == "PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_CONTROLS"
         and previous["functions"] == PARENT_FUNCTIONS
         and previous["complete_original2440_source_inverse_still_required"]
         and previous["complete_original_clone_planner_and_Owner10_19_preserved"]
         and previous["complete_original_typed_direct_and_view_scatter_IEEE_bodies_preserved"]
         and previous["all_original_resource_limits_and_numerical_populations_required"]
         and previous["direct_noncontiguous_leaf_implementation_still_missing"]
         and previous["source_only"] and not previous["native_built"]
         and not previous["native_executed"] and not previous["actual_Torch_executed"]
         and not previous["runtime_qualified"],
         "entire original acquire2440 preflight, including its historical unsupported domain")
    need(extension["schema"] == "heptatorch.typed-triangle60011-direct-layout.source-preflight.v1"
         and extension["status"] == "PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_INVERSES"
         and extension["functions"] == FUNCTIONS and extension["parent_functions"] == PARENT_FUNCTIONS
         and extension["changed_functions"] == list(CHANGED)
         and extension["added_functions"] == list(ADDED)
         and len(extension["complete_function_inverses"]) == 9
         and len(extension["complete_parent_clones"]) == 12
         and len(extension["complete_original_backward_regions"]) == 3
         and extension["source_only"]
         and extension["whole_final_parent_and_call_audit_executed"] is False
         and not extension["native_built"] and not extension["native_executed"]
         and not extension["runtime_qualified"],
         "all complete nine original-function and twelve clone inverses, without native execution")
    frozen_source_framing = extension["complete_frozen_HIA_source_framing"]
    need(frozen_source_framing["schema"] == "heptatorch.typed-direct-layout.frozen-source-framing.v1"
         and frozen_source_framing["complete_pinned_inputs"] == 19
         and frozen_source_framing["HIA_inputs"] == len(frozen_source_framing["sources"]) == 11
         and frozen_source_framing["other_complete_inputs"] == 8
         and frozen_source_framing["exact_frozen_range_inputs"] == 4
         and frozen_source_framing["strict_original_parser_inputs"] == 7
         and frozen_source_framing["whole_source_inverses"]
         and frozen_source_framing["original_strict_aggregate_parser_unchanged"]
         and frozen_source_framing["original_function_bytes_changed"] is False
         and all(row["whole_source_inverse"] and row["original_strict_parser_unchanged"]
                 and row["all_original_function_bytes_unchanged"]
                 for row in frozen_source_framing["sources"].values()),
         "all frozen headers, declarations, function bodies and separators retain exact source coverage")
    for report, key in ((previous, "inputs"), (extension, "complete_inputs")):
        for path, fact in report[key].items():
            capture(path, fact)
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete source input remains unchanged")
    return dict(schema="heptatorch.nested-options-int32-public-ad-direct-layout.source-controls.v1",
        status="PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_CONTROLS",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        complete_original_acquire2440_source_controls=previous,
        complete_direct_layout_source_controls=extension,
        complete_frozen_HIA_source_framing=frozen_source_framing,
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        complete_original2440_source_inverse_still_required=True,
        complete_original_clone_planner_and_Owner10_19_preserved=True,
        complete_original_user_view_constructor_scatter_and_IEEE_regions_preserved=True,
        complete_original_F32_Int32_I64_and_explicit_acquire_domains_preserved=True,
        new_noncontiguous_direct_leaf_source_present=True,
        new_noncontiguous_public_user_view_source_present=False,
        original_noncontiguous_direct_refusals_require_explicit_current_domain_migration=True,
        all_original_resource_limits_and_unaffected_numerical_populations_required=True,
        native_contract=extension["contract"],
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)


def compose(parent, parent_admission):
    paths = {name: Path(value).resolve(strict=True)
             for name, value in zip(ARGUMENTS, (parent, parent_admission))}
    inputs, capture = capturing()
    previous, patch = layers(capture)
    original = json.loads(capture(paths["parent_admission"]))
    raw = capture(paths["parent"])
    need(original["schema"] == "heptatorch.nested-options-int32-public-ad-acquire.source.v1"
         and original["status"] == "PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_INVERSES"
         and original["functions"] == PARENT_FUNCTIONS and original["prefix"] == PARENT_PREFIX
         and original["source"] == identity(raw) and original["source_sha256"] == PARENT_SHA
         and identity(raw)["sha256"] == PARENT_SHA
         and original["parent_functions"] == 2440
         and original["complete_original2440_and_every_ancestor_constructor_reexecuted"]
         and original["complete_original2440_admission_equal_without_omitting_fields"]
         and original["complete_parent_inverse"]
         and original["complete_parent_inverse_identity"] == original["parent"]
         and original["changed_parent_functions"] == ["f32_public_ad_v2_command"]
         and original["added_functions"] == [] and original["unchanged_parent_functions"] == 2439
         and set(original["complete_function_inverses"]) == {"f32_public_ad_v2_command"}
         and len(original["complete_Owner_import_body_identities"]) == 19
         and original["original_all_getters_and_existing_acquire_and_drop_bodies_unchanged"]
         and original["original_action11_refusal_and_existing_other_domains_unchanged"]
         and original["complete_original_clone_planner_and_Owner10_19_preserved"]
         and original["complete_original_typed_direct_and_view_scatter_IEEE_bodies_preserved"]
         and original["direct_noncontiguous_leaf_implementation_still_missing"]
         and original["all_original_resource_limits_and_numerical_populations_required"]
         and original["original_resource_limits_bytes"] == [20 << 20, 128 << 20]
         and original["no_session_family_selector"] and original["source_only"]
         and not original["native_built"] and not original["native_executed"]
         and not original["actual_Torch_executed"] and not original["old_image_evidence_transferred"]
         and not original["runtime_qualified"],
         "actual complete fixed acquire2440 image and all historical source and resource obligations")
    reconstructed, repeated = previous.compose(
        *(Path(original["arguments"][name]) for name in previous.ARGUMENTS))
    need(reconstructed == raw and canonical(repeated) == canonical(original),
         "reexecute every complete parent constructor and compare its whole admission without removing fields")
    for path, fact in original["inputs"].items():
        capture(path, fact)
    candidate, extension = patch.apply(reconstructed, identity(reconstructed))
    need(extension["schema"] == "heptatorch.typed-triangle60011-direct-layout.source.v1"
         and extension["status"] == "PASS_COMPLETE2461_DIRECT_LAYOUT_PARENT_AND_FUNCTION_INVERSES"
         and extension["functions"] == FUNCTIONS and extension["parent_functions"] == PARENT_FUNCTIONS
         and extension["source"] == identity(candidate)
         and extension["source_sha256"] == identity(candidate)["sha256"]
         and extension["parent"] == identity(raw) and extension["complete_parent_inverse"]
         and extension["complete_parent_inverse_identity"] == identity(raw)
         and extension["complete_parent_generation_is_receiving_constructor_responsibility"]
         and extension["changed_parent_functions"] == list(CHANGED)
         and extension["added_functions"] == list(ADDED)
         and extension["unchanged_parent_functions"] == 2431
         and len(extension["complete_function_inverses"]) == 9
         and len(extension["complete_parent_clones"]) == 12
         and len(extension["complete_original_backward_regions"]) == 3
         and len(extension["retained_complete_native_policies"]) == 89
         and len(extension["complete_Owner_support"]["definitions"]) == 10
         and len(extension["complete_Owner_support"]["aggregate_imports"]) == 19
         and extension["complete_Owner_support"]["whole_transaction_unit_unchanged"]
         and extension["source_only"] and not extension["native_built"]
         and not extension["native_executed"] and not extension["actual_Torch_executed"]
         and not extension["old_numerical_or_resource_qualification_transferred"]
         and not extension["runtime_qualified"],
         "whole actual-parent inverse and the bounded real allocation/copy/adoption layout implementation")
    for path, fact in extension["complete_inputs"].items():
        capture(path, fact)
    ledger = json.loads(capture(CURRENT / "typed_triangle60011_direct_layout_v1/source-edits.json"))
    need(extension["native_contract"] == ledger["contract"]
         and extension["actual_private_Torch_probe"] == ledger["actual_private_Torch_probe"]
         and extension["required_complete_parent_constructor"] == ledger["required_complete_parent_constructor"],
         "exact direct-only contract and the separately executed actual Torch layout observations")
    *_, primitives, ssa, calls = previous.modules(capture)
    before, after = (primitives.functions(source) for source in (raw, candidate))
    need(len(before) == PARENT_FUNCTIONS and len(after) == FUNCTIONS
         and HEADER + b"".join(before.values()) == raw
         and HEADER + b"".join(after.values()) == candidate
         and list(after) == list(before) + list(ADDED)
         and {name for name in before if before[name] != after[name]} == set(CHANGED)
         and all(before[name] == after[name] for name in before if name not in CHANGED)
         and all(primitives.abi(before[name]) == primitives.abi(after[name]) for name in CHANGED),
         "all2431 complete untouched parent bodies, original order and all9 preserved public/internal ABIs")
    restored = dict(after)
    for row in ledger["complete_function_inverses"]:
        name, body = row["name"], after[row["name"]]
        need(name in CHANGED and identity(body) == row["after"], "entire actual replacement function")
        for edit in reversed(row["edits"]):
            old, new, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(type(count) is int and count > 0 and old != new and body.count(new) == count,
                 "each exact positive complete-function inverse")
            body = body.replace(new, old)
        need(body == before[name] and identity(body) == row["before"],
             "every original changed function byte restored")
        restored[name] = body
    for row in ledger["complete_parent_clones"]:
        body = after[row["destination"]]
        need(identity(body) == row["derived_identity"], "whole private clone identity")
        for edit in reversed(row["edits"]):
            old, new, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(type(count) is int and count > 0 and old != new and body.count(new) == count,
                 "each exact whole private-clone inverse")
            body = body.replace(new, old)
        need(body == before[row["original"]] and identity(body) == row["original_identity"],
             "every clone recovers its actual complete parent body")
    for name in ADDED:
        del restored[name]
    inverse = HEADER + b"".join(restored.values())
    need(inverse == raw and identity(inverse) == extension["complete_parent_inverse_identity"],
         "the complete fixed actual acquire2440 source recovered byte for byte")
    retained, changed_roots = {}, {}
    for name, fact in original["retained_complete_native_roots"].items():
        need(identity(before[name]) == fact, "all parent recorded complete root identities")
        if name in CHANGED:
            changed_roots[name] = dict(before=fact, after=identity(after[name]),
                                      entire_original_restored_by_declared_inverse=True)
        else:
            need(after[name] == before[name], "entire inherited native root retained: " + name)
            retained[name] = identity(after[name])
    for name, fact in extension["retained_complete_native_policies"].items():
        need(after[name] == before[name] and identity(after[name]) == fact,
             "all89 current complete native admission/numerical/lifetime policies")
        retained[name] = fact
    imported = {}
    for name, fact in original["complete_Owner_import_body_identities"].items():
        need(after[name] == before[name] and identity(after[name]) == fact,
             "all nineteen actual separately compiled Owner import bodies unchanged")
        imported[name] = fact
    need(len(imported) == 19 and imported == extension["complete_Owner_support"]["aggregate_imports"]
         and primitives.external(after) == primitives.external(before),
         "the complete actual Owner ABI and original external dependency set")
    for name, body in after.items():
        ssa.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all candidate callable arities")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta",
                  dict(sha256="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"))
    audit = calls.audit(after, calls.functions(rng))
    need(canonical(audit) == canonical(extension["complete_native_call_audit"]),
         "independent complete native call audit agrees with the full actual parent patch")
    family = {name: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
              for name, body in after.items()
              if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    selectors = [name for name, body in after.items()
                 if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not family and not selectors, "no session-family selector reintroduced")
    static = check_sources()
    need(canonical(extension["complete_frozen_HIA_source_framing"]) ==
             canonical(static["complete_frozen_HIA_source_framing"])
         and extension["complete_Owner_support"]["complete_source_framing"] ==
             extension["complete_frozen_HIA_source_framing"]["sources"]["integrated_is_set_to1317_v1/owners.hepta"],
         "independent complete frozen input and Owner framing checks agree")
    for path, fact in static["inputs"].items():
        capture(path, fact)
    old_required = original["required_same_image_tests"]
    need(old_required["atomic_unsupported_noncontiguous_direct_leaf_refusal"] is True,
         "the complete historical unsupported-domain obligation is explicitly located")
    required = {name: value for name, value in old_required.items()
                if name != "atomic_unsupported_noncontiguous_direct_leaf_refusal"}
    for name, value in extension["required_same_image_tests"].items():
        need(name not in required or canonical(required[name]) == canonical(value),
             "every unaffected historical numerical, ownership and resource obligation")
        required[name] = value
    migration = dict(
        historical_requirement="atomic_unsupported_noncontiguous_direct_leaf_refusal",
        historical_value=True, historical_parent_source_sha256=PARENT_SHA,
        original_frozen_refusal_source_and_actual_history_must_remain_unchanged=True,
        original_four_legal_nonC_direct_leaf_refusals_require_fresh_current_domain_successes=True,
        all_original_contiguous_direct_and_user_view_populations_still_required=True,
        all_unsupported_new_public_noncontiguous_view_paths_still_require_atomic_refusals=True,
        original_whole_Owner_rollback_and_resource_limits_unchanged=True,
        current_domain_test_executed=False)
    required.update(
        complete_direct_layout2461_same_image_required=True,
        original_acquire2440_and_every_ancestor_numerical_qualification_not_transferred=True,
        complete_original_unaffected_populations_and_explicit_domain_migration_required=True)
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every current and original complete source input remains unchanged")
    return candidate, dict(
        schema="heptatorch.nested-options-int32-public-ad-direct-layout.source.v1",
        status="PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        arguments={name: str(path) for name, path in paths.items()},
        parent_functions=PARENT_FUNCTIONS, parent=identity(raw),
        complete_original_acquire2440_source_admission=original,
        complete_direct_layout_source_admission=extension,
        complete_frozen_HIA_source_framing=extension["complete_frozen_HIA_source_framing"],
        complete_original2440_and_every_ancestor_constructor_reexecuted=True,
        complete_original2440_admission_equal_without_omitting_fields=True,
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(inverse),
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        unchanged_parent_functions=2431,
        complete_function_inverses=extension["complete_function_inverses"],
        complete_parent_clones=extension["complete_parent_clones"],
        complete_original_backward_regions=extension["complete_original_backward_regions"],
        retained_complete_native_roots=retained, explicitly_changed_parent_roots=changed_roots,
        complete_Owner_support=extension["complete_Owner_support"],
        complete_Owner_import_body_identities=imported,
        complete_native_call_audit=audit, complete_static_preflight=static,
        complete_original_clone_planner_and_Owner10_19_preserved=True,
        complete_original_user_view_constructor_scatter_and_IEEE_regions_preserved=True,
        complete_original_F32_Int32_I64_and_explicit_acquire_domains_preserved=True,
        all_original_resource_limits_and_unaffected_numerical_populations_required=True,
        original_resource_limits_bytes=[20 << 20, 128 << 20],
        new_noncontiguous_direct_leaf_source_present=True,
        new_noncontiguous_public_user_view_source_present=False,
        original_optimizer_noncontiguous_parameter_domain_not_extended=True,
        no_gradient_Version_reset_or_synthetic_Tensor_identity=True,
        current_first_gradient_Version_depends_on_actual_leaf_layout=True,
        complete_historical_parent_requirements=old_required,
        explicit_current_domain_migration=migration,
        no_session_family_selector=True,
        selector_census=dict(functions=FUNCTIONS, family_callees=family, selector_offset_functions=selectors),
        native_contract=extension["native_contract"],
        actual_private_Torch_probe=extension["actual_private_Torch_probe"],
        required_same_image_tests=required, inputs=inputs,
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        old_image_evidence_transferred=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    need(__debug__, "complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-sources", action="store_true")
    for name in (*ARGUMENTS, "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path)
    args = parser.parse_args()
    if args.check_sources:
        need(all(getattr(args, name) is None for name in (*ARGUMENTS, "output")),
             "static preflight has no runtime input")
        proof = check_sources()
        print(json.dumps({key: proof[key] for key in
              ("status", "functions", "parent_functions")}, sort_keys=True))
        return
    need(all(getattr(args, name) is not None for name in (*ARGUMENTS, "output")),
         "complete receiving source, admission and output required")
    source, proof = compose(args.parent, args.parent_admission)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(
        json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "every emitted native source byte read back")
    print(json.dumps({key: proof[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
