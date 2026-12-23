#!/usr/bin/env python3
"""Inspect two retained original comparison files; never execute Tensor code."""
import argparse
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import traceback
import zipfile

PARENT = "continuation/native_failure_report_recovery_v1/two-original-runs-v1"
TUPLE_KEYS = ("repository", "original_run", "original_job", "original_head",
              "original_workflow", "original_artifact", "original_artifact_name",
              "original_artifact_bytes", "original_artifact_declared_digest")
FIELDS = ("schema", "status", "finite_infinity_signed_zero_original_bits_compared",
          "NaN_class_only_in_comparison_original_payloads_retained_in_reports",
          "tolerance_used", "source_predictions_used_as_oracle",
          "full_F64_mean_equivalence_claimed")
FLAGS = dict(finite_infinity_signed_zero_original_bits_compared=True,
             NaN_class_only_in_comparison_original_payloads_retained_in_reports=True,
             tolerance_used=False, source_predictions_used_as_oracle=False,
             full_F64_mean_equivalence_claimed=False)
SCHEMA = "heptatorch.f64.mean-noad.strict-paired-comparison.v1"
PASS = "PASS_COMPLETE_EXACT_FIXED_F64_MEAN_CASES"
FAIL = "FAIL_COMPLETE_EXACT_FIXED_F64_MEAN_CASES"


def need(value, label):
    if not value:
        raise ValueError(label)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def whole(root, pin):
    path = root / pin["path"]
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "canonical complete input " + pin["path"])
    raw = path.read_bytes()
    need(identity(raw) == {key: pin[key] for key in ("bytes", "sha256", "blob_sha")},
         "complete three-identity input " + pin["path"])
    return raw


def admit_config(config, parent, plan):
    need(config["schema"] == parent["schema"], "same original input schema")
    need(all(type(config[key]) is type(parent[key]) and config[key] == parent[key]
             for key in TUPLE_KEYS), "same complete fixed mean run/artifact tuple")
    need(config["program_identity"] == parent["program_identity"], "unchanged reader identity")
    need(config["limits"] == parent["limits"]
         and all(type(value) is int for value in config["limits"].values()), "all original limits unchanged")
    scope = parent["original_scope_directory"]
    expected = [dict(role="comparison-" + side,
                     suffix=scope + "/qualification/comparison-" + side + ".json",
                     json=True, fields=list(FIELDS)) for side in ("a", "b")]
    need(config["selectors"] == expected, "only two exact original comparison members")
    need(config["required_roles"] == ["comparison-a", "comparison-b"],
         "both complete original comparisons remain required")
    need(config["comparison_contract"]["expected_case_names"] == plan["expected_case_names"]
         and len(plan["expected_case_names"]) == 36, "complete original 36-case order")


def display(value):
    raw = encode(value)
    if len(raw) <= 4096:
        return dict(complete_value=value)
    return dict(complete_value_omitted_from_projection=True, canonical_json_identity=identity(raw))


def first_difference(left, right, path=()):
    """Locate one display difference without changing an original stored verdict."""
    if left == right:
        return None
    if type(left) is dict and type(right) is dict:
        for key in sorted(set(left) | set(right)):
            if key not in left or key not in right:
                result = dict(path=list(path + (key,)), native_present=key in left, Torch_present=key in right)
                if key in left:
                    result["native"] = display(left[key])
                if key in right:
                    result["Torch"] = display(right[key])
                return result
            result = first_difference(left[key], right[key], path + (key,))
            if result is not None:
                return result
    elif type(left) is list and type(right) is list:
        if len(left) != len(right):
            return dict(path=list(path), native_length=len(left), Torch_length=len(right))
        for index, (a, b) in enumerate(zip(left, right, strict=True)):
            result = first_difference(a, b, path + (index,))
            if result is not None:
                return result
    return dict(path=list(path), native=display(left), Torch=display(right))


def comparison_projection(value, names):
    need(type(value) is dict and set(value) == set(FIELDS) | {"complete_comparisons"},
         "exact original comparison report shape")
    need(value["schema"] == SCHEMA and value["status"] in (PASS, FAIL), "original comparison schema and verdict")
    need(all(type(value[key]) is bool and value[key] is expected for key, expected in FLAGS.items()),
         "original strict comparison flags")
    rows = value["complete_comparisons"]
    need(type(rows) is list and len(rows) == len(names) == 36, "complete original comparison population")
    projected = []
    for ordinal, (row, name) in enumerate(zip(rows, names, strict=True)):
        need(type(row) is dict and set(row) == {"ordinal", "name", "equal", "complete_native", "complete_Torch"}
             and type(row["ordinal"]) is int and row["ordinal"] == ordinal
             and row["name"] == name and type(row["equal"]) is bool, "original comparison row shape and order")
        for backend in ("complete_native", "complete_Torch"):
            original = row[backend]
            need(type(original) is dict and set(original) == {"name", "status", "observed"}
                 and original["name"] == name and original["status"] == "PASS", "complete original paired row")
        item = dict(ordinal=ordinal, name=name, original_stored_equal=row["equal"])
        if row["equal"] is False:
            item["first_display_difference"] = first_difference(row["complete_native"], row["complete_Torch"])
        projected.append(item)
    need((value["status"] == PASS) == all(row["equal"] for row in rows),
         "original stored verdict agrees with its own complete stored equal flags")
    return dict(schema=value["schema"], original_stored_status=value["status"],
                original_strict_flags=FLAGS, complete_original_row_verdicts=projected,
                original_unequal_case_names=[row["name"] for row in rows if row["equal"] is False],
                original_comparator_reexecuted=False,
                display_differences_do_not_replace_original_stored_verdicts=True)


