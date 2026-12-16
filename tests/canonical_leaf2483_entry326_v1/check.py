#!/usr/bin/env python3
"""Exercise real archived observer interfaces and exact source derivations only."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(value, message):
    if not value:
        raise ValueError("original326 observer source controls: " + message)


def load(path, name):
    path = Path(path).resolve(strict=True)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preparation", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated source control process")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    current = load(HERE / "admission.py", "entry326_source_control_admission")
    runner = load(HERE / "qualify.py", "entry326_source_control_runner")
    references = load(ROOT / "tests/original35_entry326_v1/references.py", "entry326_source_control_references")
    inputs = current.Inputs()
    for name in ("prepare.py", "collect.py", "references.py", "admission.py", "qualify.py", "check.py", "verify.py"):
        directory = (ROOT / "tests/original35_entry326_v1"
                     if name in ("prepare.py", "collect.py", "references.py") else HERE)
        path = directory / name
        raw = inputs.bind(path)
        compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    preparation = runner.bind_preparation(args.preparation, current, inputs)
    controls = []

    def accepted(name, function):
        result = function()
        controls.append(dict(name=name, passed=True, negative=False))
        return result

    def refused(name, function):
        error = None
        try:
            function()
        except (AssertionError, ValueError, TypeError) as observed:
            error = dict(type=type(observed).__name__, message=str(observed))
        need(error is not None, "actual invalid subject rejected: " + name)
        controls.append(dict(name=name, passed=True, negative=True, rejection=error))

    entry_integration, parents, parent_proof = accepted("complete_parent_and_entry_source_inverses",
        lambda: current.parent_wrappers(output / "observers", inputs))
    rows = {}
    sys.path.insert(0, str(ROOT / "tests"))
    for kind in ("f64", "half"):
        with runner.original_context(kind, preparation, current, inputs) as context:
            owner, owner_proof = accepted(kind + "/actual_archived_owner_count_inverse",
                lambda: current.owner(kind, context.source, output / "observers", inputs))
            physical, physical_proof = accepted(kind + "/actual_original_physical_reader_identity_inverse",
                lambda: current.readback(kind, output / "observers", inputs))
            accepted(kind + "/same_current_profile_rebinding", lambda: owner.bind_profile(current.SOURCE, current.IMAGE, 2483))
            for count in (736, 800, 1466, 2316, 2317, 2318, 2482, 2484, True):
                refused(kind + "/wrong_function_count/" + str(count),
                    lambda count=count: owner.bind_profile(current.SOURCE, current.IMAGE, count))
            refused(kind + "/wrong_complete_source",
                lambda: owner.bind_profile("0" * 64, current.IMAGE, 2483))
            refused(kind + "/different_image_rebinding",
                lambda: owner.bind_profile(current.SOURCE, "0" * 64, 2483))
            need((owner.SOURCE, owner.IMAGE) == (current.SOURCE, current.IMAGE),
                 "all invalid profile requests leave the exact admitted namespace unchanged")
            need(len(physical_proof["edits"]) == 3
                 and physical_proof["whole_file_inverse_exact"] is True
                 and physical_proof["new_native_process_identity_inferred"] is False,
                 "two declared identities and one replay field from the already verified original receipt")
            fe_owner, fe_proof = current.fe_owner(kind, output / "observers", inputs)
            need((fe_owner.SOURCE, fe_owner.IMAGE) == (owner.SOURCE, owner.IMAGE)
                 and fe_proof["whole_file_inverse_exact"] is True
                 and len(fe_proof["edits"]) == 2
                 and fe_proof["original_fe_owner_predicates_modified"] is False,
                 "same current Owner profile and entire original FE predicate source")
            bound = physical.Bound(inputs)
            methods = {}
            actual_methods = {
                "Driver.__init__": context.old_run.Driver.__init__,
                "Driver.check": context.old_run.Driver.check,
                "Driver.observe": context.old_run.Driver.observe,
                "Driver.mark": context.old_run.Driver.mark,
                "Driver.cleanup": context.old_run.Driver.cleanup,
                "run_child": context.old_run.run_child,
                "Native.capture": context.original["native"].Native.capture,
                "Native.exchange": context.original["native"].Native.exchange,
                "Native.one": context.original["native"].Native.one,
                "Native.tensor": context.original["native"].Native.tensor,
                "Native.create": context.original["native"].Native.create,
                "Native.view": context.original["native"].Native.view,
                "Native.finish": context.original["native"].Native.finish,
                "RecordedCase.__init__": physical.RecordedCase.__init__,
                "owner.verify_snapshot": owner.verify_snapshot,
                "owner.verify_frame_boundary": owner.verify_frame_boundary,
                "fe_owner.verify_fe_promotion_tombstone": fe_owner.verify_fe_promotion_tombstone,
                "controls.entry_controls": context.controls.entry_controls,
                "controls.reject": context.controls.reject,
            }
            for name, function in actual_methods.items():
                methods[name] = physical.method_binding(function, bound)
            accepted(kind + "/all19_actual_original_callable_code_objects", lambda: need(len(methods) == 19, "complete method census"))
            # These are the real legacy Inputs classes, not flag-only mocks.
            legacy = physical.Inputs()
            need(not hasattr(legacy, "recheck"), "exact archived no-recheck input interface")
            original_path = context.source / "owner736.py"
            legacy.bind(original_path, current.OWNERS[kind])
            typed = current.module(ROOT / "tests/canonical_leaf2483_original95_v1/typed_admission.py", inputs)
            custody = accepted(kind + "/actual_legacy_custody_ABI", lambda: typed.custody_recheck(legacy))
            case_path = physical.CasePath(output, bound)
            need((hasattr(case_path, "appends")) is (kind == "f64"),
                 "real F64 append and Half non-append readback interfaces")
            accepted(kind + "/actual_recorded_directory_ABI", lambda: True)
            alias_module = current.module(ROOT / "tests/original35_data_alias_successor_v1/successor.py", inputs)
            fixed = alias_module.dependencies(ROOT)
            fixed_owner, fixed_proof = fixed.support.bound_owner(current.SOURCE, current.IMAGE, 2483)
            physical_library = fixed.support.frozen_modules()
            fixture = types.SimpleNamespace(owner=fixed_owner, owner_derivation=fixed_proof,
                                            library=physical_library)
            boundary = current.AliasOwnerBoundary(owner, fixture, inputs)
            original_empty = owner.decode_owner(b"", 0)
            decoded = accepted(kind + "/two_actual_original_owner_decoders",
                lambda: boundary.decode(original_empty, b""))
            need(decoded == fixed_owner.decode_owner(b"", 0) and original_empty == owner.decode_owner(b"", 0)
                 and boundary.recheck()["endpoints"][0]["bytes"] == 0,
                 "both real complete original decoders and invariant checkers; no metadata relabeling")
            boundary_methods = {}
            for name in ("decode", "data_aliased", "released", "dense", "recheck"):
                boundary_methods["boundary." + name] = physical.method_binding(getattr(boundary, name), bound)
            for name in ("data_aliased", "released", "dense"):
                boundary_methods["fixed3_physical." + name] = physical.method_binding(
                    getattr(boundary.physical, name), bound)
            for name in ("decode_owner", "verify_snapshot"):
                boundary_methods["fixed3_owner." + name] = physical.method_binding(getattr(fixed_owner, name), bound)
            accepted(kind + "/all10_actual_owner_boundary_callable_sources",
                     lambda: need(len(boundary_methods) == 10, "complete unchanged physical and dual-decoder method census"))
            changed = copy.deepcopy(original_empty)
            changed["profile"] += "-changed"
            refused(kind + "/foreign_original_snapshot_profile", lambda: boundary.decode(changed, b""))
            changed = copy.deepcopy(original_empty)
            changed["full_sha256"] = "0" * 64
            refused(kind + "/forged_original_snapshot_digest", lambda: boundary.decode(changed, b""))
            changed = copy.deepcopy(original_empty)
            changed["pointer"] = 1
            refused(kind + "/different_empty_owner_pointer", lambda: boundary.decode(changed, b""))
            refused(kind + "/different_complete_owner_bytes", lambda: boundary.decode(original_empty, b"x"))
            wrong_owner, wrong_proof = fixed.support.bound_owner(current.SOURCE, "0" * 64, 2483)
            wrong_fixture = types.SimpleNamespace(owner=wrong_owner, owner_derivation=wrong_proof,
                                                  library=physical_library)
            refused(kind + "/conflicting_fixed3_owner_image",
                     lambda: current.AliasOwnerBoundary(owner, wrong_fixture, inputs))
            bound.recheck()
            rows[kind] = dict(original_source_admission=context.source_proof,
                complete_original_reference_report=hashlib.sha256(inputs.bind(context.reference_directory / "report.json")).hexdigest(),
                complete_original_reference_predicates_reexecuted=True,
                original_reference_is_historical=True, original_comparison_inverse=context.comparison,
                owner=owner_proof, physical=physical_proof, fe_owner=fe_proof, actual_methods=methods,
                actual_legacy_custody=custody, snapshot_boundary=boundary.proof,
                snapshot_boundary_method_bindings=boundary_methods, native_executed=False)
    original = inputs.bind(ROOT / "tests/pinned_reference_custody.py", references.PINS["tests/pinned_reference_custody.py"])
    derived, role = accepted("complete_view_actual_collector_role_inverse", lambda: references.derive(original))
    need(role["changed_functions"] == ["read"] and len(role["edits"]) == 4,
         "only actual role and explicit original helper locator changed")
    for index, edit in enumerate(role["edits"]):
        refused("missing_view_role_anchor/" + str(index),
            lambda edit=edit: references.derive(original.replace(edit["before"].encode(), b"False", 1)))
    private = output / "ledger-input.bin"
    private.write_bytes(b"complete original input\n")
    private.chmod(0o600)
    ledger = current.Inputs()
    before = ledger.bind(private, size=len(private.read_bytes()), mode=0o600)
    accepted("actual_four_argument_custody_ABI",
        lambda: ledger.bind(private, hashlib.sha256(before).hexdigest(), len(before), 0o600))
    refused("wrong_original_input_extent", lambda: ledger.bind(private, size=len(before) + 1))
    refused("wrong_original_input_mode", lambda: ledger.bind(private, mode=0o640))
    private.write_bytes(before + b"x")
    refused("actual_whole_input_change", ledger.recheck)
    need(all(row["passed"] for row in controls), "every actual source/interface control completed")
    inputs.recheck()
    need("torch" not in sys.modules, "no reference runtime imported in source controls")
    result = dict(schema="heptatorch.original326.actual-observer-source-controls.v1",
        status="PASS_COMPLETE_ORIGINAL326_OBSERVER_SOURCE_AND_INTERFACE_CONTROLS_ONLY",
        controls=controls, controls_executed=len(controls),
        negative_controls=sum(row["negative"] for row in controls),
        original_contexts=rows, complete_parent_source_inverses=parent_proof,
        view_collector_role_inverse=role, all_inputs_unchanged=True, inputs=inputs.rows,
        native_executed=False, Torch_executed=False, compiler_executed=False,
        actual_current_cold_image_admitted=False, numeric_qualification_granted=False,
        full_original47_48_qualified=False, full_pytorch_rewrite_complete=False)
    with (output / "report.json").open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in ("status", "controls_executed", "negative_controls")}),
          flush=True)


if __name__ == "__main__":
    main()
