#!/usr/bin/env python3
"""Join the complete original32 result with both physical2019 build admissions."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

SOURCE = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE = "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
REFERENCE = "c14e4b18f657429ad5dac5498c3abcae303b6a7e7550db7d15a3c9179bdcd728"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete evidence file")
    raw = path.read_bytes()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(before) == fields(path.lstat()) and len(raw) == before.st_size,
         "complete evidence file unchanged while read")
    return raw


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete-result verification")
    root, repository = args.root.resolve(strict=True), args.repository.resolve(strict=True)
    seen = {}

    def raw(relative):
        path = root / relative
        value = read(path)
        need(relative not in seen or value == seen[relative], "complete result unchanged")
        seen[relative] = value
        return value

    def value(relative):
        return json.loads(raw(relative))

    before = raw("combined-admission-before.json")
    after = raw("combined-admission-after.json")
    need(before == after, "both actual complete cold admissions are identical before and after Sum32")
    pair = json.loads(before)
    need(pair["status"] == "PASS_COMPLETE_COMBINED216_COLD_PAIR_AND_ALL_CHILD_ANCESTRY"
         and pair["pair"]["compared_files"] == 117
         and pair["pair"]["actual_artifacts_compared_byte_for_byte"] is True,
         "all117 actual cold artifacts and all complete ancestors")
    for key in ("first_binding", "second_binding"):
        bound = pair[key]
        need(bound["source_sha256"] == SOURCE and bound["native_sha256"] == IMAGE
             and bound["functions"] == 2019 and bound["units"] == 37
             and len(bound["complete_native_artifacts"]["artifacts"]) == 117,
             "one exact current2019 image and the whole physical artifact population")
        for field in ("complete_build_custody_rechecked", "all_external_build_inputs_rechecked",
                      "complete_parent_and_original_source_inverses_rechecked",
                      "complete_child_source_inverses_rechecked"):
            need(bound[field] is True, "complete2019 admission field " + field)
    report = value("originalsum32/report.json")
    need(report["schema"] == "heptatorch.common2019.original-sum32.qualification.v1"
         and report["status"] == "PASS_FULL_ORIGINAL_SUM32_ON_COMMON2019"
         and report["case_count"] == 32 and report["reference_event_count"] == 626
         and report["completed_reference_events"] == 626 and report["all32_native_EOF"] is True,
         "the whole original32 population and626 events")
    need(report["native_executed"] is True and report["Torch_executed"] is False
         and report["compiler_executed"] is False and report["all_inputs_unchanged"] is True
         and report["input_recheck_errors"] == [] and report["predicate_edits"] == []
         and report["old_PASS_transferred"] is False and report["schema_closure"] is False
         and report["full_project_status"] == "HOLD" and report["full_pytorch_rewrite_complete"] is False,
         "actual new execution with the original finite-reference contract")
    need(report["source_sha256"] == SOURCE and report["native_sha256"] == IMAGE
         and report["functions"] == 2019 and report["units"] == 37
         and report["complete_build_binding_before_and_after_equal"] is True
         and report["complete_current_native_artifacts"] == 117
         and report["complete_parent_and_child_ancestry_rechecked"] is True
         and report["original_legacy_whole_source_inverse"] is True
         and report["complete_worker_inverse"] is True
         and report["shared_reference_files"] == 113
         and report["shared_reference_payload_bytes"] == 47548385,
         "unchanged complete source, build and fixed-reference custody")
    execution = value("originalsum32/process/runner.json")
    need(execution == report["process_receipt"] and execution["started"] is True
         and execution["exit_code"] == 0 and execution["stdout_EOF"] is True
         and execution["stderr_EOF"] is True and not execution.get("timed_out", False)
         and execution["forced_cleanup"] is False and execution["cleanup_errors"] == []
         and execution["running_descendants_after_cleanup"] == [],
         "the actual complete process receipt")
    for name in ("stdout", "stderr"):
        data = raw("originalsum32/process/runner." + name)
        need(identity(data) == dict(bytes=execution[name + "_bytes"],
                                  sha256=execution[name + "_sha256"]),
             "entire actual runner " + name)
    numeric = value("originalsum32/native/report.json")
    need(identity(raw("originalsum32/native/report.json"))["sha256"] == report["original_report_sha256"]
         and numeric["reference_sha256"] == REFERENCE, "the complete actual original numeric report")
    package = repository / "tests/common2019_originalsum32_v1"
    source_path = package / "source.py"
    source = types.ModuleType("sum32_ci_complete_source_proof")
    source.__file__ = str(source_path)
    exec(compile(read(source_path), str(source_path), "exec", dont_inherit=True, optimize=0), source.__dict__)
    inputs = source.Inputs()
    inverse = source.verify(inputs)
    fixture_path = package / "fixture_gate.py"
    fixture = source.load(fixture_path, inputs.bind(fixture_path), "sum32_ci_original_final_predicate")
    population = fixture.qualify_sum32(numeric, report["actual_build_sha256"])
    need(population == report["original_qualifier_result"], "the entire original final Sum32 qualifier")
    transport_fields = ("exit_code", "stdout_eof", "stderr_eof", "stderr_bytes", "extra_stdout_bytes",
                        "forced_cleanup", "cleanup_errors", "frames", "executable_sha256")
    need({p.name for p in (root / "originalsum32/native").glob("case-*")}
         == {"case-%02d" % i for i in range(32)}, "all and only the original32 case directories")
    for index, expected in enumerate(numeric["transports"]):
        actual = value("originalsum32/native/case-%02d/raw/transport.json" % index)
        need({key: actual[key] for key in transport_fields} == expected,
             "the complete actual original native transport receipt")
    needed_before = raw("originalsum32/native/complete2019-build-before.json")
    needed_after = raw("originalsum32/complete2019-build-after.json")
    need(json.loads(needed_before) == json.loads(needed_after) == pair["second_binding"],
         "the selected actual runtime image equals the complete cold-pair input before and after")
    need(inputs.recheck() == [], "complete current producer and frozen source bytes unchanged")
    for relative, data in list(seen.items()):
        need(read(root / relative) == data, "all actual result files unchanged after complete comparison")
    result = dict(schema="heptatorch.common2019.original-sum32.ci-qualification.v1",
                  status="PASS_FULL_ORIGINAL_SUM32_AND_COMPLETE2019_CUSTODY",
                  case_count=32, reference_events=626, native_transports=32,
                  original_qualifier_result=population, source_sha256=SOURCE, native_sha256=IMAGE,
                  functions=2019, units=37, complete_native_artifacts=117,
                  complete_source_inverse=inverse, complete_before_after_custody=True,
                  native_executed=True, Torch_executed=False, old_PASS_transferred=False,
                  predicate_edits=[], full_project_status="HOLD", full_pytorch_rewrite_complete=False,
                  evidence_files={name: identity(data) for name, data in sorted(seen.items())})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps(dict(status=result["status"], cases=32, events=626, native_transports=32,
                          complete_artifacts=117), sort_keys=True))


if __name__ == "__main__":
    main()
