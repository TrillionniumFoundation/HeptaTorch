"""Re-read both independently bounded actual public call forms and join strict rows."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types


def need(ok, message):
    if not ok:
        raise ValueError("public mean actual join: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__,
                message=str(error), traceback="".join(traceback.format_exception(error)),
                notes=list(getattr(error, "__notes__", ())))


def verify_collection(base, driver, root, F, fixture, form, path):
    raw, fact = base.whole(path)
    report = driver.decode(raw)
    need(report["schema"] == "heptatorch.f64.mean-ad.actual-public-collection.v1"
         and report["status"] == "PASS_ISOLATED_PUBLIC_MEAN_COMPLETE75X2_STRICT_COMPARISON"
         and report["fixture"] == fixture and report["public_call_form"] == form
         and report["public_plan"] == F["public_plan"]
         and report["public_suite"] == F["programs"]["public_suite"]
         and report["common_build_fixture"] == F["common_build_fixture"]
         and report["candidate"] == F["candidate"] and report["component"] == F["component"]
         and report["complete_driver_identity"] ==
             {key: F["programs"]["driver"][key] for key in ("bytes", "sha256", "blob_sha")},
         "whole exact actual public collector and fixed input identities")
    need(report["actual_Torch_reference_processes"] == 1
         and report["actual_native_Runtime_processes"] == 2
         and report["actual_native_paired_cases"] == 150
         and report["actual_native_only_controls"] == 48
         and report["complete_original_empty_Owner_proofs"] == 2
         and report["actual_cold_paired_observations_equal"] is True
         and report["complete_retention_errors"] == [] and report["primary_present"] is False
         and report["actual_CPython"] is True and report["actual_Torch_in_collector"] is False
         and report["canonical_installation_modified"] is False
         and report["candidate_installation_admitted"] is False
         and report["Runtime_loading_layer_derived"] is True
         and report["Tensor_operations_unchanged"] is False
         and report["complete_package_before_and_after_rechecked"] is True
         and report["original_private_eleven_checks_unchanged"] is True
         and report["old_image_qualification_transferred"] is False
         and report["mean_application_qualified"] is False
         and report["full_PyTorch_qualification"] is False
         and report["Tensor_methods_simulated"] is False,
         "actual two-cold75/24/1 finite public scope and all original terminal flags")
    processes = report["complete_processes"]
    need(len(processes) == 3 and [row["name"] for row in processes] ==
         ["torch", "native-a", "native-b"],
         "exact one original Torch and two original native child processes")
    children = {}
    for row in processes:
        need(row["status"] == "PASS_COMPLETE_ACTUAL_CHILD_AND_ORIGINAL_READBACK"
             and row["complete_original_supervisor"]["timeout_seconds"] == 600
             and row["argv"].count("--call-form") == 1
             and row["argv"][row["argv"].index("--call-form") + 1] == form,
             "one actual explicit public form under each unchanged600-second child deadline")
        child_fact = row["complete_child_report"]
        child_path = Path(child_fact["path"])
        child_path.relative_to(path.parent / "children")
        child_raw, child_again = base.whole(child_path, child_fact["identity"])
        need(child_again == child_fact, "whole original physical child record unchanged")
        child = driver.decode(child_raw)
        need(child["status"] == "PASS_ACTUAL_FINITE_CANDIDATE_CHILD"
             and child["public_call_form"] == form
             and child["actual_CPython"] is True and child["primary_present"] is False
             and child["complete_retention_errors"] == [],
             "complete public child terminal")
        suite_fact = child["complete_suite_report"]["fact"]
        suite_raw, suite_again = base.whole(suite_fact["path"], suite_fact["identity"])
        suite = driver.decode(suite_raw)
        need(suite_again == suite_fact and suite == child["complete_suite_report"]["value"],
             "complete independently re-read actual public suite")
        children[row["name"]] = suite
        if row["backend"] == "native":
            bound = child["complete_public_binding"]
            need(bound["complete_initializer_executed"] is True
                 and bound["manual_export_alias_assigned"] is False
                 and bound["original_absolute_imports_executed"] is True
                 and bound["sys_path_restored"] is True
                 and child["isolated_candidate_modules_removed"] is True
                 and set(child["complete_removed_candidate_modules"]) ==
                     set(bound["complete_import_namespace_names"]),
                 "both public files actually loaded and every original import namespace removed")
    comparisons = report["complete_comparison_reports"]
    need(len(comparisons) == 2 and [row["side"] for row in comparisons] == ["a", "b"],
         "both independent cold comparison files")
    flattened = []
    for row in comparisons:
        comparison_path = Path(row["fact"]["path"])
        comparison_path.relative_to(path.parent)
        raw, actual = base.whole(comparison_path, row["fact"]["identity"])
        compared = driver.decode(raw)
        need(actual == row["fact"] and compared == row["value"],
             "whole comparison file and collector return agree")
        need(compared["schema"] == "heptatorch.f64.mean-ad.public-entry-comparison.v1"
             and compared["status"] == "PASS_COMPLETE_EXACT_PUBLIC_MEAN_CASES"
             and compared["public_call_form"] == form
             and compared["original_71_case_comparator_unchanged"] is True
             and compared["tolerance_used"] is False
             and compared["source_predictions_used_as_oracle"] is False
             and compared["NaN_class_only_original_payloads_retained"] is True
             and compared["full_F64_mean_equivalence_claimed"] is False,
             "strict actual public comparison with all original bits and payload custody")
        original = compared["complete_original_AD_comparison"]
        need(original["schema"] == "heptatorch.f64.mean-ad.strict-paired-comparison.v1"
             and original["status"] == "PASS_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES"
             and original["finite_infinity_signed_zero_original_bits_compared"] is True
             and original["NaN_class_only_in_comparison_original_payloads_retained_in_reports"] is True
             and original["tolerance_used"] is False
             and original["source_predictions_used_as_oracle"] is False
             and len(original["complete_comparisons"]) == 71,
             "the unchanged original complete71 comparator result is retained")
        rows = compared["complete_comparisons"]
        need(len(rows) == 75 and [item["ordinal"] for item in rows] == list(range(75))
             and all(item["equal"] is True for item in rows),
             "all75 complete strict comparisons for this cold execution")
        native = children["native-" + row["side"]]
        torch = children["torch"]
        left = native["public_paired"] + native["complete_original_AD_suite_report"]["paired"]
        right = torch["public_paired"] + torch["complete_original_AD_suite_report"]["paired"]
        need(len(left) == len(right) == 75, "both complete original populations")
        for index, item in enumerate(rows):
            need(item["complete_native"] == left[index]
                 and item["complete_Torch"] == right[index] and left[index] == right[index],
                 "exact complete actual rows independent of declared equal flags")
            flattened.append(dict(side=row["side"], **item))
    need(flattened == report["complete_comparisons"] and len(flattened) == 150,
         "all complete two-cold comparison rows equal the physical collector")
    need(base.whole(path, fact["identity"])[1] == fact,
         "whole collection remains unchanged after independent join")
    return dict(form=form, collection_file=fact, actual_source=report["actual_native_source"],
                actual_image=report["actual_native_image"],
                common_build_fixture=report["common_build_fixture"],
                complete_comparisons=flattened,
                complete_original_empty_Owner_proofs=2, actual_native_only_controls=48,
                actual_native_Runtime_processes=2, actual_Torch_reference_processes=1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("validate", "join"))
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--fixture", type=Path, required=True)
    parser.add_argument("--fixture-sha256", required=True)
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--call-form", choices=("tensor", "functional"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__, "actual isolated unoptimized CPython3.12 complete join")
    root, scope = args.repository.absolute(), args.scope.absolute()
    need(root.resolve(strict=True) == root and scope.resolve(strict=True) == scope,
         "canonical same-execution source and output scope")
    raw = args.fixture.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == args.fixture_sha256, "fixed complete public fixture")
    fixture = dict(path=args.fixture.absolute().relative_to(root).as_posix(), **identity(raw))
    F = json.loads(raw)
    pin = F["programs"]["driver"]
    script = root / pin["path"]
    body = script.read_bytes()
    need(identity(body) == {key: pin[key] for key in ("bytes", "sha256", "blob_sha")},
         "complete actual public driver identity")
    driver = types.ModuleType("public_mean_actual_join_driver")
    driver.__file__ = str(script)
    exec(compile(body, str(script), "exec", dont_inherit=True, optimize=0), driver.__dict__)
    base = driver.module(root, F["original_roles"]["physical_common"], "public_mean_actual_join_physical")
    report = dict(schema="heptatorch.f64.mean-ad.actual-public-join.v1", status="ENTERED",
                  fixture=fixture, collections=[], complete_comparisons=[], errors=[],
                  actual_CPython=True, actual_native_in_join=False, actual_Torch_in_join=False,
                  tolerance_used=False, source_predictions_used_as_oracle=False,
                  full_PyTorch_qualification=False, mean_application_qualified=False)
    primary = None
    try:
        need((args.mode == "validate") == (args.call_form is not None),
             "one explicit public form for validation and both for final join")
        forms = [args.call_form] if args.mode == "validate" else ["tensor", "functional"]
        for form in forms:
            path = scope / ("qualification-" + form) / "collection-report.json"
            try:
                collection = verify_collection(base, driver, root, F, fixture, form, path)
                report["collections"].append(collection)
                report["complete_comparisons"].extend(
                    dict(public_call_form=form, **row) for row in collection["complete_comparisons"])
            except BaseException as error:
                report["errors"].append(dict(public_call_form=form, path=str(path),
                                             complete_error=error_record(error)))
        need(len(report["collections"]) == len(forms) and not report["errors"],
             "every requested actual public form fully re-read")
        if args.mode == "join":
            a, b = report["collections"]
            need(a["actual_source"] == b["actual_source"] and a["actual_image"] == b["actual_image"]
                 and a["common_build_fixture"] == b["common_build_fixture"] == F["common_build_fixture"],
                 "both bounded public forms use the same complete4012 source and common two-cold HIA build")
            need(a["complete_comparisons"] == b["complete_comparisons"],
                 "Tensor.mean and executed package.mean retain identical complete actual paired observations")
        count = len(forms)
        need(len(report["complete_comparisons"]) == 150 * count,
             "all finite exact public comparison rows remain retained")
        report.update(actual_native_Runtime_processes=2 * count,
                      actual_Torch_reference_processes=count,
                      actual_native_paired_cases=150 * count,
                      actual_native_only_controls=48 * count,
                      complete_original_empty_Owner_proofs=2 * count,
                      status=("PASS_FINITE_PUBLIC_MEAN_BOTH_CALL_FORMS_300_STRICT_COMPARISONS"
                              if args.mode == "join" else "PASS_FINITE_PUBLIC_MEAN_ONE_FORM_150_STRICT_COMPARISONS"))
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_COMPLETE_ACTUAL_PUBLIC_MEAN_JOIN"
        report["complete_primary"] = error_record(error)
        raise
    finally:
        report["primary_present"] = primary is not None
        fact = base.write(args.output.absolute(), report)
        raw, actual = base.whole(args.output.absolute())
        need(actual == fact and driver.decode(raw) == report, "whole complete public join including failures")
        driver.emit_complete_json("public-mean-complete-actual-join", raw)


if __name__ == "__main__":
    main()
