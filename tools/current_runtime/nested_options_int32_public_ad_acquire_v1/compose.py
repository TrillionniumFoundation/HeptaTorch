#!/usr/bin/env python3
"""Reexecute complete typed2440 and add one explicit F32 public acquire without changing any getter."""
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
FUNCTIONS = 2440
PARENT_FUNCTIONS = 2440
PREFIX = "hianestedint32publicadacquire"
PARENT_PREFIX = "hianestedint32publicadtypedtriangle"
ARGUMENTS = ("parent", "parent_admission")
CHANGED = ("f32_public_ad_v2_command",)
ADDED = ()
MODULES = {
    "nested_options_int32_public_ad_typed_triangle_v1/compose.py": "bd3d5b23687a0af2dd7af3b947f4051931054087e68668f68ddad627d0589578",
    "f32_public_acquire_v1/patch.py": "b6a6406ba10ebb51c565958e7edb97b5c88e5cabadec5d87fa37c1a514c696a8",
    "f32_public_acquire_v1/changes.hepta": "a361c797664d8f36d868d3212edcc703a7ad56f046ddf2edb982d0be58530e79",
    "f32_public_acquire_v1/source-edits.json": "95a15958ea1f0eb32cc9d5e6b5f5a366d5eb52539b67bd625ccdd89ee59b8061",
    "f32_public_acquire_v1/README.md": "fc073d08ce75c5cff62678a685cd2ca2d7518040d17a87dddcc2a34c4a2ee355"
}

def need(ok, reason):
    if not ok:
        raise ValueError("complete2440 public acquire successor: " + reason)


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
        capture(CURRENT / relative, dict(sha256=pin))
    parent = load(CURRENT / "nested_options_int32_public_ad_typed_triangle_v1/compose.py",
                  "public_acquire2440_complete_original_typed2440")
    patch = load(CURRENT / "f32_public_acquire_v1/patch.py",
                 "public_acquire2440_one_complete_original_function")
    need(parent.FUNCTIONS == PARENT_FUNCTIONS and parent.PREFIX == PARENT_PREFIX
         and parent.ARGUMENTS == ARGUMENTS and parent.HEADER == HEADER
         and patch.FUNCTIONS == FUNCTIONS and patch.PARENT_FUNCTIONS == PARENT_FUNCTIONS
         and tuple(patch.CHANGED) == CHANGED and tuple(patch.ADDED) == ADDED
         and patch.HEADER == HEADER
         and patch.MODULES["nested_options_int32_public_ad_typed_triangle_v1/compose.py"] ==
             MODULES["nested_options_int32_public_ad_typed_triangle_v1/compose.py"],
         "exact entire original2440 constructor and one precise zero-addition native patch")
    return parent, patch


def modules(capture):
    parent, patch = layers(capture)
    return parent.modules(capture)


def check_sources():
    inputs, capture = capturing()
    parent, patch = layers(capture)
    previous, extension = parent.check_sources(), patch.check_sources()
    need(previous["schema"] == "heptatorch.nested-options-int32-public-ad-typed-triangle.source-controls.v2"
         and previous["status"] == "PASS_COMPLETE2440_TYPED_TRIANGLE_SOURCE_CONTROLS"
         and previous["functions"] == PARENT_FUNCTIONS
         and previous["complete_source_inverses_still_required"]
         and previous["complete_original_clone_planner_and_Owner10_19_preserved"]
         and previous["complete_original_view_first_binding_scatter_and_IEEE_regions_preserved"]
         and previous["all_original_resource_limits_and_numerical_populations_required"]
         and previous["direct_noncontiguous_leaf_implementation_still_missing"]
         and previous["source_only"] and not previous["native_built"]
         and not previous["native_executed"] and not previous["actual_Torch_executed"]
         and not previous["runtime_qualified"],
         "all complete original2440 source controls and all still-open numerical obligations")
    need(extension["status"] == "PASS_COMPLETE_F32_EXPLICIT_PUBLIC_ACQUIRE_SOURCE_INVERSES"
         and extension["functions"] == FUNCTIONS and extension["parent_functions"] == PARENT_FUNCTIONS
         and extension["changed_functions"] == list(CHANGED) and extension["added_functions"] == []
         and set(extension["complete_function_inverses"]) == set(CHANGED)
         and all(row["complete_function_inverse"] for row in extension["complete_function_inverses"].values())
         and extension["source_only"] and not extension["complete_parent_generation_executed"]
         and not extension["native_built"] and not extension["native_executed"]
         and not extension["actual_Torch_executed"]
         and not extension["old_numerical_or_resource_qualification_transferred"]
         and not extension["runtime_qualified"],
         "one complete two-edit inverse and the actual original-artifact ownership evidence")
    for report, key in ((previous, "inputs"), (extension, "complete_inputs")):
        for path, fact in report[key].items():
            capture(path, fact)
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete source input remains unchanged")
    return dict(schema="heptatorch.nested-options-int32-public-ad-acquire.source-controls.v1",
        status="PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_CONTROLS",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        complete_original_typed2440_source_controls=previous,
        complete_public_acquire_source_controls=extension,
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        complete_original2440_source_inverse_still_required=True,
        original_all_getters_and_existing_acquire_and_drop_bodies_unchanged=True,
        complete_original_clone_planner_and_Owner10_19_preserved=True,
        complete_original_typed_direct_and_view_scatter_IEEE_bodies_preserved=True,
        all_original_resource_limits_and_numerical_populations_required=True,
        direct_noncontiguous_leaf_implementation_still_missing=True,
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)


