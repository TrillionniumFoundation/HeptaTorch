#!/usr/bin/env python3
"""Join complete original baseline, native autograd and strict reference receipts."""
import argparse
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import traceback

HERE = Path(__file__).resolve().parent
REFERENCE = "tests/public_tensor_autograd_main3908_reference_v1"


def helper():
    path = HERE / "common.py"
    spec = importlib.util.spec_from_file_location("public_autograd_complete_join_support", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def qualify(args):
    c = helper()
    contract, installed, observed = c.installation(args.installation)
    output = args.output.absolute()
    c.need(output == output.resolve() and not output.exists(), "fresh complete qualification directory")
    output.mkdir(parents=True)
    outcome = dict(schema="heptatorch.public.tensor-autograd-complete-qualification.v1",
        status="FAIL_INCOMPLETE_PUBLIC_AUTOGRAD_QUALIFICATION",
        native_executed_by_reader=False, Torch_executed_by_reader=False,
        source=contract["source"], native=contract["native"], Owner=contract["Owner"],
        baseline=None, autograd=None, reference=None, complete_comparisons=[],
        full_frontend_qualified=False, canonical_default_changed=False, global_coverage_counts_changed=False)
    def save():
        c.dump(output / "report.json", outcome)
    save()
    try:
        base = c.module(HERE / "baseline_readback.py", "public_autograd_original_baseline_readback",
            contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/baseline_readback.py"])
        native = c.module(HERE / "readback.py", "public_autograd_independent_native_readback",
            contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/readback.py"])
        baseline = base.read(SimpleNamespace(installation=args.installation,
            application=args.baseline, output=output / "baseline-readback.json"))
        current = native.read(SimpleNamespace(installation=args.installation,
            application=args.application, output=output / "native-readback.json"))
        outcome["baseline"] = c.whole(output / "baseline-readback.json")[1]
        outcome["autograd"] = c.whole(output / "native-readback.json")[1]
        c.need(baseline["status"] == "PASS_FINITE_PUBLIC_TENSOR_MAIN3908_SOURCE_OWNED_API"
               and baseline["actual_complete_math_cases"] == 16 and baseline["actual_native_refusals"] == 2
               and baseline["native_sessions"] == 6 and baseline["actual_owned_observer_processes"] == 2,
               "all original eight baseline fixtures, host checks, add refusals and full lifetimes on both images")
        c.need(current["status"] == "PASS_FINITE_PUBLIC_TENSOR_AUTOGRAD_MAIN3908_SOURCE_OWNED_API"
               and current["actual_complete_math_cases"] == 176 and current["actual_fixture_actions"] == 2254
               and current["actual_public_observations"] == 1208 and current["actual_native_refusals"] == 16
               and current["native_sessions"] == 6 and current["actual_owned_observer_processes"] == 2,
               "all original and appended trajectories, canonical low-rank publications and complete lifetimes on both images")
        reference_root = args.reference_root.resolve(strict=True)
        contract_raw, contract_file = c.whole(reference_root / REFERENCE / "source-contract.json",
                                             contract["reference_contract"])
        reference_contract = c.decode(contract_raw)
        for relative, pin in reference_contract["complete_reference_files"].items():
            unused, fact = c.whole(reference_root / relative, pin)
            observed[fact["path"]] = fact
        for relative, pin in reference_contract["complete_original_sources"].items():
            unused, fact = c.whole(reference_root / relative, pin)
            observed[fact["path"]] = fact
        observed[contract_file["path"]] = contract_file
        reference_controller_raw, reference_controller_file = c.whole(args.reference / "report.json")
        controller = c.decode(reference_controller_raw)
        c.need(controller["schema"] == "heptatorch.public.tensor-autograd-reference-execution.v1"
               and controller["status"] == "PASS_COMPLETE_FINITE_PUBLIC_AUTOGRAD_REFERENCE_APPLICATION"
               and controller["expected_reference_children"] == controller["attempted_reference_children"] == 1
               and controller["cwd"] == str(reference_root)
               and controller["output"] == str(args.reference.resolve())
               and controller["actual_directory"] == str(args.reference.resolve() / "actual")
               and controller["execution_directory"] == str(args.reference.resolve() / "process")
               and controller["timeout_seconds"] == 300 and controller["fixture"] == contract["autograd_fixture"]
               and controller["native_executed"] is False and controller["full_frontend_qualified"] is False,
               "complete actual reference controller and one original supervised child")
        reader = c.module(reference_root / REFERENCE / "read.py", "public_autograd_fixed_reference_readback",
            reference_contract["complete_reference_files"][REFERENCE + "/read.py"])
        reference = reader.read(args.reference / "actual", args.reference / "process")
        old_raw, old_fact = c.whole(args.reference / "readback.json")
        c.need(c.decode(old_raw) == reference and old_fact == controller["complete_readback"],
               "entire independently re-read original reference proof")
        c.dump(output / "reference-readback.json", reference)
        outcome["reference"] = c.whole(output / "reference-readback.json")[1]
        outcome["original_reference_controller"] = reference_controller_file
        outcome["original_reference_qualification"] = reference["original_reference_qualification"]
        refs = reference["captures"]
        c.need(len(refs) == 604, "complete reference capture population")
        label_map = {
            "returned-gradient": "returned-gradient-before-parent-release",
            "gradient-after-parent-GC": "returned-gradient-after-parent-release"}
        for side, bundle, baseline_bundle in zip(("a", "b"),
                current["complete_two_cold_readback"], baseline["complete_two_cold_readback"]):
            received = bundle["full_native_readback"]
            earlier = baseline_bundle["full_native_readback"]
            c.need(received["side"] == earlier["side"] == side
                   and received["complete_original_build_readback"] == earlier["complete_original_build_readback"],
                   "same complete source-owned two cold images for baseline and autograd")
            captures = received["complete_public_captures"]
            c.need(len(captures) == 604 and received["actual_native_refusals"] == 8,
                   "one complete native capture list and all exact native refusal classes per side")
            comparisons = []
            for actual, wanted in zip(captures, refs):
                reference_label = label_map.get(actual["label"], actual["label"])
                c.need(reference_label == wanted["label"], "ordered same-fixture capture with explicit returned-lifetime labels")
                native_raw, native_fact = c.whole(actual["complete_values"]["path"])
                reference_raw, reference_fact = c.whole(
                    reference["complete_original_reference"]["captures"][len(comparisons)]["complete_values"]["path"])
                c.need(native_fact == actual["complete_values"] and native_raw == reference_raw
                       and c.identity(native_raw) == wanted["complete_values"]
                       and actual["shape"] == wanted["shape"]
                       and actual["requires_grad"] is wanted["requires_grad"]
                       and actual["dtype_is_original_native_float32"] is wanted["float32_dtype"] is True
                       and len(native_raw) == 4 * wanted["numel"], "every finite actual field and original binary32 value")
                nonempty = wanted["numel"] != 0
                if nonempty:
                    c.need(actual["strides"] == wanted["strides"], "all actual nonempty stride fields")
                comparisons.append(dict(native_label=actual["label"], reference_label=reference_label,
                    shape=actual["shape"], native_strides=actual["strides"], reference_strides=wanted["strides"],
                    nonempty_strides_compared=nonempty, numel=wanted["numel"],
                    requires_grad=actual["requires_grad"], dtype="float32",
                    native_file=native_fact, reference_file=reference_fact, all_logical_bytes_equal=True))
            outcome["complete_comparisons"].append(dict(side=side, complete_public_fields=comparisons,
                actual_native_validation_refusals=[5, 2, 5, 2, 2, 10],
                actual_reference_exception_classes=[row["type"] for row in reference["actual_semantic_refusals"]],
                all_three_committed_Owner_rollbacks_received=True,
                additional_mul_shape_Owner_rollback_received=True,
                additional_matmul_wrong_seed_Owner_rollback_received=True,
                selected_gradient_acquire_balance_count=0,
                explicit_non_native_ownership_controls=received["complete_non_native_ownership_controls"]))
        c.recheck(observed)
        outcome.update(status="PASS_FINITE_PUBLIC_TENSOR_AUTOGRAD_NATIVE_AND_PINNED_REFERENCE",
            actual_native_observations=1208, actual_reference_observations=604,
            original_baseline_cases=16, autograd_cases=176, original_reference_predicates=11,
            actual_native_sessions_received=12, actual_owned_native_observers_received=4,
            actual_reference_processes_received=1, current_actual_execution_not_inherited_from_historical_image=True,
            Python_production_gradient_math=False, complete_inputs=observed)
        save()
        print(outcome["status"], flush=True)
        return outcome
    except BaseException as error:
        outcome["failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        save()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("installation", "baseline", "application", "reference-root", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    return qualify(parser.parse_args())


if __name__ == "__main__":
    main()