def selected_projection(reader_report, recovery, config):
    members = reader_report.get("members", [])
    expected_roles = config["required_roles"]
    need(type(members) is list and [row["role"] for row in members] == expected_roles,
         "both requested roles retained in original reader metadata")
    results = []
    for row, selector in zip(members, config["selectors"], strict=True):
        need(row["requested_suffix"] == selector["suffix"], "fixed original member suffix")
        result = dict(role=row["role"], complete_reader_member_record=row)
        if row["status"] == "COMPLETE_ORIGINAL_MEMBER":
            pin = row["retained"]
            need(pin["path"] == row["role"] + ".json"
                 and 0 <= pin["bytes"] <= config["limits"]["max_member_bytes"], "bounded original retained filename")
            raw = whole(recovery, pin)
            result["complete_original_comparison_identity"] = identity(raw)
            result["original_comparison_projection"] = comparison_projection(
                json.loads(raw), config["comparison_contract"]["expected_case_names"])
        results.append(result)
    completed = [row["original_comparison_projection"] for row in results if "original_comparison_projection" in row]
    return dict(complete_original_member_results=results,
                comparison_stage_proven_by_complete_original_report=bool(completed),
                both_original_comparison_reports_recovered=len(completed) == 2,
                original_strict_difference_recorded=any(row["original_stored_status"] == FAIL for row in completed),
                both_original_comparison_reports_passed=(len(completed) == 2
                    and all(row["original_stored_status"] == PASS for row in completed)),
                absent_or_unread_members_do_not_establish_a_comparator_result=True,
                passing_comparisons_do_not_establish_outer_retention_or_workflow_success=True)