def compose(parent, parent_admission):
    paths = {name: Path(value).resolve(strict=True)
             for name, value in zip(ARGUMENTS, (parent, parent_admission))}
    inputs, capture = capturing()
    previous, patch = layers(capture)
    original = json.loads(capture(paths["parent_admission"]))
    raw = capture(paths["parent"])
    need(original["schema"] == "heptatorch.nested-options-int32-public-ad-typed-triangle.source.v2"
         and original["status"] == "PASS_COMPLETE2440_TYPED_TRIANGLE_SOURCE_INVERSES"
         and original["functions"] == PARENT_FUNCTIONS and original["prefix"] == PARENT_PREFIX
         and original["source"] == identity(raw) and original["source_sha256"] == identity(raw)["sha256"]
         and original["parent_functions"] == 2413 and original["intermediate_functions"] == 2439
         and original["donor_functions"] == 2435 and original["common_functions"] == 2409
         and original["complete_both_sources_and_all_ancestor_admissions_reexecuted"]
         and original["complete_intermediate2439_constructor_reexecuted"]
         and original["complete_intermediate2439_inverse"]
         and original["complete_parent_inverse"] and original["complete_donor_inverse"]
         and original["complete_common_inverse"]
         and original["changed_parent_functions"] == list(previous.CHANGED)
         and original["added_functions"] == list(previous.ADDED)
         and original["unchanged_parent_functions"] == 2408
         and original["complete_original_clone_planner_and_all_four_private_binary_helpers_preserved"]
         and original["complete_original_view_first_binding_scatter_and_IEEE_regions_preserved"]
         and len(original["complete_Owner_import_body_identities"]) == 19
         and original["original_public_versions_and_original_F32_bodies_preserved"]
         and original["all_original_resource_limits_and_numerical_populations_required"]
         and original["original_resource_limits_bytes"] == [20 << 20, 128 << 20]
         and original["no_session_family_selector"]
         and original["direct_noncontiguous_leaf_implementation_still_missing"]
         and original["source_only"] and not original["native_built"]
         and not original["native_executed"] and not original["actual_Torch_executed"]
         and not original["old_image_evidence_transferred"] and not original["runtime_qualified"],
         "entire final2440 parent with complete old source, direct-gradient, Owner and resource obligations")
    reconstructed, repeated = previous.compose(
        *(Path(original["arguments"][name]) for name in previous.ARGUMENTS))
    need(reconstructed == raw and canonical(repeated) == canonical(original),
         "reexecute every complete original2440 and ancestor source constructor and compare the entire admission")
    for path, fact in original["inputs"].items():
        capture(path, fact)
    candidate, extension = patch.apply(reconstructed, identity(reconstructed))
    need(extension["schema"] == "heptatorch.f32-explicit-public-acquire.source.v1"
         and extension["status"] == "PASS_COMPLETE_F32_EXPLICIT_PUBLIC_ACQUIRE_PARENT_AND_FUNCTION_INVERSES"
         and extension["functions"] == FUNCTIONS and extension["parent_functions"] == PARENT_FUNCTIONS
         and extension["source"] == identity(candidate)
         and extension["source_sha256"] == identity(candidate)["sha256"]
         and extension["parent"] == identity(raw) and extension["complete_parent_identity_bound"]
         and extension["complete_parent_generation_is_receiving_constructor_responsibility"]
         and extension["complete_parent_inverse"] and extension["complete_parent_inverse_identity"] == identity(raw)
         and extension["changed_parent_functions"] == list(CHANGED)
         and extension["added_functions"] == [] and extension["unchanged_parent_functions"] == 2439
         and set(extension["complete_function_inverses"]) == set(CHANGED)
         and extension["typed_version3_command_and_F32_version2_fallback_unchanged"]
         and extension["original_all_getters_and_existing_acquire_and_drop_bodies_unchanged"]
         and extension["original_arithmetic_VJP_binding_views_clone_migrate_and_release_bodies_unchanged"]
         and extension["original_action11_refusal_and_existing_other_domains_unchanged"]
         and extension["full_parent_external_ABI_unchanged"]
         and extension["source_only"] and not extension["native_built"]
         and not extension["native_executed"] and not extension["actual_Torch_executed"]
         and not extension["old_numerical_or_resource_qualification_transferred"]
         and not extension["runtime_qualified"],
         "one explicitly owned F32 reference with the complete original2440 source inverse")
    for path, fact in extension["complete_inputs"].items():
        capture(path, fact)
    ledger = json.loads(capture(CURRENT / "f32_public_acquire_v1/source-edits.json"))
    need(extension["native_contract"] == ledger["contract"]
         and extension["actual_original_failure"] == ledger["actual_original_failure"]
         and extension["actual_original_artifact_diagnostic"] == ledger["actual_diagnostic"],
         "exact explicit-acquire contract and retained original failed-artifact evidence")
    *_, primitives, ssa, calls = previous.modules(capture)
    before, after = (primitives.functions(source) for source in (raw, candidate))
    need(len(before) == PARENT_FUNCTIONS and len(after) == FUNCTIONS
         and HEADER + b"".join(before.values()) == raw and HEADER + b"".join(after.values()) == candidate
         and list(before) == list(after)
         and {name for name in before if before[name] != after[name]} == set(CHANGED),
         "every original2440 source byte in order; one changed body, zero additions")
    restored = dict(after)
    for row in ledger["complete_function_inverses"]:
        name, body = row["function"], after[row["function"]]
        need(identity(body) == row["after"], "complete replacement dispatcher identity")
        for edit in reversed(row["edits"]):
            old, new = edit["before"].encode(), edit["after"].encode()
            need(type(edit["count"]) is int and edit["count"] == 1 and body.count(new) == 1,
                 "one exact complete-dispatcher inverse")
            body = body.replace(new, old, 1)
        need(body == before[name] and identity(body) == row["before"],
             "all bytes of the actual original dispatcher restored")
        restored[name] = body
    inverse = HEADER + b"".join(restored.values())
    need(inverse == raw and identity(inverse) == extension["complete_parent_inverse_identity"],
         "whole original2440 source restored byte for byte in original order")
    retained = {}
    for name in (*original["retained_complete_native_roots"],
                 *original["final_unchanged_original_typed_native_functions"],
                 *previous.DIRECT_CHANGED, *previous.DIRECT_ADDED):
        if name in CHANGED:
            need(name == "f32_public_ad_v2_command", "only explicitly declared changed root")
            continue
        need(after[name] == before[name], "entire retained clone/layout/typed/AD/root body: " + name)
        retained[name] = identity(after[name])
    imported = {}
    for name, fact in original["complete_Owner_import_body_identities"].items():
        need(after[name] == before[name] and identity(after[name]) == fact,
             "all nineteen actual separately compiled Owner import bodies unchanged")
        imported[name] = fact
    need(len(imported) == 19 and primitives.external(after) == primitives.external(before),
         "unchanged complete Owner ABI and all actual external dependencies")
    for name, body in after.items():
        ssa.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all current callable ABI bounds")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta",
                  dict(sha256="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"))
    audit = calls.audit(after, calls.functions(rng))
    need(canonical(audit) == canonical(extension["complete_native_call_audit"]),
         "independent full current source call audit agrees")
    family = {name: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
              for name, body in after.items()
              if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    selectors = [name for name, body in after.items()
                 if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not family and not selectors, "no session-family admission or dispatch")
    static = check_sources()
    for path, fact in static["inputs"].items():
        capture(path, fact)
    required = dict(original["required_same_image_tests"])
    for name, value in extension["required_same_image_tests"].items():
        need(name not in required or canonical(required[name]) == canonical(value),
             "all original and new same-image numerical, ownership and resource obligations")
        required[name] = value
    required.update(complete_public_acquire2440_same_image_required=True,
        complete_original2440_populations_required_on_this_successor=True,
        original2440_cold_or_numerical_qualification_not_transferred=True)
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every current and original complete source input unchanged")
    return candidate, dict(
        schema="heptatorch.nested-options-int32-public-ad-acquire.source.v1",
        status="PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        arguments={name: str(path) for name, path in paths.items()},
        parent_functions=PARENT_FUNCTIONS, parent=identity(raw),
        complete_original_typed2440_source_admission=original,
        complete_public_acquire_source_admission=extension,
        complete_original2440_and_every_ancestor_constructor_reexecuted=True,
        complete_original2440_admission_equal_without_omitting_fields=True,
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(inverse),
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        unchanged_parent_functions=2439,
        complete_function_inverses=extension["complete_function_inverses"],
        retained_complete_native_roots=retained, complete_Owner_import_body_identities=imported,
        complete_typed_outer_and_F32_fallback=extension["complete_typed_outer_and_F32_fallback"],
        complete_native_call_audit=audit, complete_static_preflight=static,
        original_all_getters_and_existing_acquire_and_drop_bodies_unchanged=True,
        original_action11_refusal_and_existing_other_domains_unchanged=True,
        complete_original_clone_planner_and_Owner10_19_preserved=True,
        complete_original_typed_direct_and_view_scatter_IEEE_bodies_preserved=True,
        direct_noncontiguous_leaf_implementation_still_missing=True,
        all_original_resource_limits_and_numerical_populations_required=True,
        original_resource_limits_bytes=[20 << 20, 128 << 20],
        no_session_family_selector=True,
        selector_census=dict(functions=FUNCTIONS, family_callees=family, selector_offset_functions=selectors),
        native_contract=extension["native_contract"],
        actual_original_failure=extension["actual_original_failure"],
        actual_original_artifact_diagnostic=extension["actual_original_artifact_diagnostic"],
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
              ("status", "functions", "parent_functions")},
              sort_keys=True))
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
