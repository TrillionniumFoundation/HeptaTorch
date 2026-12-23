#!/usr/bin/env python3
"""Read and diagnose saved reports from one exact typed-permute failure."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/native_failure_report_recovery_v1/repaired-typed-permute-v1/"
READER = {"path":"continuation/native_failure_report_recovery_v1/repaired-typed-permute-v1/read_original_failure.py","blob_sha":"ba697cb6495556f658cc9c46fcfece330bdb3dec","bytes":35076,"sha256":"0ede87c5f498b17b71f6f862d8ffb8f8f20763d0516baafee3e901c5f77db2da"}
DERIVATION = {"path":"continuation/native_failure_report_recovery_v1/repaired-typed-permute-v1/complete-reader-derivation.json","blob_sha":"18bc74c0a2102e35f599e564073a71a9a8ca6da0","bytes":113115,"sha256":"083d17169c98f5036891359955e56d87e2b92d99ea8d57be652861583edd5649"}

def need(value, message):
    if not value:
        raise ValueError("original typed diagnostic: " + message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def wanted(pin):
    return {key:pin[key] for key in ("blob_sha", "bytes", "sha256")}

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def source_read(root, pin):
    relative = Path(pin["path"])
    need(not relative.is_absolute() and ".." not in relative.parts, "fixed relative source path")
    path = root / relative
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "canonical original source")
    raw = path.read_bytes()
    need(identity(raw) == wanted(pin) and path.read_bytes() == raw, "whole source identity")
    return raw

def source_module(root, pin, name):
    raw = source_read(root, pin)
    value = types.ModuleType(name)
    value.__file__ = str(root / pin["path"])
    exec(compile(raw, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(source_read(root, pin) == raw, "whole imported source retained")
    return value

def first_difference(left, right, encode, path=()):
    if encode(left) == encode(right):
        return None
    if type(left) is dict and type(right) is dict:
        keys = sorted(set(left) | set(right))
        for key in keys:
            if key not in left or key not in right:
                return dict(path=list(path) + [key], reference_present=key in left,
                            native_present=key in right)
            result = first_difference(left[key], right[key], encode, path + (key,))
            if result is not None:
                return result
    elif type(left) is list and type(right) is list:
        if len(left) != len(right):
            return dict(path=list(path), reference_length=len(left), native_length=len(right))
        for ordinal, (a, z) in enumerate(zip(left, right, strict=True)):
            result = first_difference(a, z, encode, path + (ordinal,))
            if result is not None:
                return result
    return dict(path=list(path), reference=bounded_value(left, encode),
                native=bounded_value(right, encode))

def bounded_value(value, encode=encoded):
    raw = encode(value)
    result = dict(complete_value_identity=identity(raw))
    if len(raw) <= 16384:
        result["complete_value"] = value
    else:
        result["complete_value_retained_in_original_member"] = True
    return result

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--mode", choices=("controls", "project"), required=True)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--recovery", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated actual CPython3.12")
    root, output = args.repository.absolute(), args.output.absolute()
    need(root.resolve(strict=True) == root and output.resolve() == output and not output.exists(),
         "canonical repository and fresh diagnostic output")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.repaired-typed-permute.original-diagnostic.v1",
        status="ENTERED", mode=args.mode, actual_CPython=True, actual_HTTP=False,
        actual_native=False, actual_Torch=False, original_failed_workflow_reclassified=False,
        original_native_reexecuted=False, original_comparator_reexecuted=False,
        original_qualification_granted=False, full_PyTorch_qualification=False,
        complete_controls=[], error=None)
    reader, primary = None, None
    try:
        input_path = args.input.absolute()
        need(input_path.resolve(strict=True) == input_path and not input_path.is_symlink(),
             "canonical fixed diagnostic input")
        input_path.relative_to(root)
        raw = input_path.read_bytes()
        need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "caller-bound complete input")
        config = json.loads(raw)
        report["input_identity"] = identity(raw)
        need(config["program_identity"] == wanted(READER), "fixed executing original reader")
        reader = source_module(root, READER, "typed_original_recovery_reader")
        reader.admit_original(config)
        derivation = json.loads(source_read(root, DERIVATION))
        parent = source_read(root, derivation["before"]["pin"])
        current = source_read(root, READER)
        need(derivation["before"]["source"].encode() == parent
             and derivation["after"]["source"].encode() == current, "complete reader endpoints")
        replay = parent
        for edit in derivation["edits"]:
            at, before, after = edit["offset_bytes"], edit["before"].encode(), edit["after"].encode()
            need(replay[at:at + len(before)] == before, "whole original reader span")
            replay = replay[:at] + after + replay[at + len(before):]
        need(replay == current and len(derivation["edits"]) == 1, "only the exact original tuple changed")
        for edit in reversed(derivation["edits"]):
            at, before, after = edit["offset_bytes"], edit["before"].encode(), edit["after"].encode()
            need(replay[at:at + len(after)] == after, "whole inverse span")
            replay = replay[:at] + before + replay[at + len(after):]
        need(replay == parent, "complete original reader restored")
        parent_input = json.loads(source_read(root, config["parent_input"]))
        need(config["limits"] == parent_input["limits"] == derivation["original_limits"]
             == derivation["new_limits"], "all original range/member/request bounds unchanged")
        driver = source_module(root, config["original_collector_source"], "typed_original_collector")
        common = source_module(root, config["original_physical_common"], "typed_original_common")
        fixture_raw = source_read(root, config["original_fixture"])
        fixture = driver.decode(fixture_raw)
        plan = driver.decode(source_read(root, config["original_plan"]))
        source_read(root, config["original_suite_source"])
        need(fixture["programs"]["driver"] == config["original_collector_source"]
             and fixture["programs"]["suite"] == config["original_suite_source"]
             and fixture["original_roles"]["physical_common"] == config["original_physical_common"]
             and fixture["plan"] == config["original_plan"], "complete original suite and comparator binding")
        report["original_sources"] = {key: config[key] for key in (
            "original_collector_source", "original_physical_common", "original_fixture",
            "original_plan", "original_suite_source")}
        if args.mode == "controls":
            for pin in (READER, config["original_collector_source"], config["original_physical_common"],
                        config["original_suite_source"]):
                compile(source_read(root, pin), str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            compile(Path(__file__).read_bytes(), __file__, "exec", dont_inherit=True, optimize=0)
            report["complete_controls"].append(dict(name="whole-original-reader-forward-inverse",
                status="PASS", original=derivation["before"]["pin"], derived=READER))
            reader.admit_original(config)
            report["complete_controls"].append(dict(name="exact-new-original-failure-tuple", status="PASS"))
            keys = ("repository", "original_run", "original_job", "original_head", "original_workflow",
                    "original_artifact", "original_artifact_name", "original_artifact_bytes",
                    "original_artifact_declared_digest")
            for key in keys:
                changed = copy.deepcopy(config)
                changed[key] = True if type(config[key]) is int else config[key] + "-changed"
                try:
                    reader.admit_original(changed)
                except ValueError:
                    report["complete_controls"].append(dict(name="reject-changed-" + key, status="REJECTED"))
                else:
                    raise AssertionError("changed original tuple accepted: " + key)
            try:
                reader.admit_original(parent_input)
            except ValueError:
                report["complete_controls"].append(dict(name="reject-older-failed-run", status="REJECTED"))
            else:
                raise AssertionError("older original failure accepted")
            report["complete_original_range_controls"] = reader.selftest(config["limits"])
            for name, a, z, expected in (
                ("equal", {"x":[1,0.0]}, {"x":[1,0.0]}, None),
                ("signed-zero", {"x":[0.0]}, {"x":[-0.0]}, ["x",0]),
                ("boolean-integer", {"x":1}, {"x":True}, ["x"])):
                found = first_difference(a, z, common.encode)
                need((found is None and expected is None) or
                     (found is not None and found["path"] == expected), "complete display control " + name)
                report["complete_controls"].append(dict(name=name, status="PASS"))
            report["status"] = "PASS_ORIGINAL_READER_AND_DISPLAY_SOURCE_CONTROLS_ONLY"
        else:
            need(args.recovery is not None, "explicit original recovery directory")
            recovery = args.recovery.absolute()
            need(recovery.resolve(strict=True) == recovery and not recovery.is_symlink(),
                 "canonical original recovery directory")
            diagnostic_raw, unused = common.whole(recovery / "diagnostic-report.json")
            diagnostic = driver.decode(diagnostic_raw)
            need(diagnostic["input"]["sha256"] == report["input_identity"]["sha256"],
                 "same immutable input in complete original recovery report")
            report["complete_reader_report_identity"] = identity(diagnostic_raw)
            report["original_reader_status"] = diagnostic["status"]
            report["original_reader_error"] = diagnostic.get("error")
            report["complete_original_member_metadata"] = []
            originals = {}
            for member in diagnostic.get("members", []):
                record = {key:value for key,value in member.items()
                          if key not in ("diagnostic_projection", "complete_utf8", "complete_base64")}
                report["complete_original_member_metadata"].append(record)
                if member["status"] != "COMPLETE_ORIGINAL_MEMBER":
                    continue
                pin = member["retained"]
                expected_name = member["role"] + (".json" if member["role"].endswith(
                    ("report", "terminal")) else ".bin")
                need(pin["path"] == expected_name, "exact original retained member filename")
                original_raw, unused = common.whole(recovery / pin["path"], pin)
                need(identity(original_raw) == wanted(pin), "three identities of whole original member")
                if pin["path"].endswith(".json"):
                    originals[member["role"]] = driver.decode(original_raw)
            report["complete_original_failure_fields"] = []
            for role, value in originals.items():
                fields = {key:bounded_value(value[key], common.encode) for key in (
                    "schema", "status", "backend", "side", "complete_primary", "primary_present",
                    "complete_retention_errors", "error", "diagnostics", "exit_code", "timed_out",
                    "execution_error", "cleanup_errors", "running_descendants_after_cleanup") if key in value}
                report["complete_original_failure_fields"].append(
                    dict(role=role, fields=fields, complete_original_identity=next(
                        m["retained"] for m in diagnostic["members"] if m["role"] == role)))
            suites = [originals.get(role + "-suite-report") for role in ("torch", "native-a", "native-b")]
            report["posthoc_comparisons"] = []
            report["posthoc_comparisons_reexecuted"] = False
            report["posthoc_comparison_is_original_stored_verdict"] = False
            if all(value is not None for value in suites):
                validations = []
                for value, native in zip(suites, (False, True, True), strict=True):
                    try:
                        driver.validate_suite(value, plan, native)
                        validations.append(dict(backend=value["backend"], status="PASS_ORIGINAL_VALIDATOR"))
                    except BaseException as error:
                        validations.append(dict(status="ORIGINAL_VALIDATOR_REJECTED",
                                                error=reader.traceback.format_exc()))
                report["original_complete_suite_validation"] = validations
                if all(v["status"] == "PASS_ORIGINAL_VALIDATOR" for v in validations):
                    for side, suite in zip(("a", "b"), suites[1:], strict=True):
                        for ordinal, (reference, observed) in enumerate(zip(
                                suites[0]["paired_cases"], suite["paired_cases"], strict=True)):
                            equal = common.encode(reference) == common.encode(observed)
                            row = dict(side=side, ordinal=ordinal, name=reference["name"],
                                       whole_original_encode_equal=equal)
                            if not equal:
                                row["first_display_difference"] = first_difference(reference, observed, common.encode)
                            report["posthoc_comparisons"].append(row)
                    need(len(report["posthoc_comparisons"]) == 140, "all original70 pairs in both stored suites")
                    report["posthoc_comparisons_reexecuted"] = True
            report["status"] = "ORIGINAL_FAILURE_DIAGNOSED_WITHOUT_NATIVE_RERUN"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_ORIGINAL_DIAGNOSTIC"
        report["error"] = traceback.format_exc()
    finally:
        body = encoded(report)
        path = output / ("source-controls.json" if args.mode == "controls" else "original-phase.json")
        with path.open("xb") as stream:
            stream.write(body)
        need(path.read_bytes() == body, "whole diagnostic report retained")
        if reader is not None and len(body) <= 1048576:
            reader.emit_file(path)
        else:
            print(json.dumps(dict(status=report["status"], complete_report=identity(body),
                                  console_is_index_only=True, path=path.name), sort_keys=True), flush=True)
    if primary is not None:
        raise primary

if __name__ == "__main__":
    main()