def controls(reader, config, parent, plan, output):
    checks = [dict(case="exact-new-input-admitted", status="PASS")]
    for label, mutate in (
        ("reject-extra-selector", lambda value: value["selectors"].append(parent["selectors"][0])),
        ("reject-member-cap-change", lambda value: value["limits"].update(max_member_bytes=16777217)),
        ("reject-optional-comparisons", lambda value: value.update(required_roles=[]))):
        value = copy.deepcopy(config)
        mutate(value)
        try:
            admit_config(value, parent, plan)
        except ValueError:
            checks.append(dict(case=label, status="REJECTED"))
        else:
            raise AssertionError(label + " was accepted")
    for populated in (False, True):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("unrelated.txt", b"source-control-only\n")
            if populated:
                for side in ("a", "b"):
                    rows = []
                    for ordinal, name in enumerate(plan["expected_case_names"]):
                        left = dict(name=name, status="PASS", observed=dict(control_value=ordinal))
                        right = copy.deepcopy(left)
                        equal = not (side == "b" and ordinal == 0)
                        if not equal:
                            right["observed"]["control_value"] = -1
                        rows.append(dict(ordinal=ordinal, name=name, equal=equal,
                                         complete_native=left, complete_Torch=right))
                    value = dict(schema=SCHEMA, status=PASS if side == "a" else FAIL,
                                 complete_comparisons=rows, **FLAGS)
                    archive.writestr(config["selectors"][0 if side == "a" else 1]["suffix"], encode(value))
        raw = buffer.getvalue()
        with tempfile.TemporaryDirectory(prefix="source-comparison-", dir=output) as temporary:
            directory = Path(temporary)
            source = reader.RangeFile(len(raw), lambda start, end: raw[start:end + 1], config["limits"])
            selected = reader.selected_members(source, config["selectors"], config["limits"], directory)
            projected = selected_projection(selected, directory, config)
            if populated:
                need(projected["both_original_comparison_reports_recovered"]
                     and projected["original_strict_difference_recorded"]
                     and projected["both_original_comparison_reports_passed"] is False,
                     "source fixture original stored pass/fail faithfully projected")
                failure = projected["complete_original_member_results"][1]["original_comparison_projection"]
                need(failure["original_unequal_case_names"] == [plan["expected_case_names"][0]]
                     and failure["complete_original_row_verdicts"][0]["first_display_difference"]["path"]
                         == ["observed", "control_value"], "exact source fixture difference location")
            else:
                need([row["status"] for row in selected["members"]] == ["ABSENT_IN_ORIGINAL_ARCHIVE"] * 2
                     and projected["comparison_stage_proven_by_complete_original_report"] is False,
                     "two absent comparison members retain metadata without invented verdicts")
            checks.append(dict(case="stored-verdict-projection" if populated else "both-comparisons-absent",
                               status="PASS", synthetic_source_fixture=True,
                               actual_HTTP=False, actual_native=False, actual_Torch=False))
    need(len(checks) == 6, "all focused input/projection controls")
    return checks


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--mode", choices=("controls", "project"), required=True)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--recovery", type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "exact isolated CPython3.12")
    root, output = args.repository.absolute(), args.output.absolute()
    need(root.resolve(strict=True) == root and output.resolve() == output and not output.exists(), "canonical fresh output")
    output.mkdir(parents=True)
    reader = None
    failure = None
    report = dict(schema="heptatorch.original-mean-comparison-diagnostic.v1",
                  mode=args.mode, status="FAIL_DIAGNOSTIC", actual_CPython=True,
                  actual_HTTP=False, actual_native=False, actual_Torch=False,
                  original_comparator_reexecuted=False, original_native_reexecuted=False,
                  original_collection_recovery_status_unchanged="FAIL_RECOVERY",
                  original_qualification_granted=False, error=None)
    try:
        raw = args.input.read_bytes()
        need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "whole fixed new input")
        config = json.loads(raw)
        parent = json.loads(whole(root, config["parent_input"]))
        need(config["parent_input"]["path"] == PARENT + "/f64-mean-noad-input.json", "exact reviewed parent input")
        reader_pin = dict(path=PARENT + "/read_two_original_failures.py", **config["program_identity"])
        reader_raw = whole(root, reader_pin)
        plan = json.loads(whole(root, config["comparison_contract"]["plan"]))
        driver = whole(root, config["original_collector_source"])
        suite = whole(root, config["original_comparison_source"])
        need(driver.count(b'comparison_fact=base.write(out/("comparison-"+side+".json"),compared)') == 1
             and driver.count(b'compared=suite.compare_paired(actual_returns["native-"+side],actual_returns["torch"],plan)') == 1,
             "original collector writes the two comparison paths directly from the original comparator")
        spec = importlib.util.spec_from_file_location("fixed_original_comparison_reader", root / reader_pin["path"])
        reader = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(reader)
        reader.admit_original(config)
        admit_config(config, parent, plan)
        report.update(input_identity=identity(raw), unchanged_reader=reader_pin,
                      prior_recovery_context=config["existing_recovery_context"])
        if args.mode == "controls":
            compiled = []
            for name, body in ((str(Path(__file__)), Path(__file__).read_bytes()),
                               (reader_pin["path"], reader_raw),
                               (config["original_collector_source"]["path"], driver),
                               (config["original_comparison_source"]["path"], suite)):
                compile(body, name, "exec", dont_inherit=True)
                compiled.append(dict(path=name, identity=identity(body), status="PASS"))
            report.update(complete_compile_controls=compiled,
                          checks=controls(reader, config, parent, plan, output),
                          status="PASS_6_INPUT_AND_PROJECTION_CONTROLS_ONLY")
        else:
            need(args.recovery is not None, "original reader output required")
            recovery = args.recovery.absolute()
            need(recovery.resolve(strict=True) == recovery, "canonical recovery directory")
            need((recovery / "complete-input.json").read_bytes() == raw, "same complete input used by original reader")
            diagnostic_path = recovery / "diagnostic-report.json"
            diagnostic = diagnostic_path.read_bytes()
            original = json.loads(diagnostic)
            report.update(original_reader_report_identity=identity(diagnostic),
                          original_reader_status=original["status"],
                          original_reader_error=original.get("error"),
                          **selected_projection(original, recovery, config),
                          status="PASS_ORIGINAL_COMPARISON_DIAGNOSTIC_ONLY")
    except BaseException as error:
        failure = error
        report["error"] = traceback.format_exc()
    finally:
        body = encode(report)
        path = output / ("source-controls.json" if args.mode == "controls" else "original-comparison-phase.json")
        with path.open("xb") as stream:
            stream.write(body)
        need(path.read_bytes() == body, "whole diagnostic retained")
        if len(body) <= 1048576 and reader is not None:
            reader.emit_file(path)
        else:
            print(json.dumps(dict(complete_report=dict(path=path.name, **identity(body)),
                                  report_retained=True, console_is_index_only=True,
                                  original_qualification_granted=False), sort_keys=True), flush=True)
    if failure is not None:
        raise failure


if __name__ == "__main__":
    main()
